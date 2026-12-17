from django.utils import timezone
from .models import Enrollment, ModuleProgress, ExamAttempt, Certificate


def progress_pct(enrollment):
    """0–100. Each module counts 1; passing the exam counts 1."""
    total = enrollment.course.modules.count() + 1
    if total == 0:
        return 0
    done = enrollment.module_progress.count() + int(
        enrollment.attempts.filter(passed=True).exists()
    )
    return round(done / total * 100)


def done_module_ids(enrollment):
    return set(enrollment.module_progress.values_list("module_id", flat=True))


def passed(enrollment):
    return enrollment.attempts.filter(passed=True).exists()


def best_score(enrollment):
    best = enrollment.attempts.order_by("-score").values_list("score", flat=True).first()
    return best if best is not None else None


def mark_module_done(enrollment, module):
    ModuleProgress.objects.get_or_create(enrollment=enrollment, module=module)


def content_version():
    """Monotonic-ish version for the offline cache (Step 9)."""
    latest = (
        Course.objects.order_by("-updated")
        .values_list("updated", flat=True)
        .first()
    )
    return int(latest.timestamp()) if latest else 0