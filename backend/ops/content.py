"""Content page: browse the course database, edit drafts, publish with validation and version history.

Edits never touch live content until Publish. Publishing marks the item `console_edited`, so
`load_content` (which runs on every deploy) stops overwriting it from the files in learning/content.
"""
import logging
import re
import secrets
from collections import defaultdict
from datetime import timedelta

from django.db import transaction
from django.db.models import Count, Q
from django.utils import timezone
from rest_framework.response import Response

from config.parsing import ascii_int
from learning.blocks import Context as BlockContext, validate_steps
from learning.content.games import GAMES
from learning.publishing import set_lesson_status, unpublishable
from learning.models import Answer, Chapter, Domain, FlashCard, FlashDeck, GameItem, Lesson, Question, Section, Skill

from .audit import record
from .core import OpsView, OwnerView, need_reason
from .models import ContentDraft, ContentVersion

logger = logging.getLogger(__name__)


class PublishError(ValueError):
    """A check in apply() whose message is written for the person publishing."""


KINDS = ("section", "domain", "skill", "lesson", "question", "deck", "game")
BANK_GAMES = {"comma-splice-sprint": "binary", "transition-match": "choice", "context-clues": "choice"}
GAME_NAMES = {g[0]: g[1] for g in GAMES}
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{1,58}$")


# ---------- Read / serialize ----------


def get_live(kind, key):
    if kind == "section":
        return Section.objects.filter(slug=key).first()
    if kind == "domain":
        return Domain.objects.filter(slug=key).first()
    if kind == "skill":
        return Skill.objects.filter(slug=key).first()
    if kind == "lesson":
        return Lesson.all_objects.filter(slug=key).first()
    if kind == "question":
        return Question.all_objects.filter(slug=key).first()
    if kind == "deck":
        return FlashDeck.all_objects.filter(slug=key).first()
    if kind == "game":
        return key if key in BANK_GAMES else None
    return None


def serialize(kind, obj):
    if kind == "section":
        return {"title": obj.title, "description": obj.description, "icon": obj.icon}
    if kind == "domain":
        return {"name": obj.name, "description": obj.description, "weight": obj.weight}
    if kind == "skill":
        return {"name": obj.name, "description": obj.description, "objectives": list(obj.objectives or []), "domain": obj.domain.slug,
                "prerequisites": sorted(obj.prerequisites.values_list("slug", flat=True))}
    if kind == "lesson":
        return {"title": obj.title, "minutes": obj.minutes, "chapter": obj.chapter.slug, "skills": sorted(obj.skills.values_list("slug", flat=True)),
                "steps": obj.steps}
    if kind == "question":
        spr = bool(obj.spr_answers)
        return {"skill": obj.skill.slug, "difficulty": obj.difficulty, "passage": obj.passage, "prompt": obj.prompt,
                "type": "spr" if spr else "choice", "choices": list(obj.choices or []), "answer": obj.answer,
                "choice_feedback": {str(k): v for k, v in (obj.choice_feedback or {}).items()}, "spr_answers": list(obj.spr_answers or []),
                "explanation": obj.explanation, "diagnostic": obj.diagnostic, "table": obj.table,
                **({"kind": obj.kind, "data": obj.data, "key": obj.key} if obj.kind not in STRUCTURED_EDITABLE else {})}
    if kind == "deck":
        return {"name": obj.name, "meta": obj.meta, "icon": obj.icon,
                "cards": [{"key": c.key, "front": c.front, "back": c.back, "example": c.example} for c in obj.cards.all()]}
    if kind == "game":
        items = []
        for it in GameItem.objects.filter(game=obj):
            items.append({"key": it.key, "text": it.text, "ok": it.ok, "why": it.why} if BANK_GAMES[obj] == "binary"
                         else {"key": it.key, "text": it.text, "answer": it.answer, "wrong": list(it.wrong), "why": it.why})
        return {"items": items}
    raise ValueError(kind)


def blank(kind, parent):
    if kind == "question":
        return {"slug": "", "skill": parent, "difficulty": "medium", "passage": "", "prompt": "", "type": "choice", "choices": ["", "", "", ""],
                "answer": 0, "choice_feedback": {}, "spr_answers": [], "explanation": "", "diagnostic": False, "table": None}
    if kind == "lesson":
        skill = Skill.objects.filter(slug=parent).select_related("chapter").first()
        return {"slug": "", "title": "", "minutes": 8, "chapter": skill.chapter.slug if skill and skill.chapter else "", "skills": [parent] if skill else [],
                "steps": [{"kind": "idea", "label": "The idea", "title": "", "body": [""]}]}
    raise ValueError(kind)


# ---------- Validation ----------


STRUCTURED_EDITABLE = ("mcq", "spr")  # kinds this editor can write; other kinds are read-only here


def validate(kind, data, key=None, new=False):
    errs = []
    if kind == "question" and data.get("kind") not in (None, *STRUCTURED_EDITABLE):
        return ["This question kind can't be edited here yet. Change it in its course file and run load_content."]
    req = lambda field, label: errs.append(f"{label} is empty.") if not str(data.get(field) or "").strip() else None  # noqa: E731
    if new:
        slug = str(data.get("slug") or "")
        if not SLUG.match(slug):
            errs.append("Slug must be 2–60 lowercase letters, numbers and dashes.")
        elif get_live(kind, slug):
            errs.append("That slug is already used.")
    if kind == "section":
        req("title", "Title")
    elif kind == "domain":
        req("name", "Name")
        w = data.get("weight")
        if w not in (None, "") and (ascii_int(w) is None or not 0 <= ascii_int(w) <= 100):
            errs.append("Weight must be 0–100.")
    elif kind == "skill":
        req("name", "Name")
        if not Domain.objects.filter(slug=data.get("domain")).exists():
            errs.append("Pick a unit.")
        pre = data.get("prerequisites") or []
        if key in pre:
            errs.append("A skill can't be its own prerequisite.")
        missing = set(pre) - set(Skill.objects.filter(slug__in=pre, code__isnull=True).values_list("slug", flat=True))
        if missing:
            errs.append(f"Unknown prerequisite: {', '.join(sorted(missing))}.")
        elif key and _creates_cycle(key, pre):
            errs.append("Those prerequisites would create a loop.")
    elif kind == "lesson":
        req("title", "Title")
        m = data.get("minutes")
        if m not in (None, "") and (ascii_int(m) is None or ascii_int(m) > 600):
            errs.append("Minutes must be a whole number, 600 or less.")
        if not Chapter.objects.filter(slug=data.get("chapter")).exists():
            errs.append("Pick a chapter.")
        if not data.get("skills"):
            errs.append("Tag at least one skill.")
        steps = data.get("steps") or []
        if not steps:
            errs.append("Add at least one step.")
        from learning.models import FlashDeck, TrapCode

        # A published lesson may only point at published questions; a draft lesson may also use drafts on its own
        # skills (publishing it publishes them), never another lesson's.
        from learning.blocks import question_refs

        live = Lesson.all_objects.filter(slug=key).first() if key and not new else None
        published = live is not None and live.status == Lesson.Status.PUBLISHED
        own = set(data.get("skills") or [])
        for slug, skill in Question.all_objects.filter(slug__in=question_refs(steps), status=Question.Status.DRAFT
                                                       ).values_list("slug", "skill__slug"):
            if published or skill not in own:
                errs.append(f"Question {slug} is a draft; publish its lesson first.")
        # Same blocker as learning.publishing.unpublishable: an archived question's step would 500 for students.
        for slug in Question.all_objects.filter(slug__in=question_refs(steps), archived=True).values_list("slug", flat=True):
            errs.append(f"Question {slug} is archived; remove it from the lesson or restore it.")
        errs += validate_steps(steps, BlockContext(
            lambda slug: Question.all_objects.filter(slug=slug).exists(),
            trap_exists=lambda c: TrapCode.objects.filter(code=c).exists(),
            deck_exists=lambda d: FlashDeck.all_objects.filter(slug=d).exists(),
            skill_exists=lambda k: Skill.objects.filter(slug=k, code__isnull=True).exists()))
    elif kind == "question":
        req("prompt", "Prompt")
        req("explanation", "Explanation")
        if data.get("difficulty") not in ("easy", "medium", "hard"):
            errs.append("Pick a difficulty.")
        if not Skill.objects.filter(slug=data.get("skill"), code__isnull=True).exists():
            errs.append("Pick a skill.")
        if data.get("type") == "spr":
            if not [a for a in data.get("spr_answers") or [] if str(a).strip()]:
                errs.append("Add at least one accepted answer.")
        else:
            ch = data.get("choices") or []
            if len(ch) < 2 or any(not str(c).strip() for c in ch):
                errs.append("Fill in every choice.")
            a = data.get("answer")
            if not isinstance(a, int) or not 0 <= a < len(ch):
                errs.append("Mark the correct answer.")
            if len(set(c.strip() for c in ch)) != len(ch):
                errs.append("Two choices are the same.")
    elif kind == "deck":
        req("name", "Name")
        keys = set()
        for i, c in enumerate(data.get("cards") or [], 1):
            if not str(c.get("front") or "").strip() or not str(c.get("back") or "").strip():
                errs.append(f"Card {i} needs a front and a back.")
            k = c.get("key") or ""
            if k in keys:
                errs.append(f"Card {i} repeats a key.")
            keys.add(k)
    elif kind == "game":
        binary = BANK_GAMES.get(key) == "binary"
        for i, it in enumerate(data.get("items") or [], 1):
            if not str(it.get("text") or "").strip() or not str(it.get("why") or "").strip():
                errs.append(f"Item {i} needs text and an explanation.")
            if binary and not isinstance(it.get("ok"), bool):
                errs.append(f"Item {i}: choose correct or comma splice.")
            if not binary and (not str(it.get("answer") or "").strip() or len([w for w in it.get("wrong") or [] if str(w).strip()]) < 2):
                errs.append(f"Item {i} needs the answer and two wrong options.")
    if kind == "question":
        seen = [ascii_int(k) for k in (data.get("choice_feedback") or {}) if ascii_int(k) is not None]
        if len(seen) != len(set(seen)):
            errs.append("Each choice can have only one feedback text.")
    return errs


def _creates_cycle(key, prereqs):
    seen, stack = set(), list(prereqs)
    while stack:
        s = stack.pop()
        if s == key:
            return True
        if s in seen:
            continue
        seen.add(s)
        stack += list(Skill.objects.filter(slug=s).values_list("prerequisites__slug", flat=True).exclude(prerequisites__slug=None))
    return False


# ---------- Write ----------


def apply(kind, key, data, new=False):
    """Write validated data to the live tables. Returns the item's key."""
    if kind == "section":
        Section.objects.filter(slug=key).update(title=data["title"], description=data.get("description", ""), icon=data.get("icon") or "book-open",
                                                console_edited=True)
    elif kind == "domain":
        w = data.get("weight")
        Domain.objects.filter(slug=key).update(name=data["name"], description=data.get("description", ""), weight=ascii_int(w),
                                               console_edited=True)
    elif kind == "skill":
        sk = Skill.objects.get(slug=key)
        dom = Domain.objects.get(slug=data["domain"])
        sk.name, sk.description, sk.objectives, sk.console_edited = data["name"], data.get("description", ""), [o for o in data.get("objectives") or [] if o.strip()], True
        if sk.domain_id != dom.id:
            sk.domain = dom
            sk.order = (Skill.objects.filter(domain=dom).order_by("-order").values_list("order", flat=True).first() or 0) + 1
            if sk.chapter:
                Chapter.objects.filter(pk=sk.chapter_id).update(domain=dom, order=sk.order)
        sk.save()
        if sk.chapter:
            Chapter.objects.filter(pk=sk.chapter_id).update(name=sk.name)
        sk.prerequisites.set(Skill.objects.filter(slug__in=data.get("prerequisites") or [], code__isnull=True))
    elif kind == "lesson":
        chapter = Chapter.objects.get(slug=data["chapter"])
        if new:
            key = data["slug"]
            # A new lesson starts as a draft; only the owner's publish action shows it to students.
            obj = Lesson(slug=key, status=Lesson.Status.DRAFT, order=(Lesson.all_objects.filter(chapter=chapter).count()))
        else:
            obj = Lesson.all_objects.get(slug=key)
        minutes = ascii_int(data.get("minutes")) or 8
        if minutes > 600:
            raise PublishError("Minutes must be 600 or less.")
        obj.chapter, obj.title, obj.minutes, obj.steps, obj.console_edited = chapter, data["title"], minutes, data["steps"], True
        obj.save()
        obj.skills.set(Skill.objects.filter(slug__in=data["skills"], code__isnull=True))
    elif kind == "question":
        skill = Skill.objects.get(slug=data["skill"], code__isnull=True)
        if new:
            key = data["slug"]
            obj = Question(slug=key, order=2000 + Question.all_objects.count())
        else:
            obj = Question.all_objects.get(slug=key)
        if obj.kind not in STRUCTURED_EDITABLE or data.get("kind") not in (None, *STRUCTURED_EDITABLE):
            raise PublishError("This question kind can't be edited in the console yet.")
        spr = data.get("type") == "spr"
        obj.skill, obj.difficulty, obj.passage, obj.prompt, obj.explanation = skill, data["difficulty"], data.get("passage", ""), data["prompt"], data["explanation"]
        obj.choices = [] if spr else [str(c) for c in data["choices"]]
        obj.answer = 0 if spr else data["answer"]
        obj.spr_answers = [str(a).strip() for a in data.get("spr_answers") or [] if str(a).strip()] if spr else None
        fb = {}
        for k, v in (data.get("choice_feedback") or {}).items():
            n = ascii_int(k)
            if not str(v).strip() or spr or n is None or n == data["answer"]:
                continue
            if str(n) in fb:  # "1" and "01" name the same choice
                raise PublishError("Each choice can have only one feedback text.")
            fb[str(n)] = v
        obj.choice_feedback = fb or None
        obj.diagnostic = bool(data.get("diagnostic"))
        obj.table = data.get("table") or None
        obj.console_edited = True
        obj.save()
    elif kind == "deck":
        deck = FlashDeck.all_objects.get(slug=key)
        deck.name, deck.meta, deck.icon, deck.console_edited = data["name"], data.get("meta", ""), data.get("icon") or "layers", True
        deck.save()
        keep = []
        for order, c in enumerate(data.get("cards") or []):
            k = c.get("key") or _new_key(c.get("front", ""))
            card = FlashCard.all_objects.filter(deck=deck, key=k).first() or FlashCard(deck=deck, key=k)
            card.front, card.back, card.example, card.order, card.archived, card.console_edited = c["front"], c["back"], c.get("example", ""), order, False, True
            card.save()
            keep.append(k)
        FlashCard.all_objects.filter(deck=deck).exclude(key__in=keep).update(archived=True, console_edited=True)
    elif kind == "game":
        keep = []
        for order, it in enumerate(data.get("items") or []):
            k = it.get("key") or f"{key[:20]}-{_new_key(it.get('text', ''))}"
            obj = GameItem.all_objects.filter(key=k).first() or GameItem(key=k, game=key)
            obj.text, obj.why, obj.order, obj.archived, obj.console_edited = it["text"], it["why"], order, False, True
            if BANK_GAMES[key] == "binary":
                obj.ok, obj.answer, obj.wrong = it["ok"], "", []
            else:
                obj.ok, obj.answer, obj.wrong = None, it["answer"], [w for w in it["wrong"] if str(w).strip()]
            obj.save()
            keep.append(k)
        GameItem.all_objects.filter(game=key).exclude(key__in=keep).update(archived=True, console_edited=True)
    return key


def _new_key(text):
    base = re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")[:30] or "item"
    return f"{base}-{secrets.token_hex(2)}"


def snapshot(kind, key, data, user, note):
    n = (ContentVersion.objects.filter(kind=kind, key=key).order_by("-number").values_list("number", flat=True).first() or 0) + 1
    return ContentVersion.objects.create(kind=kind, key=key, number=n, data=data, by=user, note=note[:200])


# ---------- Payloads ----------


def label(kind, key, obj):
    if kind == "game":
        return GAME_NAMES.get(key, key)
    if kind == "question":
        return " ".join(obj.prompt.split())[:90] if obj else key
    return getattr(obj, "title", None) or getattr(obj, "name", None) or key


def item_payload(kind, key):
    obj = get_live(kind, key) if not key.startswith("new-") else None
    draft = ContentDraft.objects.filter(kind=kind, key=key).first()
    if obj is None and draft is None:
        return None
    live = serialize(kind, obj) if obj else None
    out = {"kind": kind, "key": key, "label": label(kind, key, obj), "live": live, "draft": draft.data if draft else None,
           "draft_by": draft.updated_by.email if draft and draft.updated_by else None, "draft_at": draft.updated_at.isoformat() if draft else None,
           "archived": bool(getattr(obj, "archived", False)), "edited": bool(getattr(obj, "console_edited", False)), "new": obj is None,
           "versions": [{"number": v.number, "at": v.at.isoformat(), "by": v.by.email if v.by else "system", "note": v.note, "data": v.data}
                        for v in ContentVersion.objects.filter(kind=kind, key=key)[:30]],
           "errors": validate(kind, draft.data, key, new=obj is None) if draft else [],
           "status": getattr(obj, "status", None)}
    if kind == "lesson" and obj:
        out["publish_problems"] = unpublishable(obj)
    if kind == "question" and obj:
        lessons = [l.slug for l in Lesson.all_objects.filter(archived=False) if any(s.get("question") == key for s in l.steps if s.get("kind") == "check")]
        out["used_in"] = {"diagnostic": obj.diagnostic, "lessons": lessons,
                          "practice": not obj.diagnostic and not lessons and obj.status == Question.Status.PUBLISHED}
        since = timezone.now() - timedelta(days=30)
        agg = Answer.objects.filter(question=obj).aggregate(n=Count("id"), right=Count("id", filter=Q(correct=True)),
                                                            n30=Count("id", filter=Q(created_at__gte=since)),
                                                            r30=Count("id", filter=Q(created_at__gte=since, correct=True)))
        picks = dict(Answer.objects.filter(question=obj, choice__isnull=False).values_list("choice").annotate(n=Count("id")))
        out["stats"] = {**agg, "picks": {str(k): v for k, v in picks.items()}}
        if obj.kind not in STRUCTURED_EDITABLE:
            from learning.practice import public

            out["read_only"] = True
            out["public"] = public(obj)  # what students see, for the read-only preview
    if kind == "game":
        out["mode"] = BANK_GAMES[key]
    return out


def tree_payload():
    drafts = set(ContentDraft.objects.values_list("kind", "key"))
    new_drafts = list(ContentDraft.objects.filter(key__startswith="new-"))
    lessons_by_chapter = {}
    for l in Lesson.all_objects.all().order_by("order"):
        lessons_by_chapter.setdefault(l.chapter_id, []).append({"key": l.slug, "label": l.title, "archived": l.archived, "draft": ("lesson", l.slug) in drafts,
                                                       "status": l.status})
    qs_by_skill = {}
    for q in Question.all_objects.all().order_by("order"):
        qs_by_skill.setdefault(q.skill_id, []).append({"key": q.slug, "label": " ".join(q.prompt.split())[:70], "difficulty": q.difficulty,
                                                       "diagnostic": q.diagnostic, "archived": q.archived, "draft": ("question", q.slug) in drafts})
    for d in new_drafts:
        parent = d.data.get("skill") if d.kind == "question" else (d.data.get("skills") or [None])[0]
        sk = Skill.objects.filter(slug=parent).first()
        if not sk:
            continue
        entry = {"key": d.key, "label": (d.data.get("prompt") or d.data.get("title") or "New item")[:70], "draft": True, "new": True, "archived": False}
        if d.kind == "question":
            qs_by_skill.setdefault(sk.id, []).append({**entry, "difficulty": d.data.get("difficulty"), "diagnostic": False})
        elif sk.chapter_id:
            lessons_by_chapter.setdefault(sk.chapter_id, []).append(entry)
    exams = []
    for exam in ("sat", "act"):
        secs = []
        for sec in Section.objects.filter(exam=exam).prefetch_related("domains__skills").order_by("order"):
            doms = []
            for dom in sec.domains.all():
                doms.append({"key": dom.slug, "label": dom.name, "draft": ("domain", dom.slug) in drafts, "skills": [
                    {"key": sk.slug, "label": sk.name, "draft": ("skill", sk.slug) in drafts,
                     "lessons": lessons_by_chapter.get(sk.chapter_id, []), "questions": qs_by_skill.get(sk.id, [])}
                    for sk in dom.skills.all()]})
            secs.append({"key": sec.slug, "label": f"{sec.title or sec.name}", "draft": ("section", sec.slug) in drafts, "domains": doms})
        exams.append({"exam": exam, "label": exam.upper(), "sections": secs})
    decks = [{"key": d.slug, "label": d.name, "count": d.n, "draft": ("deck", d.slug) in drafts, "status": d.status}
             for d in FlashDeck.all_objects.annotate(n=Count("cards", filter=Q(cards__archived=False)))]
    games = [{"key": slug, "label": name, "bank": slug in BANK_GAMES, "count": GameItem.objects.filter(game=slug).count(),
              "draft": ("game", slug) in drafts} for slug, name, *_ in GAMES]
    return {"exams": exams, "decks": decks, "games": games, "drafts": len(drafts)}


# ---------- Views ----------


class TreeView(OpsView):
    def get(self, request):
        return Response(tree_payload())


class ItemView(OpsView):
    def get(self, request, kind, key):
        if kind not in KINDS:
            return Response({"detail": "Unknown content type."}, status=404)
        if kind == "game" and key in GAME_NAMES and key not in BANK_GAMES:
            return Response({"kind": "game", "key": key, "label": GAME_NAMES[key], "generated": True, "live": None, "draft": None, "versions": [],
                             "errors": [], "archived": False, "edited": False, "new": False})
        p = item_payload(kind, key)
        return Response(p) if p else Response({"detail": "Not found."}, status=404)

    def post(self, request, kind, key):
        """Save a draft: {data}."""
        if kind not in KINDS:
            return Response({"detail": "Unknown content type."}, status=404)
        if kind == "game" and key not in BANK_GAMES:
            return Response({"detail": "This game generates its items; there's no bank to edit."}, status=400)
        if not key.startswith("new-") and not get_live(kind, key):
            return Response({"detail": "Not found."}, status=404)
        data = request.data.get("data")
        if not isinstance(data, dict):
            return Response({"detail": "Nothing to save."}, status=400)
        ContentDraft.objects.update_or_create(kind=kind, key=key, defaults={"data": data, "updated_by": request.user})
        return Response(item_payload(kind, key))


class NewItemView(OpsView):
    def post(self, request):
        kind, parent = request.data.get("kind"), request.data.get("parent")
        if kind not in ("question", "lesson") or not Skill.objects.filter(slug=parent).exists():
            return Response({"detail": "Pick a skill to add to."}, status=400)
        key = f"new-{secrets.token_hex(4)}"
        ContentDraft.objects.create(kind=kind, key=key, data=blank(kind, parent), updated_by=request.user)
        record(request, "content.draft_created", kind, key, f"New {kind} in {parent}", risk=False)
        return Response(item_payload(kind, key), status=201)


class ItemActionView(OpsView):
    @transaction.atomic
    def post(self, request, kind, key, action):
        if kind not in KINDS:
            return Response({"detail": "Unknown content type."}, status=404)
        obj = get_live(kind, key) if not key.startswith("new-") else None
        draft = ContentDraft.objects.filter(kind=kind, key=key).first()
        if action == "publish":
            if not draft:
                return Response({"detail": "There are no changes to publish."}, status=400)
            new = obj is None
            if kind == "lesson" and obj is not None:  # lock first, so an archive can't slip in between validate and apply
                list(Lesson.all_objects.select_for_update().filter(pk=obj.pk).order_by().values_list("pk", flat=True))
            errs = validate(kind, draft.data, key, new=new)
            if errs:
                return Response({"detail": "Fix these before publishing.", "errors": errs}, status=400)
            before = serialize(kind, obj) if obj else None
            try:
                with transaction.atomic():  # a refused publish leaves no snapshot and no partial change behind
                    if obj and not ContentVersion.objects.filter(kind=kind, key=key).exists():
                        snapshot(kind, key, before, None, "Before first console edit")
                    final = apply(kind, key, draft.data, new=new)
            except PublishError as e:  # apply's own checks: a 400 with the reason
                return Response({"detail": "Fix these before publishing.", "errors": [str(e)]}, status=400)
            except ValueError:  # anything else is unexpected data: a 400, without internal messages
                logger.warning("Publishing %s %s failed", kind, key, exc_info=True)
                return Response({"detail": "Fix these before publishing.",
                                 "errors": ["This draft has a value the console can't save. Check its fields and try again."]}, status=400)
            after = serialize(kind, get_live(kind, final))
            snapshot(kind, final, after, request.user, str(request.data.get("note") or "")[:200])
            draft.delete()
            record(request, "content.publish", kind, final, label(kind, final, get_live(kind, final)), str(request.data.get("note") or ""),
                   before=before, after=after, risk=False)
            return Response(item_payload(kind, final))
        if action == "discard":
            if draft:
                draft.delete()
                record(request, "content.draft_discarded", kind, key, key, risk=False)
            return Response(item_payload(kind, key) or {"deleted": True})
        if action == "restore":
            v = ContentVersion.objects.filter(kind=kind, key=key, number=request.data.get("number")).first()
            if not v:
                return Response({"detail": "Version not found."}, status=404)
            ContentDraft.objects.update_or_create(kind=kind, key=key, defaults={"data": v.data, "updated_by": request.user})
            record(request, "content.restore_to_draft", kind, key, f"{key} v{v.number}", risk=False)
            return Response(item_payload(kind, key))
        if action in ("archive", "unarchive"):
            if kind not in ("question", "lesson") or not obj:
                return Response({"detail": "Only questions and lessons can be archived."}, status=400)
            reason, err = need_reason(request)
            if err:
                return err
            if action == "archive" and kind == "question":
                from learning.publishing import archive_refusal, lessons_using

                used = lessons_using([obj.slug], lock=True)
                if used:
                    return Response({"detail": archive_refusal(used), "blocking": sorted(used)}, status=409)
            if action == "unarchive" and kind == "lesson" and obj.status == Lesson.Status.PUBLISHED:
                from learning.publishing import archived_refs

                list(Lesson.all_objects.select_for_update().filter(pk=obj.pk).order_by().values_list("pk", flat=True))
                obj.refresh_from_db()  # re-read under the lock
                bad = archived_refs(obj, lock=True)
                if bad:  # the same blocker as unpublishable: the live lesson would point at archived questions
                    return Response({"detail": " ".join(f"Question {s} is archived; remove it from the lesson or restore it."
                                                        for s in bad), "blocking": bad}, status=409)
            obj.archived, obj.console_edited = action == "archive", True
            obj.save(update_fields=["archived", "console_edited"])
            record(request, f"content.{action}", kind, key, label(kind, key, obj), reason)
            return Response(item_payload(kind, key))
        return Response({"detail": "Unknown action."}, status=404)


class LessonStatusView(OwnerView):
    """Publish or unpublish a lesson (owner only, with a reason). Its decks and own questions go with it; see
    learning/publishing.py. This is the only way a lesson's status changes."""

    def post(self, request, key):
        lesson = Lesson.all_objects.filter(slug=key).first()
        if not lesson:
            return Response({"detail": "Lesson not found."}, status=404)
        status = request.data.get("status")
        if status not in Lesson.Status.values:
            return Response({"status": ["Choose published or draft."]}, status=400)
        reason, err = need_reason(request)
        if err:
            return err
        if status == lesson.status:
            return Response(item_payload("lesson", key))
        try:
            changed = set_lesson_status(lesson, status)
        except ValueError as e:
            return Response({"detail": str(e)}, status=400)
        record(request, "content.lesson_published" if status == Lesson.Status.PUBLISHED else "content.lesson_unpublished",
               "lesson", key, label("lesson", key, lesson), reason,
               before={"status": changed["status"]["before"]},
               after={"status": status, "questions": changed["questions"], "decks": changed["decks"]})
        return Response(item_payload("lesson", key))


class BulkView(OpsView):
    @transaction.atomic
    def post(self, request):
        action, keys, value = request.data.get("action"), request.data.get("keys") or [], request.data.get("value")
        reason, err = need_reason(request)
        if err:
            return err
        qs = Question.all_objects.filter(slug__in=keys)
        if not qs.exists():
            return Response({"detail": "Select some questions."}, status=400)
        if action == "difficulty" and value in ("easy", "medium", "hard"):
            changes = {"difficulty": value}
        elif action == "move_skill" and Skill.objects.filter(slug=value, code__isnull=True).exists():
            changes = {"skill": Skill.objects.get(slug=value, code__isnull=True)}
        elif action in ("archive", "unarchive"):
            changes = {"archived": action == "archive"}
            if action == "archive":  # the whole batch is refused if any question is in a published lesson
                from learning.publishing import archive_refusal, lessons_using

                used = lessons_using(qs.values_list("slug", flat=True), lock=True)
                if used:
                    return Response({"detail": archive_refusal(used), "blocking": sorted(used)}, status=409)
        else:
            return Response({"detail": "Pick an action and a value."}, status=400)
        n = 0
        for q in qs:
            before = serialize("question", q)
            if not ContentVersion.objects.filter(kind="question", key=q.slug).exists():
                snapshot("question", q.slug, before, None, "Before first console edit")
            for k, v in changes.items():
                setattr(q, k, v)
            q.console_edited = True
            q.save()
            snapshot("question", q.slug, serialize("question", q), request.user, f"Bulk: {action}")
            n += 1
        record(request, f"content.bulk_{action}", "question", ",".join(keys)[:60], f"{n} questions", reason,
               after={"keys": keys, "value": value if not isinstance(value, Skill) else value}, risk=action == "archive")
        return Response({"updated": n, "tree": tree_payload()})


class ContentSearchView(OpsView):
    def get(self, request):
        q = (request.query_params.get("q") or "").strip()
        if len(q) < 2:
            return Response({"results": []})
        out = []
        for x in Question.all_objects.filter(Q(prompt__icontains=q) | Q(slug__icontains=q) | Q(passage__icontains=q))[:15]:
            out.append({"kind": "question", "key": x.slug, "label": " ".join(x.prompt.split())[:90], "meta": f"{x.skill.name} · {x.difficulty}"})
        for x in Lesson.all_objects.filter(Q(title__icontains=q) | Q(slug__icontains=q))[:10]:
            out.append({"kind": "lesson", "key": x.slug, "label": x.title, "meta": "Lesson"})
        for x in Skill.objects.filter(Q(name__icontains=q) | Q(slug__icontains=q), code__isnull=True)[:10]:
            out.append({"kind": "skill", "key": x.slug, "label": x.name, "meta": x.domain.name})
        for x in FlashCard.objects.filter(Q(front__icontains=q) | Q(back__icontains=q)).select_related("deck")[:10]:
            out.append({"kind": "deck", "key": x.deck.slug, "label": x.front, "meta": f"Card in {x.deck.name}"})
        for x in GameItem.objects.filter(text__icontains=q)[:10]:
            out.append({"kind": "game", "key": x.game, "label": x.text, "meta": f"Item in {GAME_NAMES.get(x.game, x.game)}"})
        return Response({"results": out})


class SkillsListView(OpsView):
    """Light list for pickers (prerequisites, move to skill, lesson tags)."""

    def get(self, request):
        return Response({
            "skills": [{"key": s.slug, "label": s.name, "unit": s.domain.name, "exam": s.domain.section.exam,
                        "prereqs": list(s.prerequisites.values_list("slug", flat=True))}
                       for s in Skill.objects.filter(domain__section__isnull=False).select_related("domain__section").prefetch_related("prerequisites")],
            "domains": [{"key": d.slug, "label": f"{d.section.exam.upper()} · {d.name}"} for d in Domain.objects.filter(section__isnull=False).select_related("section")],
            "chapters": [{"key": c.slug, "label": c.name} for c in Chapter.objects.all()],
            "checks": [{"key": q.slug, "label": " ".join(q.prompt.split())[:70]} for q in Question.objects.filter(
                diagnostic=False, diagnostic_module__isnull=True, form_section__isnull=True)],
        })


# ---------- Test forms: full-length test or practice bank ----------


def forms_payload():
    from learning.models import Answer, PracticeForm, PracticeFormSection

    answers = dict(Answer.objects.filter(question__form_section__isnull=False)
                   .values_list("question__form_section__form").annotate(n=Count("id")).values_list("question__form_section__form", "n"))
    sections = defaultdict(list)
    for fs in (PracticeFormSection.objects.select_related("section").annotate(n=Count("questions"))
               .order_by("form", "order")):
        sections[fs.form_id].append({"name": fs.section.name, "questions": fs.n, "minutes": fs.time_minutes})
    rows = [{"code": f.code, "exam": f.exam, "usage": f.usage, "answers": answers.get(f.id, 0),
             "questions": sum(x["questions"] for x in sections[f.id]), "sections": sections[f.id]}
            for f in PracticeForm.objects.order_by("exam", "code")]
    return {"forms": rows, "usages": [{"key": k, "label": v} for k, v in PracticeForm.Usage.choices]}


class FormsView(OpsView):
    """Which practice forms stay whole for full-length tests, and which feed the practice bank."""

    def get(self, request):
        return Response(forms_payload())

    @transaction.atomic
    def post(self, request):
        from learning.models import PracticeForm

        reason, err = need_reason(request)
        if err:
            return err
        usage = request.data.get("usage")
        if usage not in PracticeForm.Usage.values:
            return Response({"usage": ["Choose full-length test or practice bank."]}, status=400)
        codes = request.data.get("codes")
        if not isinstance(codes, list) or not codes:
            return Response({"codes": ["Pick at least one form."]}, status=400)
        forms = list(PracticeForm.objects.select_for_update().filter(code__in=[str(c) for c in codes]))
        if len(forms) != len(set(codes)):
            return Response({"codes": ["Some of those forms don't exist."]}, status=400)
        changed = [f for f in forms if f.usage != usage]
        for f in changed:
            before = f.usage
            f.usage = usage
            f.save(update_fields=["usage"])
            record(request, "content.form_usage", "practice_form", f.id, f.code, reason,
                   before={"usage": before}, after={"usage": usage})
        return Response({**forms_payload(), "changed": len(changed)})
