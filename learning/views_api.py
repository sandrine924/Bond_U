import json
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from .qr import verify_qr_data_uri

from .models import Course, Enrollment, ModuleProgress, ExamAttempt
from . import services


@login_required
def content_dump(request):
    """
    Everything the client needs to learn offline for this user's enrolled courses:
    - course metadata
    - modules (title, body)
    - questions + choices WITHOUT is_correct (scoring happens server-side at sync)
    - current progress snapshot (done module orders, best exam score per course)
    """
    enrollments = Enrollment.objects.filter(user=request.user).select_related("course")
    courses_payload = []
    progress = {"done": {}, "best": {}}

    for e in enrollments:
        c = e.course
        done_orders = list(
            e.module_progress.order_by("module__order").values_list("module__order", flat=True)
        )
        progress["done"][c.slug] = done_orders
        best = e.attempts.order_by("-score").values_list("score", flat=True).first()
        progress["best"][c.slug] = best or 0

        courses_payload.append({
            "slug": c.slug,
            "title": c.title,
            "description": c.description,
            "icon": c.icon,
            "modules": [
                {"order": m.order, "title": m.title, "body": m.body}
                for m in c.modules.all()
            ],
            "questions": [
                {
                    "id": q.pk,
                    "order": q.order,
                    "text": q.text,
                    "choices": [
                        {"id": ch.pk, "text": ch.text}   # deliberately no is_correct
                        for ch in q.choices.all()
                    ],
                }
                for q in c.questions.prefetch_related("choices")
            ],
        })

    return JsonResponse({
        "version": services.content_version(),
        "courses": courses_payload,
        "progress": progress,
    })


@login_required
@require_POST
@csrf_exempt   # CSRF is enforced by session auth; the JS sends X-CSRFToken too, harmless
def sync(request):
    """
    Replay the client's offline outbox. Server timestamps and scoring win.
    Body: {"outbox": [ {"kind": "module_done", "course": "...", "order": 0},
                       {"kind": "exam_attempt", "course": "...", "answers": {"q1": "2", ...}} ]}
    """
    try:
        payload = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "invalid JSON"}, status=400)

    outbox = payload.get("outbox", [])
    accepted = 0
    rejected = 0
    results = {"best": {}}

    for item in outbox:
        kind = item.get("kind")
        course_slug = item.get("course")
        if not course_slug:
            rejected += 1
            continue

        try:
            course = Course.objects.get(slug=course_slug, published=True)
        except Course.DoesNotExist:
            rejected += 1
            continue

        enrollment, _ = Enrollment.objects.get_or_create(user=request.user, course=course)

        if kind == "module_done":
            order = int(item.get("order", -1))
            module = course.modules.filter(order=order).first()
            if module:
                services.mark_module_done(enrollment, module)
                accepted += 1
            else:
                rejected += 1

        elif kind == "exam_attempt":
            answers = item.get("answers", {})
            score, passed_bool, _ = services.submit_exam(enrollment, answers)
            results["best"][course_slug] = max(
                results["best"].get(course_slug, 0), score
            )
            accepted += 1

        else:
            rejected += 1

    return JsonResponse({"accepted": accepted, "rejected": rejected, "best": results})
#Certificate View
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
