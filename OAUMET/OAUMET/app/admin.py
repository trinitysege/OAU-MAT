from django.contrib import admin

from .models import Observation, Station


@admin.register(Station)
class StationAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "status", "latitude", "longitude", "last_seen_at", "updated_at")
    list_filter = ("status",)
    search_fields = ("code", "name", "location")
    readonly_fields = ("created_at", "updated_at", "last_seen_at", "api_token_hash")


@admin.register(Observation)
class ObservationAdmin(admin.ModelAdmin):
    list_display = ("station", "observed_at", "air_temperature_c", "relative_humidity_pct", "quality_flag")
    list_filter = ("quality_flag", "station")
    search_fields = ("station__code", "source_reference")
    date_hierarchy = "observed_at"
    list_select_related = ("station",)
    readonly_fields = ("created_at",)
