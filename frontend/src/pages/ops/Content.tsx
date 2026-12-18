import {
  ArrowDown, ArrowUp, ChevronDown, ChevronRight, Eye, GripVertical, History, Plus, RotateCcw, Search, Trash2, Upload, X,
} from "lucide-react";
import { useEffect, useMemo, useState, type ReactNode } from "react";
import { useSearchParams } from "react-router";
import { useToast } from "../../components/ds/feedback";
import { BoxView, Rich } from "../../components/learn/bits";
import { lines, toLines } from "../../components/learn/blocks/util";
import { BLOCKS, blockFor } from "../../components/learn/blocks/registry";
import { QuestionView } from "../../components/learn/questions/QuestionView";
import { kindFor } from "../../components/learn/questions/registry";
import { Badge, Empty, Failed, field, inputCls, Loading, OpsShell, Panel, ReasonDialog, Toggle } from "../../components/ops/ui";
import { ApiError } from "../../lib/api";
import { useLoad } from "../../lib/courses";
import type { PQuestion } from "../../lib/practice";
import { num, ops, useAdmin, when, type ContentNode, type Item, type Kind, type Lists, type Tree } from "../../lib/ops";

type Data = Record<string, unknown>;
const ta = `${inputCls} h-auto py-2 leading-relaxed`;

export default function OpsContent() {
  const [params, setParams] = useSearchParams();
  const kind = params.get("kind") as Kind | null;
  const key = params.get("key");
  const { data: tree, error, reload } = useLoad("ops-tree", ops.tree);
  const [treeState, setTree] = useState<Tree | null>(null);
  const lists = useLoad("ops-lists", ops.lists);
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [bulk, setBulk] = useState<{ action: string; value: string } | null>(null);
  const toast = useToast();
  const t = treeState ?? tree;
  const open = (k: Kind, id: string) => setParams({ kind: k, key: id });
  const refreshTree = async () => setTree(await ops.tree());

  return (
    <OpsShell title="Content" wide actions={t && <span className="text-[13px] text-slate">{t.drafts} unpublished draft{t.drafts === 1 ? "" : "s"}</span>}>
      <div className="flex flex-col gap-3 min-[1100px]:flex-row min-[1100px]:items-start">
        <div className="flex w-full shrink-0 flex-col gap-2 min-[1100px]:sticky min-[1100px]:top-[72px] min-[1100px]:w-[330px]">
          <ContentSearch onOpen={open} />
          {selected.size > 0 && (
            <div className="flex flex-wrap items-center gap-1.5 rounded-xl border border-blue/40 bg-sky p-2 text-[12px]">
              <strong>{selected.size} selected</strong>
              <select aria-label="Bulk action" className={`${inputCls} h-8 text-[12px]`} value="" onChange={(e) => e.target.value && setBulk({ action: e.target.value, value: "" })}>
                <option value="">Bulk action…</option><option value="difficulty">Change difficulty</option><option value="move_skill">Move to skill</option>
                <option value="archive">Archive</option><option value="unarchive">Unarchive</option>
              </select>
              <button type="button" onClick={() => setSelected(new Set())} className="ml-auto font-semibold text-slate">Clear</button>
            </div>
          )}
          <nav aria-label="Content tree" className="max-h-[calc(100svh-210px)] overflow-auto rounded-2xl border border-line bg-white p-2 text-[13px]">
            {error && <Failed onRetry={reload} />}
            {!t && !error && <Loading rows={10} />}
            {t && <TreeView tree={t} active={{ kind, key }} onOpen={open} selected={selected} setSelected={setSelected}
              onNew={async (k, parent) => { try { const it = await ops.newItem(k, parent); await refreshTree(); open(k, it.key); } catch (e) { toast.show({ tone: "dark", text: e instanceof ApiError ? e.message : "Couldn't create it." }); } }} />}
          </nav>
        </div>
        <div className="min-w-0 flex-1">
          {kind && key && lists.data ? <Editor key={`${kind}:${key}`} kind={kind} itemKey={key} lists={lists.data} onTree={refreshTree} onOpen={open} />
            : <Panel><Empty title="Pick something to edit" body="Choose a course, unit, skill, lesson, question, flashcard deck or game on the left. Changes stay in a draft until you publish." /></Panel>}
        </div>
      </div>
      <ReasonDialog open={!!bulk} title={`Bulk: ${bulk?.action.replace("_", " ")} (${selected.size} questions)`} cta="Apply" danger={bulk?.action === "archive"}
        onClose={() => setBulk(null)}
        changes={bulk && (bulk.action === "difficulty" || bulk.action === "move_skill") ? (
          <label className={field}>{bulk.action === "difficulty" ? "New difficulty" : "Move to skill"}
            <select className={inputCls} value={bulk.value} onChange={(e) => setBulk({ ...bulk, value: e.target.value })}>
              <option value="">Choose…</option>
              {bulk.action === "difficulty" ? ["easy", "medium", "hard"].map((d) => <option key={d}>{d}</option>)
                : lists.data?.skills.map((s) => <option key={s.key} value={s.key}>{s.exam.toUpperCase()} · {s.label}</option>)}
            </select>
          </label>
        ) : <>Archived questions disappear from practice, diagnostics and lesson checks but keep their answer history. Each change is versioned.</>}
        onConfirm={async (reason) => {
          const r = await ops.bulk({ action: bulk!.action, value: bulk!.value, keys: [...selected], reason });
          setTree(r.tree);
          setSelected(new Set());
          toast.show({ tone: "dark", text: `Updated ${r.updated} questions` });
        }} />
    </OpsShell>
  );
}

function ContentSearch({ onOpen }: { onOpen: (k: Kind, key: string) => void }) {
  const [q, setQ] = useState("");
  const [res, setRes] = useState<{ kind: Kind; key: string; label: string; meta: string }[]>([]);
  useEffect(() => {
    if (q.trim().length < 2) return setRes([]);
    const t = setTimeout(() => ops.contentSearch(q.trim()).then((r) => setRes(r.results)).catch(() => {}), 200);
    return () => clearTimeout(t);
  }, [q]);
  return (
    <div className="relative">
      <label className="flex h-10 items-center gap-2 rounded-[10px] border border-slate-300 bg-white px-3">
        <Search className="size-4 text-slate" aria-hidden="true" />
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search all content" aria-label="Search all content" className="flex-1 bg-transparent text-[13px] outline-none" />
        {q && <button type="button" aria-label="Clear" onClick={() => setQ("")} className="cursor-pointer text-slate"><X className="size-4" /></button>}
      </label>
      {res.length > 0 && (
        <ul className="absolute z-30 mt-1 max-h-[360px] w-full overflow-auto rounded-xl border border-line bg-white p-1 shadow-xl">
          {res.map((r, i) => (
            <li key={i}><button type="button" onClick={() => { onOpen(r.kind, r.key); setQ(""); }} className="flex w-full cursor-pointer flex-col rounded-lg px-2.5 py-1.5 text-left hover:bg-slate-50">
              <span className="truncate text-[13px] font-semibold">{r.label}</span><span className="text-[11px] text-slate">{r.kind} · {r.meta}</span>
            </button></li>
          ))}
        </ul>
      )}
    </div>
  );
}

function Node({ label, active, draft, archived, depth, onClick, open, onToggle, extra, badge }: {
  label: string; active?: boolean; draft?: boolean; archived?: boolean; depth: number; onClick?: () => void; open?: boolean; onToggle?: () => void; extra?: ReactNode; badge?: ReactNode;
}) {
  return (
    <div className={`group flex items-center gap-1 rounded-md pr-1 ${active ? "bg-sky" : "hover:bg-slate-50"}`} style={{ paddingLeft: depth * 12 }}>
      {onToggle ? <button type="button" onClick={onToggle} aria-expanded={open} aria-label={open ? "Collapse" : "Expand"} className="cursor-pointer p-0.5 text-slate">{open ? <ChevronDown className="size-3.5" /> : <ChevronRight className="size-3.5" />}</button> : <span className="w-[18px]" />}
      {extra}
      <button type="button" onClick={onClick} className={`min-w-0 flex-1 cursor-pointer truncate py-1 text-left ${active ? "font-semibold text-blue-deep" : ""} ${archived ? "text-slate-400 line-through" : ""}`} title={label}>{label}</button>
      {badge}
      {draft && <span className="size-2 shrink-0 rounded-full bg-amber-500" title="Unpublished draft" />}
    </div>
  );
}

function TreeView({ tree, active, onOpen, onNew, selected, setSelected }: {
  tree: Tree; active: { kind: string | null; key: string | null }; onOpen: (k: Kind, key: string) => void; onNew: (k: "question" | "lesson", parent: string) => void;
  selected: Set<string>; setSelected: (s: Set<string>) => void;
}) {
  const [open, setOpen] = useState<Set<string>>(() => new Set(["exam:sat"]));
  const tog = (id: string) => setOpen((s) => { const n = new Set(s); if (n.has(id)) n.delete(id); else n.add(id); return n; });
  const is = (k: string, key: string) => active.kind === k && active.key === key;
  const leaf = (k: Kind, n: ContentNode, depth: number, extra?: ReactNode, badge?: ReactNode) =>
    <Node key={`${k}:${n.key}`} label={n.label || "(untitled)"} depth={depth} draft={n.draft} archived={n.archived} active={is(k, n.key)} onClick={() => onOpen(k, n.key)} extra={extra} badge={badge} />;
  return (
    <div className="flex flex-col">
      {tree.exams.map((ex) => (
        <div key={ex.exam}>
          <Node label={ex.label} depth={0} open={open.has(`exam:${ex.exam}`)} onToggle={() => tog(`exam:${ex.exam}`)} onClick={() => tog(`exam:${ex.exam}`)} />
          {open.has(`exam:${ex.exam}`) && ex.sections.map((sec) => (
            <div key={sec.key}>
              <Node label={sec.label} depth={1} draft={sec.draft} active={is("section", sec.key)} open={open.has(`s:${sec.key}`)} onToggle={() => tog(`s:${sec.key}`)} onClick={() => onOpen("section", sec.key)} />
              {open.has(`s:${sec.key}`) && sec.domains.map((d) => (
                <div key={d.key}>
                  <Node label={d.label} depth={2} draft={d.draft} active={is("domain", d.key)} open={open.has(`d:${d.key}`)} onToggle={() => tog(`d:${d.key}`)} onClick={() => onOpen("domain", d.key)} />
                  {open.has(`d:${d.key}`) && d.skills.map((sk) => (
                    <div key={sk.key}>
                      <Node label={sk.label} depth={3} draft={sk.draft} active={is("skill", sk.key)} open={open.has(`k:${sk.key}`)} onToggle={() => tog(`k:${sk.key}`)} onClick={() => onOpen("skill", sk.key)}
                        badge={<span className="text-[10px] text-slate-400">{sk.lessons.length}L · {sk.questions.length}Q</span>} />
                      {open.has(`k:${sk.key}`) && (
                        <>
                          {sk.lessons.map((l) => leaf("lesson", l, 5, undefined, <Badge tone="blue">lesson</Badge>))}
                          {sk.questions.map((q) => leaf("question", q, 5,
                            !q.new ? <input type="checkbox" aria-label="Select for bulk action" checked={selected.has(q.key)} className="accent-blue-deep"
                              onChange={(e) => { const s = new Set(selected); if (e.target.checked) s.add(q.key); else s.delete(q.key); setSelected(s); }} /> : undefined,
                            <span className="text-[10px] text-slate-400">{q.diagnostic ? "diag · " : ""}{q.difficulty}</span>))}
                          <div className="flex gap-2 py-1" style={{ paddingLeft: 5 * 12 + 18 }}>
                            <button type="button" onClick={() => onNew("question", sk.key)} className="flex items-center gap-0.5 text-[12px] font-semibold text-blue-deep"><Plus className="size-3" />Question</button>
                            <button type="button" onClick={() => onNew("lesson", sk.key)} className="flex items-center gap-0.5 text-[12px] font-semibold text-blue-deep"><Plus className="size-3" />Lesson</button>
                          </div>
                        </>
                      )}
                    </div>
                  ))}
                </div>
              ))}
            </div>
          ))}
        </div>
      ))}
      <Node label="Flashcard decks" depth={0} open={open.has("decks")} onToggle={() => tog("decks")} onClick={() => tog("decks")} />
      {open.has("decks") && tree.decks.map((d) => leaf("deck", d, 1, undefined, <span className="text-[10px] text-slate-400">{d.count}</span>))}
      <Node label="Games" depth={0} open={open.has("games")} onToggle={() => tog("games")} onClick={() => tog("games")} />
      {open.has("games") && tree.games.map((g) => leaf("game", g, 1, undefined, <span className="text-[10px] text-slate-400">{g.bank ? g.count : "generated"}</span>))}
    </div>
  );
}

// ---------- Editor shell ----------

function Editor({ kind, itemKey, lists, onTree, onOpen }: { kind: Kind; itemKey: string; lists: Lists; onTree: () => void; onOpen: (k: Kind, key: string) => void }) {
  const toast = useToast();
  const { data, error, reload } = useLoad(`ops-item:${kind}:${itemKey}`, () => ops.item(kind, itemKey));
  const [item, setItem] = useState<Item | null>(null);
  const [work, setWork] = useState<Data | null>(null);
  const [dirty, setDirty] = useState(false);
  const [busy, setBusy] = useState(false);
  const [errors, setErrors] = useState<string[]>([]);
  const [publishing, setPublishing] = useState(false);
  const [note, setNote] = useState("");
  const [archiving, setArchiving] = useState(false);
  const [releasing, setReleasing] = useState(false);
  const { admin } = useAdmin();
  const [history, setHistory] = useState(false);
  const [preview, setPreview] = useState(true);
  const it = item ?? data;
  useEffect(() => {
    if (data && !item) {
      setItem(data);
      setWork((data.draft ?? data.live) as Data);
      setErrors(data.errors);
    }
  }, [data, item]);
  useEffect(() => {
    const warn = (e: BeforeUnloadEvent) => { if (dirty) e.preventDefault(); };
    window.addEventListener("beforeunload", warn);
    return () => window.removeEventListener("beforeunload", warn);
  }, [dirty]);
  if (error) return <Panel><Failed onRetry={reload} /></Panel>;
  if (it?.generated) return <Panel><Empty title={`${it.label} is generated`} body="This game makes up new items each round, so there's no item bank to edit." /></Panel>;
  if (!it || !work) return <Panel pad={false}><Loading rows={10} /></Panel>;
  const set = (patch: Data) => { setWork({ ...work, ...patch }); setDirty(true); };

  const saveDraft = async () => {
    setBusy(true);
    try {
      const r = await ops.saveDraft(kind, itemKey, work);
      setItem(r);
      setErrors(r.errors);
      setDirty(false);
      onTree();
      toast.show({ tone: "dark", text: r.errors.length ? "Draft saved. Fix the issues before publishing." : "Draft saved" });
    } catch (e) {
      toast.show({ tone: "dark", text: e instanceof ApiError ? e.message : "Couldn't save." });
    } finally {
      setBusy(false);
    }
  };
  const publish = async () => {
    setBusy(true);
    try {
      if (dirty) await ops.saveDraft(kind, itemKey, work);
      const r = await ops.itemAction(kind, itemKey, "publish", { note });
      setItem(r);
      setWork(r.live as Data);
      setErrors([]);
      setDirty(false);
      setPublishing(false);
      setNote("");
      onTree();
      toast.show({ tone: "dark", text: "Published. Students see it now." });
      if (r.key !== itemKey) onOpen(kind, r.key);
    } catch (e) {
      const errs = e instanceof ApiError ? ((e as ApiError & { errors?: string[] }).errors ?? []) : [];
      setPublishing(false);
      if (e instanceof ApiError) {
        const fresh = await ops.item(kind, itemKey).catch(() => null);
        if (fresh) setItem(fresh);
        setErrors(fresh?.errors.length ? fresh.errors : errs.length ? errs : [e.message]);
      }
      setBusy(false);
      return;
    }
    setBusy(false);
  };
  const discard = async () => {
    const r = await ops.itemAction(kind, itemKey, "discard");
    onTree();
    if (it.new) return onOpen(kind, "");
    setItem(r);
    setWork(r.live as Data);
    setErrors([]);
    setDirty(false);
  };

  const status = it.new ? <Badge tone="amber">new · not published</Badge> : it.archived ? <Badge tone="red">archived</Badge>
    : it.status === "draft" ? <Badge tone="amber">{({ lesson: "draft lesson", question: "draft question", deck: "draft deck" } as Record<string, string>)[kind] ?? "draft"} · hidden from students{kind === "lesson" ? "" : " until its lesson is published"}</Badge>
      : <Badge tone="green">live</Badge>;
  const lessonDraft = it.status === "draft";
  return (
    <div className="flex flex-col gap-3">
      <div className="flex flex-wrap items-center gap-2 rounded-2xl border border-line bg-white px-4 py-3">
        <div className="min-w-0 flex-1">
          <p className="text-[11px] font-bold uppercase tracking-[0.07em] text-slate">{kind}{!it.new && ` · ${itemKey}`}</p>
          <h2 className="truncate text-lg font-extrabold">{it.label}</h2>
          <p className="mt-0.5 flex flex-wrap items-center gap-1.5 text-[12px] text-slate">
            {status}{it.draft && <Badge tone="amber">draft by <span className="normal-case">{it.draft_by} · {when(it.draft_at)}</span></Badge>}{dirty && <Badge tone="amber">unsaved changes</Badge>}
            {it.edited && <span>Edited in console (deploys won't overwrite it)</span>}
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-1.5">
          {(kind === "question" || kind === "lesson") && <button type="button" onClick={() => setPreview(!preview)} aria-pressed={preview} className="btn btn-secondary btn-sm"><Eye className="size-3.5" />Preview</button>}
          <button type="button" onClick={() => setHistory(!history)} aria-pressed={history} className="btn btn-secondary btn-sm"><History className="size-3.5" />History ({it.versions.length})</button>
          {!it.new && kind === "lesson" && admin?.role === "owner" && (
            <button type="button" onClick={() => setReleasing(true)} disabled={lessonDraft && !!it.publish_problems?.length}
              title={lessonDraft ? it.publish_problems?.join(" ") || undefined : undefined} className="btn btn-secondary btn-sm disabled:opacity-50">
              {lessonDraft ? "Publish lesson" : "Unpublish lesson"}
            </button>
          )}
          {!it.new && (kind === "question" || kind === "lesson") && <button type="button" onClick={() => setArchiving(true)} className="btn btn-secondary btn-sm">{it.archived ? "Unarchive" : "Archive"}</button>}
          {(it.draft || dirty) && <button type="button" onClick={discard} className="btn btn-secondary btn-sm"><RotateCcw className="size-3.5" />Discard</button>}
          <button type="button" onClick={saveDraft} disabled={busy || !dirty} className="btn btn-secondary btn-sm disabled:opacity-50">Save draft</button>
          <button type="button" onClick={() => setPublishing(true)} disabled={busy || (!dirty && !it.draft)} className="btn btn-primary btn-sm disabled:opacity-50"><Upload className="size-3.5" />Publish</button>
        </div>
      </div>

      {errors.length > 0 && (
        <div role="alert" className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-[13px] text-red-800">
          <p className="font-semibold">Publishing is blocked until these are fixed:</p>
          <ul className="ml-4 list-disc">{errors.map((e) => <li key={e}>{e}</li>)}</ul>
        </div>
      )}
      {publishing && (
        <div className="flex flex-wrap items-end gap-2 rounded-xl border border-blue/40 bg-sky px-4 py-3">
          <label className={`${field} min-w-[240px] flex-1`}>What changed? (optional, shown in history)
            <input autoFocus value={note} onChange={(e) => setNote(e.target.value)} onKeyDown={(e) => e.key === "Enter" && publish()} className={inputCls} />
          </label>
          <button type="button" onClick={publish} disabled={busy} className="btn btn-primary btn-sm">{busy ? "Publishing…" : "Publish to students"}</button>
          <button type="button" onClick={() => setPublishing(false)} className="text-[13px] font-semibold text-slate">Cancel</button>
        </div>
      )}
      {history && <Versions item={it} current={work} onRestore={async (n) => { const r = await ops.itemAction(kind, itemKey, "restore", { number: n }); setItem(r); setWork(r.draft as Data); setDirty(false); setErrors(r.errors); onTree(); toast.show({ tone: "dark", text: `Version ${n} copied into the draft. Publish to make it live.` }); }} />}

      {kind === "question" && it.read_only && it.public ? <StructuredPreview q={it.public} d={work} />
        : kind === "question" ? <QuestionEditor d={work} set={set} item={it} lists={lists} preview={preview} />
          : kind === "lesson" ? <LessonEditor d={work} set={set} lists={lists} preview={preview} isNew={it.new} />
            : kind === "skill" ? <SkillEditor d={work} set={set} lists={lists} self={itemKey} />
              : kind === "section" ? <SimpleEditor d={work} set={set} fields={[["title", "Title"], ["description", "Description", true], ["icon", "Icon (lucide name)"]]} />
                : kind === "domain" ? <SimpleEditor d={work} set={set} fields={[["name", "Name"], ["description", "Description", true], ["weight", "Weight (% of test)"]]} />
                  : kind === "deck" ? <DeckEditor d={work} set={set} />
                    : kind === "game" ? <GameEditor d={work} set={set} mode={it.mode ?? "choice"} />
                      : null}

      <ReasonDialog open={releasing} title={lessonDraft ? "Publish lesson" : "Unpublish lesson"} danger={!lessonDraft} cta={lessonDraft ? "Publish" : "Unpublish"} onClose={() => setReleasing(false)}
        changes={lessonDraft
          ? <>Students will see this lesson, its flashcard deck, and its questions in practice, search and the tutor.</>
          : <>Hidden from students again, with its deck and the course-map questions no other published lesson uses. Progress is kept.</>}
        onConfirm={async (reason) => { const r = await ops.lessonStatus(itemKey, lessonDraft ? "published" : "draft", reason); setItem(r); onTree(); }} />
      <ReasonDialog open={archiving} title={it.archived ? "Unarchive" : "Archive"} danger={!it.archived} cta={it.archived ? "Unarchive" : "Archive"} onClose={() => setArchiving(false)}
        changes={it.archived ? <>Students will see this again.</> : <>Hidden from students everywhere (practice, diagnostics, lessons). Answer history is kept. You can unarchive later.</>}
        onConfirm={async (reason) => { const r = await ops.itemAction(kind, itemKey, it.archived ? "unarchive" : "archive", { reason }); setItem(r); onTree(); }} />
    </div>
  );
}

function Versions({ item, current, onRestore }: { item: Item; current: Data; onRestore: (n: number) => void }) {
  const [pick, setPick] = useState<number | null>(item.versions[0]?.number ?? null);
  const v = item.versions.find((x) => x.number === pick);
  return (
    <Panel title="Version history" pad={false}>
      {!item.versions.length ? <p className="p-4 text-[13px] text-slate">No versions yet. The first publish saves the original as version 1.</p> : (
        <div className="grid min-[900px]:grid-cols-[240px_1fr]">
          <ul className="max-h-[320px] overflow-auto border-b border-line min-[900px]:border-b-0 min-[900px]:border-r">
            {item.versions.map((x) => (
              <li key={x.number}><button type="button" onClick={() => setPick(x.number)} className={`flex w-full cursor-pointer flex-col px-4 py-2 text-left text-[13px] ${pick === x.number ? "bg-sky" : "hover:bg-slate-50"}`}>
                <span className="font-semibold">v{x.number} · {when(x.at)}</span><span className="text-[12px] text-slate">{x.by}{x.note && ` · ${x.note}`}</span>
              </button></li>
            ))}
          </ul>
          {v && (
            <div className="flex flex-col gap-2 p-4">
              <div className="flex items-center justify-between"><p className="text-[13px] font-semibold">Changes from v{v.number} to what you're editing</p>
                <button type="button" onClick={() => onRestore(v.number)} className="btn btn-secondary btn-sm"><RotateCcw className="size-3.5" />Restore v{v.number} to draft</button></div>
              <FieldDiff a={v.data} b={current} />
            </div>
          )}
        </div>
      )}
    </Panel>
  );
}

function FieldDiff({ a, b }: { a: Data; b: Data }) {
  const keys = [...new Set([...Object.keys(a), ...Object.keys(b)])].filter((k) => JSON.stringify(a[k]) !== JSON.stringify(b[k]));
  if (!keys.length) return <p className="text-[13px] text-slate">Identical.</p>;
  const show = (v: unknown) => (typeof v === "string" ? v : JSON.stringify(v, null, 1));
  return (
    <div className="max-h-[300px] overflow-auto">
      {keys.map((k) => (
        <div key={k} className="mb-2 text-[12px]">
          <p className="font-mono font-semibold">{k}</p>
          <pre className="whitespace-pre-wrap rounded bg-red-50 px-2 py-1 text-red-800">− {show(a[k])}</pre>
          <pre className="mt-0.5 whitespace-pre-wrap rounded bg-green-50 px-2 py-1 text-green-800">+ {show(b[k])}</pre>
        </div>
      ))}
    </div>
  );
}

// ---------- Kind editors ----------

const s = (v: unknown) => (v === null || v === undefined ? "" : String(v));
const arr = <T,>(v: unknown) => (Array.isArray(v) ? (v as T[]) : []);

function SimpleEditor({ d, set, fields }: { d: Data; set: (p: Data) => void; fields: [string, string, boolean?][] }) {
  return (
    <Panel>
      <div className="flex flex-col gap-3">
        {fields.map(([k, label, long]) => (
          <label key={k} className={field}>{label}
            {long ? <textarea rows={3} value={s(d[k])} onChange={(e) => set({ [k]: e.target.value })} className={ta} />
              : <input value={s(d[k])} onChange={(e) => set({ [k]: k === "weight" ? e.target.value.replace(/\D/g, "") : e.target.value })} className={inputCls} />}
          </label>
        ))}
      </div>
    </Panel>
  );
}

/** Structured kinds are edited in their course file. Here: how students see it, and its key. */
function StructuredPreview({ q, d }: { q: PQuestion; d: Data }) {
  const def = kindFor(q.kind);
  return (
    <div className="grid gap-3 min-[1300px]:grid-cols-[minmax(0,1fr)_400px]">
      <Panel>
        <div className="flex flex-col gap-3">
          <p className="rounded-lg bg-sky p-3 text-[13px] text-slate-700">This is a {def.kicker ? def.kicker.toLowerCase() : q.kind} question. Edit it in its course file under content/course, then run validate_course. This screen shows it read-only.</p>
          <QuestionView q={q} value={null} onChange={() => {}} confidence={null} onConfidence={() => {}} reveal={null} noConfidence />
        </div>
      </Panel>
      <Panel>
        <div className="flex flex-col gap-2 text-[13px]">
          <span className="font-semibold text-slate-600">Key (never sent to students before they answer)</span>
          <pre className="overflow-x-auto whitespace-pre-wrap rounded-lg bg-slate-50 p-3 font-mono text-[12px]">{JSON.stringify(d.key ?? {}, null, 2)}</pre>
          {s(d.explanation) && <><span className="font-semibold text-slate-600">Explanation</span><p>{s(d.explanation)}</p></>}
        </div>
      </Panel>
    </div>
  );
}

function QuestionEditor({ d, set, item, lists, preview }: { d: Data; set: (p: Data) => void; item: Item; lists: Lists; preview: boolean }) {
  const spr = d.type === "spr";
  const choices = arr<string>(d.choices);
  const fb = (d.choice_feedback ?? {}) as Record<string, string>;
  const st = item.stats;
  return (
    <div className={`grid gap-3 ${preview ? "min-[1300px]:grid-cols-[minmax(0,1fr)_400px]" : ""}`}>
      <Panel>
        <div className="flex flex-col gap-3">
          {item.new && <label className={field}>Slug (permanent id)<input value={s(d.slug)} onChange={(e) => set({ slug: e.target.value.toLowerCase().replace(/[^a-z0-9-]/g, "-") })} placeholder="sat-transitions-p12" className={`${inputCls} font-mono`} /></label>}
          <div className="grid grid-cols-[1fr_140px] gap-2 max-[600px]:grid-cols-1">
            <label className={field}>Skill<select value={s(d.skill)} onChange={(e) => set({ skill: e.target.value })} className={inputCls}>{lists.skills.map((k) => <option key={k.key} value={k.key}>{k.exam.toUpperCase()} · {k.unit} · {k.label}</option>)}</select></label>
            <label className={field}>Difficulty<select value={s(d.difficulty)} onChange={(e) => set({ difficulty: e.target.value })} className={inputCls}><option>easy</option><option>medium</option><option>hard</option></select></label>
          </div>
          <label className={field}>Passage (optional)<textarea rows={4} value={s(d.passage)} onChange={(e) => set({ passage: e.target.value })} className={`${ta} font-passage text-[14px]`} /></label>
          <label className={field}>Prompt<textarea rows={2} value={s(d.prompt)} onChange={(e) => set({ prompt: e.target.value })} className={ta} /></label>
          <div className="flex items-center gap-3 text-[13px]">
            <span className="font-semibold text-slate-600">Answer type</span>
            {(["choice", "spr"] as const).map((t) => (
              <label key={t} className="flex items-center gap-1.5"><input type="radio" name="qtype" checked={(d.type ?? "choice") === t} onChange={() => set({ type: t })} className="accent-blue-deep" />{t === "choice" ? "Multiple choice" : "Student-produced response"}</label>
            ))}
          </div>
          {!spr ? (
            <div className="flex flex-col gap-2">
              {choices.map((c, i) => (
                <div key={i} className={`flex flex-col gap-1.5 rounded-xl border p-2.5 ${d.answer === i ? "border-green-500 bg-green-50/50" : "border-line"}`}>
                  <div className="flex items-center gap-2">
                    <label className="flex shrink-0 items-center gap-1 text-[12px] font-semibold"><input type="radio" name="correct" checked={d.answer === i} onChange={() => set({ answer: i })} className="accent-green-600" />{"ABCDEFG"[i]}</label>
                    <input value={c} onChange={(e) => set({ choices: choices.map((x, j) => (j === i ? e.target.value : x)) })} aria-label={`Choice ${"ABCDEFG"[i]}`} className={`${inputCls} flex-1`} />
                    {choices.length > 2 && <button type="button" aria-label="Remove choice" onClick={() => { const nc = choices.filter((_, j) => j !== i); set({ choices: nc, answer: typeof d.answer === "number" && d.answer > i ? d.answer - 1 : d.answer === i ? 0 : d.answer }); }} className="cursor-pointer p-1 text-slate hover:text-red-600"><Trash2 className="size-3.5" /></button>}
                  </div>
                  {d.answer !== i && <input value={fb[String(i)] ?? ""} onChange={(e) => set({ choice_feedback: { ...fb, [String(i)]: e.target.value } })} placeholder="Why this wrong answer is tempting (shown after a miss)" aria-label={`Feedback for ${"ABCDEFG"[i]}`} className={`${inputCls} text-[12px]`} />}
                </div>
              ))}
              {choices.length < 5 && <button type="button" onClick={() => set({ choices: [...choices, ""] })} className="self-start text-[13px] font-semibold text-blue-deep">+ Add choice</button>}
            </div>
          ) : (
            <label className={field}>Accepted answers (one per line; numbers like 1/2 and 0.5 match each other)
              <textarea rows={3} value={arr<string>(d.spr_answers).join("\n")} onChange={(e) => set({ spr_answers: e.target.value.split("\n") })} className={`${ta} font-mono`} />
            </label>
          )}
          <label className={field}>Explanation<textarea rows={3} value={s(d.explanation)} onChange={(e) => set({ explanation: e.target.value })} className={ta} /></label>
          <label className="flex items-center gap-2 text-[13px] font-semibold"><Toggle checked={!!d.diagnostic} label="Use in the diagnostic" onChange={(v) => set({ diagnostic: v })} />Use in the diagnostic</label>
        </div>
      </Panel>
      <div className="flex flex-col gap-3">
        {preview && <Panel title="Preview as student"><QuestionPreview d={d} /></Panel>}
        {item.used_in && (
          <Panel title="Used in">
            <p className="flex flex-wrap gap-1.5 text-[13px]">
              {item.used_in.diagnostic && <Badge tone="navy">diagnostic</Badge>}
              {item.used_in.lessons.map((l) => <Badge key={l} tone="blue">lesson check · {l}</Badge>)}
              {item.used_in.practice && <Badge tone="green">practice</Badge>}
            </p>
          </Panel>
        )}
        {st && (
          <Panel title="How students do">
            <div className="grid grid-cols-2 gap-2 text-[13px]">
              <div><p className="text-[12px] text-slate">All time</p><p className="font-display text-xl font-extrabold">{st.n ? `${Math.round((100 * st.right) / st.n)}%` : "—"}</p><p className="text-[12px] text-slate">{num(st.n)} answers</p></div>
              <div><p className="text-[12px] text-slate">Last 30 days</p><p className="font-display text-xl font-extrabold">{st.n30 ? `${Math.round((100 * st.r30) / st.n30)}%` : "—"}</p><p className="text-[12px] text-slate">{num(st.n30)} answers</p></div>
            </div>
            {!spr && st.n > 0 && (
              <ul className="mt-3 flex flex-col gap-1 text-[12px]">
                {choices.map((_, i) => {
                  const n = st.picks[String(i)] ?? 0;
                  return <li key={i} className="flex items-center gap-2"><span className="w-4 font-semibold">{"ABCDEFG"[i]}</span>
                    <span className="h-2 flex-1 rounded bg-slate-100"><span className="block h-full rounded" style={{ width: `${(n / Math.max(1, st.n)) * 100}%`, background: d.answer === i ? "#16a34a" : "#94a3b8" }} /></span>
                    <span className="w-14 text-right tabular-nums">{Math.round((100 * n) / Math.max(1, st.n))}%</span></li>;
                })}
              </ul>
            )}
          </Panel>
        )}
      </div>
    </div>
  );
}

function QuestionPreview({ d }: { d: Data }) {
  const [picked, setPicked] = useState<number | null>(null);
  const choices = arr<string>(d.choices);
  const fb = (d.choice_feedback ?? {}) as Record<string, string>;
  return (
    <div className="flex flex-col gap-3 rounded-xl bg-canvas p-3">
      {s(d.passage) && <BoxView box={{ quote: s(d.passage) }} />}
      <p className="text-[15px] font-semibold leading-relaxed"><Rich text={s(d.prompt) || "(prompt)"} /></p>
      {d.type === "spr" ? <input disabled placeholder="Student types an answer" className="input h-11 bg-white" /> : (
        <div className="flex flex-col gap-1.5">
          {choices.map((c, i) => {
            const st = picked === null ? "" : i === d.answer ? "border-green-600 bg-green-50" : picked === i ? "border-red-500 bg-red-50" : "";
            return (
              <button key={i} type="button" onClick={() => setPicked(i)} className={`flex cursor-pointer items-start gap-2.5 rounded-xl border-2 bg-white px-3 py-2 text-left text-[14px] ${st || "border-line"}`}>
                <span className="grid size-6 shrink-0 place-items-center rounded-full border border-slate-300 text-[12px] font-bold">{"ABCDEFG"[i]}</span><Rich text={c || "(empty)"} />
              </button>
            );
          })}
        </div>
      )}
      {picked !== null && (
        <div className="rounded-xl bg-white p-3 text-[13px] leading-relaxed">
          <p className="font-semibold">{picked === d.answer ? "Correct." : "Not quite."}</p>
          {picked !== d.answer && fb[String(picked)] && <p className="mt-1 text-red-800">{fb[String(picked)]}</p>}
          <p className="mt-1 text-slate-700"><Rich text={s(d.explanation)} /></p>
          <button type="button" onClick={() => setPicked(null)} className="mt-1 text-[12px] font-semibold text-blue-deep">Reset</button>
        </div>
      )}
    </div>
  );
}

function LessonEditor({ d, set, lists, preview, isNew }: { d: Data; set: (p: Data) => void; lists: Lists; preview: boolean; isNew: boolean }) {
  const steps = arr<Data>(d.steps);
  const [drag, setDrag] = useState<number | null>(null);
  const [cur, setCur] = useState(0);
  const [skillQ, setSkillQ] = useState("");
  const skills = arr<string>(d.skills);
  const setSteps = (n: Data[]) => set({ steps: n });
  const move = (from: number, to: number) => {
    if (to < 0 || to >= steps.length || from === to) return;
    const n = [...steps];
    const [x] = n.splice(from, 1);
    n.splice(to, 0, x);
    setSteps(n);
    setCur(to);
  };
  const upd = (i: number, p: Data) => setSteps(steps.map((x, j) => (j === i ? { ...x, ...p } : x)));
  return (
    <div className={`grid gap-3 ${preview ? "min-[1300px]:grid-cols-[minmax(0,1fr)_400px]" : ""}`}>
      <div className="flex flex-col gap-3">
        <Panel>
          <div className="grid grid-cols-[1fr_110px] gap-2 max-[600px]:grid-cols-1">
            <label className={field}>Title<input value={s(d.title)} onChange={(e) => set({ title: e.target.value })} className={inputCls} /></label>
            <label className={field}>Minutes<input type="number" min={1} max={60} value={s(d.minutes)} onChange={(e) => set({ minutes: Number(e.target.value) })} className={inputCls} /></label>
          </div>
          {isNew && <label className={`${field} mt-2`}>Slug (permanent id)<input value={s(d.slug)} onChange={(e) => set({ slug: e.target.value.toLowerCase().replace(/[^a-z0-9-]/g, "-") })} className={`${inputCls} font-mono`} /></label>}
          <label className={`${field} mt-2`}>Chapter<select value={s(d.chapter)} onChange={(e) => set({ chapter: e.target.value })} className={inputCls}>{lists.chapters.map((c) => <option key={c.key} value={c.key}>{c.label}</option>)}</select></label>
          <div className={`${field} mt-2`}>Skills taught
            <div className="flex flex-wrap gap-1">{skills.map((k) => <span key={k} className="inline-flex items-center gap-1 rounded-md bg-sky px-1.5 py-0.5 text-[12px] text-blue-deep">{lists.skills.find((x) => x.key === k)?.label ?? k}<button type="button" aria-label={`Remove ${k}`} onClick={() => set({ skills: skills.filter((x) => x !== k) })}><X className="size-3" /></button></span>)}</div>
            <input value={skillQ} onChange={(e) => setSkillQ(e.target.value)} placeholder="Add a skill…" className={inputCls} />
            {skillQ.length > 1 && <div className="flex flex-wrap gap-1">{lists.skills.filter((x) => x.label.toLowerCase().includes(skillQ.toLowerCase()) && !skills.includes(x.key)).slice(0, 8).map((x) => <button key={x.key} type="button" onClick={() => { set({ skills: [...skills, x.key] }); setSkillQ(""); }} className="rounded-md border border-line px-1.5 py-0.5 text-[12px] font-normal">{x.exam.toUpperCase()} · {x.label}</button>)}</div>}
          </div>
        </Panel>
        <Panel title={`Steps (${steps.length})`} actions={
          <select aria-label="Add a step" value="" onChange={(e) => { if (e.target.value) { setSteps([...steps, structuredClone(BLOCKS[e.target.value].template)]); setCur(steps.length); } }} className={`${inputCls} h-8 text-[12px]`}>
            <option value="">+ Add step…</option>{Object.values(BLOCKS).map((b) => <option key={b.kind} value={b.kind}>{b.name}</option>)}
          </select>}>
          <ol className="flex flex-col gap-2">
            {steps.map((st, i) => (
              <li key={i} draggable onDragStart={() => setDrag(i)} onDragOver={(e) => e.preventDefault()} onDrop={() => { if (drag !== null) move(drag, i); setDrag(null); }}
                onFocus={() => setCur(i)} onClick={() => setCur(i)}
                className={`rounded-xl border p-3 ${cur === i ? "border-blue-deep" : "border-line"} ${drag === i ? "opacity-50" : ""}`}>
                <div className="mb-2 flex items-center gap-2">
                  <GripVertical className="size-4 cursor-grab text-slate-400" aria-hidden="true" />
                  <span className="text-[12px] font-bold">{i + 1}.</span><Badge tone="blue">{s(st.kind)}</Badge>
                  <span className="ml-auto flex gap-1">
                    <button type="button" aria-label="Move up" onClick={() => move(i, i - 1)} className="cursor-pointer rounded p-1 text-slate hover:bg-slate-100"><ArrowUp className="size-3.5" /></button>
                    <button type="button" aria-label="Move down" onClick={() => move(i, i + 1)} className="cursor-pointer rounded p-1 text-slate hover:bg-slate-100"><ArrowDown className="size-3.5" /></button>
                    <button type="button" aria-label="Delete step" onClick={() => { setSteps(steps.filter((_, j) => j !== i)); setCur(Math.max(0, i - 1)); }} className="cursor-pointer rounded p-1 text-slate hover:text-red-600"><Trash2 className="size-3.5" /></button>
                  </span>
                </div>
                <StepFields st={st} upd={(p) => upd(i, p)} lists={lists} />
              </li>
            ))}
          </ol>
          <p className="mt-2 text-[12px] text-slate">Drag to reorder. Text supports **bold** and [[highlight]].</p>
        </Panel>
      </div>
      {preview && (
        <div className="min-[1300px]:sticky min-[1300px]:top-[72px] min-[1300px]:self-start">
          <Panel title="Preview as student" actions={<span className="flex items-center gap-1 text-[12px]">
            <button type="button" disabled={cur <= 0} onClick={() => setCur(cur - 1)} aria-label="Previous step" className="rounded border border-line px-2 py-0.5 disabled:opacity-40">‹</button>
            Step {Math.min(cur + 1, steps.length)} / {steps.length}
            <button type="button" disabled={cur >= steps.length - 1} onClick={() => setCur(cur + 1)} aria-label="Next step" className="rounded border border-line px-2 py-0.5 disabled:opacity-40">›</button></span>}>
            {steps[cur] ? <StepPreview st={steps[cur]} lists={lists} /> : <p className="text-[13px] text-slate">No steps yet.</p>}
          </Panel>
        </div>
      )}
    </div>
  );
}

function StepFields({ st, upd, lists }: { st: Data; upd: (p: Data) => void; lists: Lists }) {
  const b = blockFor(st.kind);
  return (
    <div className="flex flex-col gap-2">
      {b?.titled !== false && <label className={field}>Title<input value={s(st.title)} onChange={(e) => upd({ title: e.target.value })} className={inputCls} /></label>}
      {b ? <b.Editor st={st} upd={upd} lists={lists} /> : <p className="text-[12px] text-red-600">Unknown step type “{s(st.kind)}”.</p>}
    </div>
  );
}

function StepPreview({ st, lists }: { st: Data; lists: Lists }) {
  const b = blockFor(st.kind);
  return (
    <div className="flex flex-col gap-3 rounded-xl bg-canvas p-4">
      <p className="text-[11px] font-bold uppercase tracking-[0.08em] text-blue-deep">{s(st.label) || s(st.kind)}</p>
      {b?.titled !== false && <h3 className="text-xl font-extrabold leading-tight"><Rich text={s(st.title) || "(title)"} /></h3>}
      {b && <b.Preview st={st} lists={lists} />}
    </div>
  );
}

function SkillEditor({ d, set, lists, self }: { d: Data; set: (p: Data) => void; lists: Lists; self: string }) {
  const [q, setQ] = useState("");
  const pre = arr<string>(d.prerequisites);
  const unlocks = useMemo(() => lists.skills.filter((x) => x.prereqs.includes(self)), [lists, self]);
  const label = (k: string) => lists.skills.find((x) => x.key === k)?.label ?? k;
  const H = Math.max(pre.length, unlocks.length, 1) * 34 + 16;
  return (
    <div className="grid gap-3 min-[1200px]:grid-cols-[minmax(0,1fr)_400px]">
      <Panel>
        <div className="flex flex-col gap-3">
          <label className={field}>Name<input value={s(d.name)} onChange={(e) => set({ name: e.target.value })} className={inputCls} /></label>
          <label className={field}>Description<textarea rows={2} value={s(d.description)} onChange={(e) => set({ description: e.target.value })} className={ta} /></label>
          <label className={field}>Objectives (one per line)<textarea rows={3} value={lines(d.objectives)} onChange={(e) => set({ objectives: toLines(e.target.value) })} className={ta} /></label>
          <label className={field}>Unit<select value={s(d.domain)} onChange={(e) => set({ domain: e.target.value })} className={inputCls}>{lists.domains.map((x) => <option key={x.key} value={x.key}>{x.label}</option>)}</select>
            <span className="font-normal text-slate">Edit the unit's weight by opening the unit in the tree.</span></label>
          <div className={field}>Prerequisites
            <div className="flex flex-wrap gap-1">{pre.map((k) => <span key={k} className="inline-flex items-center gap-1 rounded-md bg-sky px-1.5 py-0.5 text-[12px] text-blue-deep">{label(k)}<button type="button" aria-label={`Remove ${label(k)}`} onClick={() => set({ prerequisites: pre.filter((x) => x !== k) })}><X className="size-3" /></button></span>)}
              {!pre.length && <span className="font-normal text-slate">None</span>}</div>
            <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search skills to add…" className={inputCls} />
            {q.length > 1 && <div className="flex flex-wrap gap-1">{lists.skills.filter((x) => x.key !== self && !pre.includes(x.key) && x.label.toLowerCase().includes(q.toLowerCase())).slice(0, 10).map((x) => (
              <button key={x.key} type="button" onClick={() => { set({ prerequisites: [...pre, x.key] }); setQ(""); }} className="rounded-md border border-line px-1.5 py-0.5 text-[12px] font-normal">{x.exam.toUpperCase()} · {x.label}</button>
            ))}</div>}
          </div>
        </div>
      </Panel>
      <Panel title="Dependencies">
        <svg viewBox={`0 0 400 ${H}`} className="h-auto w-full" role="img" aria-label={`Prerequisites: ${pre.map(label).join(", ") || "none"}. Unlocks: ${unlocks.map((u) => u.label).join(", ") || "none"}.`}>
          {pre.map((k, i) => {
            const y = 16 + i * 34;
            return <g key={k}><path d={`M130 ${y + 12} C 160 ${y + 12}, 160 ${H / 2}, 145 ${H / 2}`} fill="none" stroke="#94a3b8" /><rect x="0" y={y} width="130" height="24" rx="6" fill="#f1f5f9" /><text x="8" y={y + 16} fontSize="11" fill="#101c38">{label(k).slice(0, 20)}</text></g>;
          })}
          <rect x="145" y={H / 2 - 14} width="110" height="28" rx="8" fill="#2563eb" /><text x="200" y={H / 2 + 4} fontSize="11" fill="#fff" textAnchor="middle" fontWeight="600">{s(d.name).slice(0, 17)}</text>
          {unlocks.map((u, i) => {
            const y = 16 + i * 34;
            return <g key={u.key}><path d={`M255 ${H / 2} C 265 ${H / 2}, 250 ${y + 12}, 270 ${y + 12}`} fill="none" stroke="#94a3b8" /><rect x="270" y={y} width="130" height="24" rx="6" fill="#eef4ff" /><text x="278" y={y + 16} fontSize="11" fill="#101c38">{u.label.slice(0, 20)}</text></g>;
          })}
        </svg>
        <p className="mt-1 flex justify-between text-[11px] text-slate"><span>Needs first</span><span>Unlocks</span></p>
      </Panel>
    </div>
  );
}

function DeckEditor({ d, set }: { d: Data; set: (p: Data) => void }) {
  const cards = arr<Data>(d.cards);
  const upd = (i: number, p: Data) => set({ cards: cards.map((c, j) => (j === i ? { ...c, ...p } : c)) });
  return (
    <div className="flex flex-col gap-3">
      <Panel>
        <div className="grid grid-cols-[1fr_1fr_160px] gap-2 max-[700px]:grid-cols-1">
          <label className={field}>Deck name<input value={s(d.name)} onChange={(e) => set({ name: e.target.value })} className={inputCls} /></label>
          <label className={field}>Subtitle<input value={s(d.meta)} onChange={(e) => set({ meta: e.target.value })} className={inputCls} /></label>
          <label className={field}>Icon<input value={s(d.icon)} onChange={(e) => set({ icon: e.target.value })} className={inputCls} /></label>
        </div>
      </Panel>
      <Panel title={`${cards.length} cards`} pad={false} actions={<button type="button" onClick={() => set({ cards: [...cards, { key: "", front: "", back: "", example: "" }] })} className="btn btn-secondary btn-sm"><Plus className="size-3.5" />Add card</button>}>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[720px] text-left text-[13px]">
            <thead className="bg-slate-50 text-slate-600"><tr><th className="px-3 py-2 font-semibold">Front</th><th className="px-2 py-2 font-semibold">Back</th><th className="px-2 py-2 font-semibold">Example</th><th /></tr></thead>
            <tbody>{cards.map((c, i) => (
              <tr key={i} className="border-t border-slate-100 align-top">
                {(["front", "back", "example"] as const).map((k) => <td key={k} className="px-2 py-1.5"><textarea rows={2} value={s(c[k])} onChange={(e) => upd(i, { [k]: e.target.value })} aria-label={`Card ${i + 1} ${k}`} className={`${ta} w-full text-[12px]`} /></td>)}
                <td className="px-2 py-1.5"><button type="button" aria-label="Remove card" onClick={() => set({ cards: cards.filter((_, j) => j !== i) })} className="p-1 text-slate hover:text-red-600"><Trash2 className="size-4" /></button></td>
              </tr>
            ))}</tbody>
          </table>
        </div>
        <p className="border-t border-line px-3 py-2 text-[12px] text-slate">Removed cards are archived, so students' review history for them is kept.</p>
      </Panel>
    </div>
  );
}

function GameEditor({ d, set, mode }: { d: Data; set: (p: Data) => void; mode: "binary" | "choice" }) {
  const items = arr<Data>(d.items);
  const upd = (i: number, p: Data) => set({ items: items.map((c, j) => (j === i ? { ...c, ...p } : c)) });
  return (
    <Panel title={`${items.length} items`} pad={false} actions={<button type="button" onClick={() => set({ items: [...items, mode === "binary" ? { key: "", text: "", ok: false, why: "" } : { key: "", text: "", answer: "", wrong: ["", ""], why: "" }] })} className="btn btn-secondary btn-sm"><Plus className="size-3.5" />Add item</button>}>
      <div className="overflow-x-auto">
        <table className="w-full min-w-[760px] text-left text-[13px]">
          <thead className="bg-slate-50 text-slate-600"><tr>
            <th className="px-3 py-2 font-semibold">{mode === "binary" ? "Sentence" : "Text (use ___ for the blank)"}</th>
            {mode === "binary" ? <th className="px-2 py-2 font-semibold">Answer</th> : <><th className="px-2 py-2 font-semibold">Correct</th><th className="px-2 py-2 font-semibold">Wrong options</th></>}
            <th className="px-2 py-2 font-semibold">Why</th><th />
          </tr></thead>
          <tbody>{items.map((c, i) => (
            <tr key={i} className="border-t border-slate-100 align-top">
              <td className="px-2 py-1.5"><textarea rows={2} value={s(c.text)} onChange={(e) => upd(i, { text: e.target.value })} aria-label={`Item ${i + 1} text`} className={`${ta} w-full text-[12px]`} /></td>
              {mode === "binary" ? (
                <td className="px-2 py-1.5"><select value={c.ok ? "1" : "0"} onChange={(e) => upd(i, { ok: e.target.value === "1" })} aria-label={`Item ${i + 1} answer`} className={`${inputCls} h-8 text-[12px]`}><option value="1">Correct</option><option value="0">Comma splice</option></select></td>
              ) : (
                <>
                  <td className="px-2 py-1.5"><input value={s(c.answer)} onChange={(e) => upd(i, { answer: e.target.value })} aria-label={`Item ${i + 1} correct`} className={`${inputCls} h-8 w-[130px] text-[12px]`} /></td>
                  <td className="px-2 py-1.5"><div className="flex flex-col gap-1">{arr<string>(c.wrong).map((w, j) => <input key={j} value={w} onChange={(e) => upd(i, { wrong: arr<string>(c.wrong).map((x, k) => (k === j ? e.target.value : x)) })} aria-label={`Item ${i + 1} wrong ${j + 1}`} className={`${inputCls} h-8 w-[130px] text-[12px]`} />)}</div></td>
                </>
              )}
              <td className="px-2 py-1.5"><textarea rows={2} value={s(c.why)} onChange={(e) => upd(i, { why: e.target.value })} aria-label={`Item ${i + 1} why`} className={`${ta} w-full text-[12px]`} /></td>
              <td className="px-2 py-1.5"><button type="button" aria-label="Remove item" onClick={() => set({ items: items.filter((_, j) => j !== i) })} className="p-1 text-slate hover:text-red-600"><Trash2 className="size-4" /></button></td>
            </tr>
          ))}</tbody>
        </table>
      </div>
    </Panel>
  );
}
