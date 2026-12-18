from django.conf import settings
from django.db import models


class BotRule(models.Model):
    pattern = models.CharField(max_length=200, help_text="Regular expression, matched case-insensitively")
    answer = models.TextField()
    citation = models.CharField(max_length=200, blank=True,
                                help_text='e.g. "Article 156, Law No 27/2016"')
    order = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return f"{self.pattern[:40]} → {self.citation or 'no citation'}"


class ChatMessage(models.Model):
    ROLE_USER = "u"
    ROLE_BOT = "b"
    ROLE_CHOICES = [(ROLE_USER, "User"), (ROLE_BOT, "Bot")]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="chat_messages", on_delete=models.CASCADE
    )
    role = models.CharField(max_length=1, choices=ROLE_CHOICES)
    text = models.TextField()
    citation = models.CharField(max_length=200, blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created"]

    def __str__(self):
        return f"{self.user.username} · {self.role} · {self.text[:40]}"