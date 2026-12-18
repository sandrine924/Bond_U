from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from .models import ChatMessage
from . import services


@login_required
def chat(request):
    if request.method == "POST":
        services.answer(request.user, request.POST.get("q", ""))
        return redirect("assistant:chat")

    messages = list(
        ChatMessage.objects.filter(user=request.user).order_by("created")
    )
    if not messages:
        # Seed the welcome message once, persisted so it doesn't re-add each reload
        ChatMessage.objects.create(
            user=request.user,
            role=ChatMessage.ROLE_BOT,
            text=(
                "Hello! Ask me about marriage registration, property regimes, "
                "Article 156, Abunzi or divorce."
            ),
        )
        messages = list(ChatMessage.objects.filter(user=request.user).order_by("created"))

    return render(request, "assistant/chat.html", {
        "messages": messages,
        "disclaimer": services.DISCLAIMER,
    })