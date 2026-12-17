from django.urls import path

from . import views
from .telemetry_views import receive_observations

urlpatterns = [
    path("", views.home, name="home"),
    path("stations/", views.station_list, name="station-list"),
    path("stations/<int:pk>/", views.station_detail, name="station-detail"),
    path("observations/import/", views.observation_upload, name="observation-upload"),
    path("observations/export.csv", views.observation_export, name="observation-export"),
    path("api/v1/observations/", receive_observations, name="telemetry-ingest"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),
]
