from django.contrib import admin
from .models import BotRule, ChatMessage


@admin.register(BotRule)
class BotRuleAdmin(admin.ModelAdmin):
    list_display = ("pattern", "citation", "active", "order")
    list_editable = ("active", "order")
    search_fields = ("pattern", "answer", "citation")


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "citation", "created", "text_preview")
    list_filter = ("role",)
    search_fields = ("text", "user__username")

    @admin.display(description="Text")
    def text_preview(self, obj):
        return obj.text[:80]