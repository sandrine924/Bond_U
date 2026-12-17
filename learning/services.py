from django.utils import timezone
from .models import Course, Enrollment, ModuleProgress, ExamAttempt, Certificate

PASS_MARK = 70


def progress_pct(enrollment):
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
    latest = (
        Course.objects.order_by("-updated")
        .values_list("updated", flat=True)
        .first()
    )
    return int(latest.timestamp()) if latest else 0


def exam_unlocked(enrollment):
    return enrollment.module_progress.count() >= enrollment.course.modules.count()


def submit_exam(enrollment, post):
    """
    Score the exam server-side. `post` is request.POST.
    Returns (score_pct, passed_bool, feedback_list).
    feedback_list: [{'question': q, 'chosen': choice_or_None, 'correct': choice, 'ok': bool}]
    """
    questions = list(enrollment.course.questions.prefetch_related("choices"))
    if not questions:
        return 0, False, []

    correct_count = 0
    feedback = []
    for q in questions:
        chosen_id = post.get(f"q{q.pk}")
        correct_choice = q.choices.filter(is_correct=True).first()
        chosen_choice = None
        ok = False
        if chosen_id:
            try:
                chosen_choice = q.choices.get(pk=int(chosen_id))
                ok = chosen_choice.pk == correct_choice.pk
            except (ValueError, q.choices.model.DoesNotExist):
                chosen_choice = None
        correct_count += int(ok)
        feedback.append({
            "question": q,
            "chosen": chosen_choice,
            "correct": correct_choice,
            "ok": ok,
        })

    score = round(correct_count / len(questions) * 100)
    passed_bool = score >= PASS_MARK

    ExamAttempt.objects.create(
        enrollment=enrollment,
        score=score,
        passed=passed_bool,
    )

    if passed_bool:
        Certificate.objects.get_or_create(
            enrollment=enrollment,
            defaults={"final_score": score},
        )
        # If already existed with a lower score, keep the highest on the cert
        cert = enrollment.certificate
        if score > cert.final_score:
            cert.final_score = score
            cert.save(update_fields=["final_score"])

    return score, passed_bool, feedback