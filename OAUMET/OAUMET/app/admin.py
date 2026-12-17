from django.contrib import admin
from .models import Observation,Station,posts
@admin.register(Station)
class StationAdmin(admin.ModelAdmin):
    list_display=("code","name","status","latitude","longitude")
    list_filter=("status",)
    search_fields=("code","name","location")
@admin.register(Observation)
class ObservationAdmin(admin.ModelAdmin):
    list_display=("station","observed_at","air_temperature_c","relative_humidity_pct","quality_flag")
    list_filter=("quality_flag","station")
    search_fields=("station__code","source_reference")
    date_hierarchy="observed_at"
admin.site.register(posts)
