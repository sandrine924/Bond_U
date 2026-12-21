from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.views.decorators.http import require_POST
from .models import Course, Enrollment, Certificate
from . import services
from .qr import verify_qr_data_uri


def _sidebar(course, enrollment, active):
    """Common sidebar context for course/lesson/exam views."""
    return {
        "course": course,
        "enrollment": enrollment,
        "done_ids": services.done_module_ids(enrollment),
        "passed": services.passed(enrollment),
        "exam_url": reverse("learning:exam", args=[course.slug]),
        "active": active,
    }


def catalog(request):
    return render(request, "learning/catalog.html", {
        "courses": Course.objects.filter(published=True),
    })


@login_required
def dashboard(request):
    enrollments = Enrollment.objects.filter(user=request.user).select_related("course")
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
    ctx = _sidebar(course, enrollment, active="overview")
    ctx.update({
        "progress": services.progress_pct(enrollment),
        "total_modules": course.modules.count(),
    })
    return render(request, "learning/course.html", ctx)


@login_required
def lesson(request, slug, order):
    course = get_object_or_404(Course, slug=slug, published=True)
    enrollment, _ = Enrollment.objects.get_or_create(user=request.user, course=course)
    module = get_object_or_404(course.modules, order=order)
    total = course.modules.count()
    ctx = _sidebar(course, enrollment, active=module.pk)
    ctx.update({
        "module": module,
        "done": enrollment.module_progress.filter(module=module).exists(),
        "next_order": order + 1 if order + 1 < total else None,
        "total_modules": total,
    })
    return render(request, "learning/lesson.html", ctx)


@login_required
@require_POST
def mark_done(request, slug, order):
    course = get_object_or_404(Course, slug=slug, published=True)
    enrollment, _ = Enrollment.objects.get_or_create(user=request.user, course=course)
    module = get_object_or_404(course.modules, order=order)
    services.mark_module_done(enrollment, module)
    return redirect("learning:lesson", slug=slug, order=order)


@login_required
def exam(request, slug):
    course = get_object_or_404(Course, slug=slug, published=True)
    enrollment, _ = Enrollment.objects.get_or_create(user=request.user, course=course)
    unlocked = services.exam_unlocked(enrollment)

    score = passed_bool = feedback = None
    if request.method == "POST" and unlocked:
        score, passed_bool, feedback = services.submit_exam(enrollment, request.POST)

    ctx = _sidebar(course, enrollment, active="exam")
    ctx.update({
        "unlocked": unlocked,
        "questions": course.questions.prefetch_related("choices"),
        "score": score,
        "just_passed": passed_bool,
        "feedback": feedback,
        "best": services.best_score(enrollment),
        "pass_mark": services.PASS_MARK,
    })
    return render(request, "learning/exam.html", ctx)


@login_required
def grades(request):
    enrollments = Enrollment.objects.filter(user=request.user).select_related("course")
    rows = []
    for e in enrollments:
        rows.append({
            "course": e.course,
            "modules_done": e.module_progress.count(),
            "modules_total": e.course.modules.count(),
            "best": services.best_score(e),
            "passed": services.passed(e),
            "attempts": e.attempts.count(),
        })
    return render(request, "learning/grades.html", {"rows": rows})


@login_required
def awards(request):
    certs = (
        Certificate.objects.filter(enrollment__user=request.user)
        .select_related("enrollment__course")
    )
    return render(request, "learning/awards.html", {"certs": certs})


@login_required
def certificate(request, public_id):
    cert = get_object_or_404(
        Certificate, public_id=public_id, enrollment__user=request.user
    )
    qr_uri, verify_url = verify_qr_data_uri(request, cert.public_id)
    return render(request, "learning/certificate.html", {
        "cert": cert,
        "qr_uri": qr_uri,
        "verify_url": verify_url,
    })

def verify_certificate(request, public_id):
    """Public — no login. Shows minimal verifiable fields."""
    cert = (
        Certificate.objects.filter(public_id=public_id)
        .select_related("enrollment__course", "enrollment__user__profile")
        .first()
    )
    return render(request, "learning/verify.html", {"cert": cert})