from django.contrib import admin
from .models import FlaggedCase


@admin.register(FlaggedCase)
class FlaggedCaseAdmin(admin.ModelAdmin):
    list_display = ("user", "referred", "note", "updated")
    list_filter = ("referred",)
    search_fields = ("user__username", "note")