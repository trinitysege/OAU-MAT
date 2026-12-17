from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Station(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        INACTIVE = "inactive", "Inactive"
        MAINTENANCE = "maintenance", "Maintenance"

    code = models.CharField(max_length=32, unique=True)
    name = models.CharField(max_length=120)
    location = models.CharField(max_length=180, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, validators=[MinValueValidator(-90), MaxValueValidator(90)])
    longitude = models.DecimalField(max_digits=9, decimal_places=6, validators=[MinValueValidator(-180), MaxValueValidator(180)])
    elevation_m = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.INACTIVE)
    api_token_hash = models.CharField(max_length=64, blank=True, editable=False)
    last_seen_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        indexes = [models.Index(fields=["status", "code"], name="app_station_status_code_idx")]

    def __str__(self):
        return f"{self.code} — {self.name}"


class Observation(models.Model):
    class QualityFlag(models.TextChoices):
        UNCHECKED = "unchecked", "Unchecked"
        VALID = "valid", "Valid"
        SUSPECT = "suspect", "Suspect"
        INVALID = "invalid", "Invalid"

    station = models.ForeignKey(Station, on_delete=models.PROTECT, related_name="observations")
    observed_at = models.DateTimeField(db_index=True)
    air_temperature_c = models.FloatField(null=True, blank=True, validators=[MinValueValidator(-90), MaxValueValidator(65)])
    relative_humidity_pct = models.FloatField(null=True, blank=True, validators=[MinValueValidator(0), MaxValueValidator(100)])
    wind_speed_m_s = models.FloatField(null=True, blank=True, validators=[MinValueValidator(0), MaxValueValidator(150)])
    wind_direction_deg = models.FloatField(null=True, blank=True, validators=[MinValueValidator(0), MaxValueValidator(360)])
    atmospheric_pressure_hpa = models.FloatField(null=True, blank=True, validators=[MinValueValidator(300), MaxValueValidator(1200)])
    rainfall_mm = models.FloatField(null=True, blank=True, validators=[MinValueValidator(0), MaxValueValidator(2000)])
    solar_radiation_w_m2 = models.FloatField(null=True, blank=True, validators=[MinValueValidator(0), MaxValueValidatorValidator(2000)])
    quality_flag = models.CharField(max_length=12, choices=QualityFlag.choices, default=QualityFlag.UNCHECKED)
    source_reference = models.CharField(max_length=120, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-observed_at"]
        constraints = [models.UniqueConstraint(fields=["station", "observed_at"], name="unique_station_observation_time")]
        indexes = [models.Index(fields=["station", "-observed_at"], name="app_observ_station_time_idx"), models.Index(fields=["quality_flag", "-observed_at"], name="app_observ_quality_time_idx")]

    def __str__(self):
        return f"{self.station.code} @ {self.observed_at:%Y-%m-%d %H:%M %Z}"
