from django.contrib import admin

from .models import (
    Answer,
    Attempt,
    Chapter,
    DailyActivity,
    DiagnosticForm,
    DiagnosticModule,
    Domain,
    Lesson,
    LessonProgress,
    Passage,
    PracticeForm,
    PracticeFormSection,
    Question,
    ScoreTable,
    Section,
    Skill,
    SkillMastery,
    SkillPrerequisite,
    UnitPlacement,
    Video,
    StudyProfile,
    TrapCode,
)


class PracticeFormSectionInline(admin.TabularInline):
    model = PracticeFormSection
    extra = 0


@admin.register(PracticeForm)
class PracticeFormAdmin(admin.ModelAdmin):
    list_display = ["code", "exam", "content_hash"]
    list_filter = ["exam"]
    search_fields = ["code"]
    inlines = [PracticeFormSectionInline]


class FormQuestionInline(admin.TabularInline):
    model = Question
    fk_name = "form_passage"
    extra = 0
    fields = ["num", "slug", "skill", "difficulty", "answer"]
    readonly_fields = ["slug"]
    show_change_link = True


@admin.register(Passage)
class PassageAdmin(admin.ModelAdmin):
    list_display = ["ref", "title", "form_section", "position"]
    list_filter = ["form_section__form", "form_section__section"]
    search_fields = ["title", "ref"]
    inlines = [FormQuestionInline]


@admin.register(ScoreTable)
class ScoreTableAdmin(admin.ModelAdmin):
    list_display = ["form_section", "version", "is_active", "is_estimated", "created_at"]
    list_filter = ["is_active", "is_estimated", "form_section__form"]


class DiagnosticModuleInline(admin.TabularInline):
    model = DiagnosticModule
    extra = 0


@admin.register(DiagnosticForm)
class DiagnosticFormAdmin(admin.ModelAdmin):
    list_display = ["code", "exam", "version", "is_active"]
    list_filter = ["exam", "is_active"]
    inlines = [DiagnosticModuleInline]


admin.site.register(TrapCode, list_display=["code", "description"])


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ["slug", "skill", "difficulty", "status", "diagnostic", "form_section", "subskill_code"]
    list_filter = ["skill__domain__section", "difficulty", "status", "diagnostic", "form_section", "subskill_code"]
    # status changes only with its lesson (ops publish action); archived only through the ops console, which
    # refuses to archive a question a published lesson uses.
    # slug: lesson steps name questions by slug, so a rename would break them.
    readonly_fields = ["status", "archived", "slug"]
    search_fields = ["slug", "prompt", "passage", "source_id", "subskill_code"]

    def get_readonly_fields(self, request, obj=None):
        return self.readonly_fields if obj is not None else ["status", "archived"]  # a new question still gets a slug

    def has_delete_permission(self, request, obj=None):
        from .publishing import lessons_using

        if obj is not None and lessons_using([obj.slug]):
            return False  # a published lesson uses it
        return super().has_delete_permission(request, obj)

    def delete_queryset(self, request, queryset):
        from .publishing import lessons_using

        used = lessons_using(queryset.values_list("slug", flat=True))
        if used:
            self.message_user(request, f"Not deleted, a published lesson uses them: {', '.join(sorted(used))}",
                              level="warning")
        super().delete_queryset(request, queryset.exclude(slug__in=used))


@admin.register(StudyProfile)
class StudyProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "exam", "test_date", "target_score", "daily_minutes", "xp", "onboarded"]
    list_filter = ["exam", "onboarded"]
    search_fields = ["user__email"]
    raw_id_fields = ["user"]


@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ["user", "kind", "exam", "status", "started_at", "submitted_at"]
    list_filter = ["kind", "exam", "status"]
    search_fields = ["user__email"]
    raw_id_fields = ["user"]


admin.site.register([Section, Domain, Chapter])


class SkillPrerequisiteInline(admin.TabularInline):
    model = SkillPrerequisite
    fk_name = "skill"
    raw_id_fields = ["prerequisite"]
    extra = 0


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "code", "domain", "chapter"]
    list_filter = ["domain__section", "test", "is_whole_test"]
    search_fields = ["name", "slug", "code"]
    inlines = [SkillPrerequisiteInline]


admin.site.register(UnitPlacement, list_display=["test", "order", "unit", "section"], list_filter=["test"])


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ["video_id", "title", "type", "status", "mux_playback_id", "priority"]
    list_filter = ["status", "type", "test", "priority"]
    search_fields = ["video_id", "title"]


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ["title", "slug", "chapter", "minutes", "status", "archived"]
    list_filter = ["chapter__domain__section", "status"]
    # status: only the owner's ops publish action changes it (learning/publishing.py). steps and archived: only the
    # ops console, which validates them (no archived or foreign draft questions in a live lesson).
    readonly_fields = ["status", "steps", "archived"]

    def get_queryset(self, request):
        return Lesson.all_objects.all()


admin.site.register(LessonProgress, list_display=["user", "lesson", "step", "passed_steps", "completed_at", "bookmarked"], raw_id_fields=["user"])
admin.site.register(Answer, list_display=["user", "question", "correct", "source", "created_at"], list_filter=["source", "correct"], raw_id_fields=["user"])
admin.site.register(SkillMastery, list_display=["user", "skill", "level", "correct", "attempted"], raw_id_fields=["user"])
admin.site.register(DailyActivity, list_display=["user", "date", "seconds"], raw_id_fields=["user"])
