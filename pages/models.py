from django.db import models


class Statistic(models.Model):
    key = models.CharField(max_length=80, unique=True)
    value = models.FloatField()
    label = models.CharField(max_length=200)
    suffix = models.CharField(max_length=10, blank=True)
    source = models.CharField(
        max_length=200, default="NISR Marriage and Divorce Factsheet 2025"
    )
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return f"{self.label}: {self.value}{self.suffix}"


class Distribution(models.Model):
    kind = models.CharField(max_length=30)
    label = models.CharField(max_length=80)
    value = models.PositiveIntegerField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]
        unique_together = [("kind", "label")]

    def __str__(self):
        return f"{self.kind} – {self.label} ({self.value})"


# ---------- Administrative hierarchy: Province → District → Sector ----------

class Province(models.Model):
    name = models.CharField(max_length=60, unique=True)
    code = models.CharField(max_length=10, unique=True)   # KIG, NOR, SOU, EAS, WES
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.name


class District(models.Model):
    province = models.ForeignKey(Province, related_name="districts", on_delete=models.CASCADE)
    name = models.CharField(max_length=80)
    code = models.CharField(max_length=12, unique=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["province__order", "order"]
        unique_together = [("province", "name")]

    def __str__(self):
        return f"{self.name} ({self.province.code})"


class Sector(models.Model):
    district = models.ForeignKey(District, related_name="sectors", on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["district__order", "order"]
        unique_together = [("district", "name")]

    def __str__(self):
        return f"{self.name} – {self.district.name}"


class ReferralService(models.Model):
    SERVICE_TYPES = [
        ("abunzi", "Abunzi committee"),
        ("legal_aid", "Legal aid (Access to Justice Bureau)"),
        ("counsellor", "Family counsellor"),
        ("registrar", "Civil registrar"),
    ]
    kind = models.CharField(max_length=20, choices=SERVICE_TYPES, default="abunzi")
    name = models.CharField(max_length=120)
    description = models.CharField(max_length=200)
    district = models.ForeignKey(District, related_name="referrals", on_delete=models.CASCADE)
    sector = models.ForeignKey(
        Sector, related_name="referrals", on_delete=models.SET_NULL, null=True, blank=True
    )
    location = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return f"{self.name} – {self.district.name}"