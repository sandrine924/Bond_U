from django.contrib import admin
from .models import Statistic, Distribution, ReferralService


@admin.register(Statistic)
class StatisticAdmin(admin.ModelAdmin):
    list_display = ("key", "value", "suffix", "label", "order")
    list_editable = ("order",)


@admin.register(Distribution)
class DistributionAdmin(admin.ModelAdmin):
    list_display = ("kind", "label", "value", "order")
    list_filter = ("kind",)


@admin.register(ReferralService)
class ReferralServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "district", "location", "order")
    list_filter = ("district",)