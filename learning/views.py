from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST
from .models import Course, Enrollment
from . import services


def catalog(request):
    return render(request, "learning/catalog.html", {
        "courses": Course.objects.filter(published=True),
    })


@login_required
def dashboard(request):
    enrollments = (
        Enrollment.objects.filter(user=request.user)
        .select_related("course")
    )
    rows = []
    for e in enrollments:
        rows.append({
            "course": e.course,
            "progress": services.progress_pct(e),
            "done": services.done_module_ids(e),
            "passed": services.passed(e),
            "best": services.best_score(e),
            "total_modules": e.course.modules.count(),
        })
    return render(request, "learning/dashboard.html", {
        "rows": rows,
        "display_name": request.user.profile.display_name,
    })


@login_required
def course_overview(request, slug):
    course = get_object_or_404(Course, slug=slug, published=True)
    enrollment, _ = Enrollment.objects.get_or_create(user=request.user, course=course)
    return render(request, "learning/course.html", {
        "course": course,
        "enrollment": enrollment,
        "progress": services.progress_pct(enrollment),
        "done_ids": services.done_module_ids(enrollment),
        "passed": services.passed(enrollment),
        "total_modules": course.modules.count(),
    })


@login_required
def lesson(request, slug, order):
    course = get_object_or_404(Course, slug=slug, published=True)
    enrollment, _ = Enrollment.objects.get_or_create(user=request.user, course=course)
    module = get_object_or_404(course.modules, order=order)
    total = course.modules.count()
    return render(request, "learning/lesson.html", {
        "course": course,
        "enrollment": enrollment,
        "module": module,
        "done": enrollment.module_progress.filter(module=module).exists(),
        "done_ids": services.done_module_ids(enrollment),
        "next_order": order + 1 if order + 1 < total else None,
        "total_modules": total,
        "passed": services.passed(enrollment),
    })


@login_required
@require_POST
def mark_done(request, slug, order):
    course = get_object_or_404(Course, slug=slug, published=True)
    enrollment, _ = Enrollment.objects.get_or_create(user=request.user, course=course)
    module = get_object_or_404(course.modules, order=order)
    services.mark_module_done(enrollment, module)
    return redirect("learning:lesson", slug=slug, order=order)