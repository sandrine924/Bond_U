from functools import wraps
from django.db.models import Count, Max, Q
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from accounts.models import CoupleProfile
from learning.models import Course, Enrollment, ExamAttempt, Certificate
from pages.models import Distribution, Statistic
from .models import FlaggedCase


def staff_required(view):
    @wraps(view)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.profile.is_staff_role:
            return redirect("accounts:staff_login")
        return view(request, *args, **kwargs)
    return _wrapped


def _bars(rows, max_value):
    """Turn queryset/dict rows into list for the .br template block."""
    out = []
    for label, value in rows:
        pct = round(value / max_value * 100) if max_value else 0
        out.append({"label": label, "value": value, "pct": pct})
    return out


@staff_required
def analytics(request):
    provinces = Distribution.objects.filter(kind="province")
    durations = Distribution.objects.filter(kind="duration")

    province_max = max((p.value for p in provinces), default=0)
    duration_max = max((d.value for d in durations), default=0)

    # Live learner metrics
    total_learners = CoupleProfile.objects.filter(is_staff_role=False).count()
    total_enrollments = Enrollment.objects.count()
    total_attempts = ExamAttempt.objects.count()
    total_passed = ExamAttempt.objects.filter(passed=True).values(
        "enrollment__user"
    ).distinct().count()
    total_certificates = Certificate.objects.count()

    # Course-level breakdown
    courses = Course.objects.all()
    course_rows = []
    for c in courses:
        e_count = Enrollment.objects.filter(course=c).count()
        passed_users = (
            ExamAttempt.objects.filter(enrollment__course=c, passed=True)
            .values("enrollment__user").distinct().count()
        )
        course_rows.append({
            "course": c,
            "enrollments": e_count,
            "passed_users": passed_users,
        })

    # Headline stats from the fixture (NISR)
    nisr = {s.key: s for s in Statistic.objects.all()}

    return render(request, "institution/analytics.html", {
        "provinces": _bars([(p.label, p.value) for p in provinces], province_max),
        "durations": _bars([(d.label, d.value) for d in durations], duration_max),
        "total_learners": total_learners,
        "total_enrollments": total_enrollments,
        "total_attempts": total_attempts,
        "total_passed": total_passed,
        "total_certificates": total_certificates,
        "course_rows": course_rows,
        "nisr": nisr,
    })


@staff_required
def cms(request):
    courses = Course.objects.all().order_by("order")
    return render(request, "institution/cms.html", {"courses": courses})


@staff_required
@require_POST
def cms_toggle(request, slug):
    course = get_object_or_404(Course, slug=slug)
    course.published = not course.published
    course.save(update_fields=["published", "updated"])
    return redirect("institution:cms")


@staff_required
def users(request):
    profiles = (
        CoupleProfile.objects.filter(is_staff_role=False)
        .select_related("user")
        .order_by("user__username")
    )
    rows = []
    for p in profiles:
        enrollments = Enrollment.objects.filter(user=p.user)
        modules_done = sum(e.module_progress.count() for e in enrollments)
        modules_total = sum(e.course.modules.count() for e in enrollments) or 0
        best = (
            ExamAttempt.objects.filter(enrollment__user=p.user)
            .aggregate(m=Max("score"))["m"]
        )
        certificates = Certificate.objects.filter(enrollment__user=p.user).count()
        flag = getattr(p.user, "flagged_case", None)

        # quick signals (PRD: "risk indicators")
        signals = []
        if best is not None and best < 70:
            signals.append("exam failed")
        if modules_done and best is None:
            signals.append("studying, no exam yet")
        if p.user.chat_messages.filter(text__icontains="divorce").exists():
            signals.append("asked about divorce")
        if p.user.chat_messages.filter(text__icontains="156").exists():
            signals.append("asked about Article 156")

        rows.append({
            "profile": p,
            "user": p.user,
            "modules_done": modules_done,
            "modules_total": modules_total,
            "best": best,
            "certificates": certificates,
            "referred": bool(flag and flag.referred),
            "signals": signals,
        })

    return render(request, "institution/users.html", {"rows": rows})


@staff_required
@require_POST
def flag_toggle(request, user_id):
    profile = get_object_or_404(CoupleProfile, user_id=user_id, is_staff_role=False)
    flag, _ = FlaggedCase.objects.get_or_create(user=profile.user)
    flag.referred = not flag.referred
    flag.save()
    return redirect("institution:users")