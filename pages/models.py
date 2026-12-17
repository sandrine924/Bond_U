from django.db import models


class Statistic(models.Model):
    key = models.CharField(max_length=80, unique=True)
    value = models.FloatField()
    label = models.CharField(max_length=200)
    suffix = models.CharField(max_length=10, blank=True)   # "%", "", ...
    source = models.CharField(max_length=200, default="NISR Marriage and Divorce Factsheet 2025")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return f"{self.label}: {self.value}{self.suffix}"


class Distribution(models.Model):
    """For province / duration bar charts on the analytics page."""
    kind = models.CharField(max_length=30)         # "province", "duration"
    label = models.CharField(max_length=80)
    value = models.PositiveIntegerField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]
        unique_together = [("kind", "label")]

    def __str__(self):
        return f"{self.kind} – {self.label} ({self.value})"


class ReferralService(models.Model):
    name = models.CharField(max_length=120)
    description = models.CharField(max_length=200)
    district = models.CharField(max_length=60)
    location = models.CharField(max_length=200)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return f"{self.name} ({self.district})"