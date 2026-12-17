from django.contrib import admin
from .models import (
    Course, Module, Question, Choice,
    Enrollment, ModuleProgress, ExamAttempt, Certificate,
)


class ModuleInline(admin.TabularInline):
    model = Module
    extra = 0
    ordering = ["order"]


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "published", "order", "updated")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [ModuleInline]


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 0
    ordering = ["order"]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("course", "order", "text")
    list_filter = ("course",)
    inlines = [ChoiceInline]


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("user", "course", "created")
    list_filter = ("course",)


@admin.register(ExamAttempt)
class ExamAttemptAdmin(admin.ModelAdmin):
    list_display = ("enrollment", "score", "passed", "taken_at")
    list_filter = ("passed",)


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ("public_id", "enrollment", "final_score", "issued_at")


admin.site.register(ModuleProgress)