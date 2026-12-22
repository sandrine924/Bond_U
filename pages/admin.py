from django.contrib import admin
from .models import (
    Statistic, Distribution, Province, District, Sector, ReferralService,
)


@admin.register(Statistic)
class StatisticAdmin(admin.ModelAdmin):
    list_display = ("key", "value", "suffix", "label", "order")
    list_editable = ("order",)


@admin.register(Distribution)
class DistributionAdmin(admin.ModelAdmin):
    list_display = ("kind", "label", "value", "order")
    list_filter = ("kind",)


class SectorInline(admin.TabularInline):
    model = Sector
    extra = 0
    ordering = ["order"]


@admin.register(Province)
class ProvinceAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "order")
    list_editable = ("order",)


@admin.register(District)
class DistrictAdmin(admin.ModelAdmin):
    list_display = ("name", "province", "code", "order")
    list_filter = ("province",)
    inlines = [SectorInline]


@admin.register(Sector)
class SectorAdmin(admin.ModelAdmin):
    list_display = ("name", "district", "order")
    list_filter = ("district__province", "district")
    search_fields = ("name", "district__name")


@admin.register(ReferralService)
class ReferralServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "kind", "district", "sector", "order")
    list_filter = ("kind", "district__province", "district")
    search_fields = ("name", "district__name")