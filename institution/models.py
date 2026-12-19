from django.db import models
from django.conf import settings


class FlaggedCase(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, related_name="flagged_case", on_delete=models.CASCADE
    )
    referred = models.BooleanField(default=False)
    note = models.CharField(max_length=300, blank=True)
    updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} – {'referred' if self.referred else 'open'}"