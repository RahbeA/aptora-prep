"""Actillion admin: review drafts, approve or retire prompts, add rejected answers, see the calendar."""

import datetime as dt

from django import forms
from django.contrib import admin, messages
from django.db.models import Count, Max
from django.template.response import TemplateResponse
from django.urls import path, reverse

from . import engine, loader
from .daily import et_date
from .models import Answer, DailySnapshot, Prompt, Puzzle, PuzzlePrompt, RejectedText, Template, WrongAnswer


class AnswerInline(admin.TabularInline):
    model = Answer
    extra = 1
    fields = ("display", "canonical", "aliases", "prior", "added_after_launch")


class WrongAnswerInline(admin.TabularInline):
    model = WrongAnswer
    extra = 1
    fields = ("text", "message")


class PromptForm(forms.ModelForm):
    class Meta:
        model = Prompt
        fields = "__all__"

    def clean_rule(self):
        rule = self.cleaned_data.get("rule")
        kind = self.cleaned_data.get("kind")
        if rule and kind:
            try:
                engine.validate_rule(rule, loader.VARIABLES.get(kind, []))
            except engine.RuleError as e:
                raise forms.ValidationError(str(e))
        return rule


@admin.register(Prompt)
class PromptAdmin(admin.ModelAdmin):
    form = PromptForm
    list_display = ("text", "section", "status", "source", "difficulty", "answer_count", "last_used")
    list_filter = ("status", "section", "source", "difficulty", "template")
    search_fields = ("text", "notes")
    inlines = [AnswerInline, WrongAnswerInline]
    actions = ["approve", "retire", "back_to_draft"]
    readonly_fields = ("created_by", "created_at")
    fieldsets = (
        (None, {"fields": ("text", "section", "status", "difficulty", "notes")}),
        ("How it's checked", {"fields": ("kind", "rule", "format", "template", "params"), "classes": ("collapse",)}),
        ("Where it came from", {"fields": ("source", "created_by", "created_at")}),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(n_answers=Count("answers", distinct=True),
                                                      last_date=Max("slots__puzzle__date"))

    @admin.display(description="answers", ordering="n_answers")
    def answer_count(self, obj):
        return obj.n_answers

    @admin.display(description="last used", ordering="last_date")
    def last_used(self, obj):
        return obj.last_date or "never"

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        prompt = form.instance
        if prompt.status == Prompt.Status.APPROVED:
            self._check(request, prompt, demote=True)

    def _check(self, request, prompt, demote=False) -> bool:
        try:
            loader.check_prompt_data(loader.prompt_data(prompt))
        except (ValueError, engine.RuleError) as e:
            if demote:
                Prompt.objects.filter(pk=prompt.pk).update(status=Prompt.Status.DRAFT)
            self.message_user(request, f"{prompt.text}: {e}. Left as a draft.", messages.ERROR)
            return False
        if prompt.answers.count() < 10:
            self.message_user(request, f"{prompt.text}: only {prompt.answers.count()} answers on the key.",
                              messages.WARNING)
        return True

    @admin.action(description="Approve (can be scheduled)")
    def approve(self, request, queryset):
        ok = 0
        for prompt in queryset:
            if self._check(request, prompt):
                prompt.status = Prompt.Status.APPROVED
                prompt.save(update_fields=["status"])
                ok += 1
        self.message_user(request, f"Approved {ok} prompt(s).")

    @admin.action(description="Retire (never schedule again)")
    def retire(self, request, queryset):
        n = queryset.update(status=Prompt.Status.RETIRED)
        self.message_user(request, f"Retired {n} prompt(s). Days already scheduled keep them.")

    @admin.action(description="Move back to draft")
    def back_to_draft(self, request, queryset):
        n = queryset.update(status=Prompt.Status.DRAFT)
        self.message_user(request, f"{n} prompt(s) moved back to draft.")


@admin.register(Template)
class TemplateAdmin(admin.ModelAdmin):
    list_display = ("id", "section", "kind", "enabled")


@admin.register(RejectedText)
class RejectedTextAdmin(admin.ModelAdmin):
    list_display = ("norm_text", "count", "prompt_text", "puzzle_number")
    list_select_related = ("puzzle_prompt__prompt", "puzzle_prompt__puzzle")
    search_fields = ("norm_text", "puzzle_prompt__prompt__text")
    list_filter = ("puzzle_prompt__prompt__section",)
    actions = ["add_as_accepted"]

    @admin.display(description="prompt")
    def prompt_text(self, obj):
        return obj.puzzle_prompt.prompt.text

    @admin.display(description="puzzle")
    def puzzle_number(self, obj):
        return f"#{obj.puzzle_prompt.puzzle.number}"

    @admin.action(description="Add as accepted (future players only; scores stay frozen)")
    def add_as_accepted(self, request, queryset):
        added = skipped = 0
        for row in queryset.select_related("puzzle_prompt__prompt"):
            prompt = row.puzzle_prompt.prompt
            if prompt.kind != "set":
                # Number, point and line prompts are decided by their rule, not the list.
                skipped += 1
                continue
            _, created = Answer.objects.get_or_create(
                prompt=prompt,
                canonical=row.norm_text,
                defaults={"display": row.norm_text[:1].upper() + row.norm_text[1:], "prior": 0,
                          "added_after_launch": True},
            )
            prompt.wrong_answers.filter(text=row.norm_text).delete()
            row.delete()
            added += created
        self.message_user(request, f"Added {added} answer(s). Nobody's score changes; the next players get credit.")
        if skipped:
            self.message_user(request, f"Skipped {skipped}: math prompts are decided by their rule. Edit the rule instead.",
                              messages.WARNING)


class SlotInline(admin.TabularInline):
    model = PuzzlePrompt
    extra = 0
    fields = ("order", "prompt")
    raw_id_fields = ("prompt",)


@admin.register(Puzzle)
class PuzzleAdmin(admin.ModelAdmin):
    list_display = ("number", "date", "status")
    list_filter = ("status",)
    date_hierarchy = "date"
    inlines = [SlotInline]
    change_list_template = "admin/actillion/puzzle_changelist.html"

    def get_urls(self):
        return [
            path("calendar/", self.admin_site.admin_view(self.calendar_view), name="actillion_calendar"),
        ] + super().get_urls()

    def calendar_view(self, request):
        today = et_date()
        try:
            start = dt.date.fromisoformat(request.GET.get("from", ""))
        except ValueError:
            start = today - dt.timedelta(days=today.weekday())
        days = [start + dt.timedelta(days=i) for i in range(42)]
        puzzles = {
            p.date: p
            for p in Puzzle.objects.filter(date__in=days).prefetch_related("slots__prompt")
        }
        weeks, missing = [], 0
        for w in range(6):
            row = []
            for day in days[w * 7:(w + 1) * 7]:
                p = puzzles.get(day)
                if p is None and day >= today:
                    missing += 1
                row.append({
                    "date": day,
                    "puzzle": p,
                    "today": day == today,
                    "slots": [(s.prompt.section, s.prompt) for s in p.slots.all()] if p else [],
                    "url": reverse("admin:actillion_puzzle_change", args=[p.pk]) if p else "",
                })
            weeks.append(row)
        context = {
            **self.admin_site.each_context(request),
            "title": "Actillion schedule",
            "weeks": weeks,
            "missing": missing,
            "prev": (start - dt.timedelta(days=42)).isoformat(),
            "next": (start + dt.timedelta(days=42)).isoformat(),
            "opts": self.model._meta,
        }
        return TemplateResponse(request, "admin/actillion/calendar.html", context)


@admin.register(DailySnapshot)
class DailySnapshotAdmin(admin.ModelAdmin):
    list_display = ("puzzle", "players", "avg", "frozen_at")
    readonly_fields = ("puzzle", "histogram", "players", "avg", "shares", "frozen_at")

    def has_add_permission(self, request):
        return False
