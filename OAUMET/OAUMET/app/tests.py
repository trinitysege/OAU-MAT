from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone

from .models import Observation, Station


class StationAndObservationTests(TestCase):
    def setUp(self):
        self.station = Station.objects.create(
            code="OAU-TEST-01", name="Test Station", location="Ile-Ife, Nigeria",
            latitude=Decimal("7.520000"), longitude=Decimal("4.520000"),
            status=Station.Status.ACTIVE,
        )
        get_user_model().objects.create_user(
            username="data-admin", password="test-password-123", is_staff=True,
        )

    def test_station_coordinates_are_validated(self):
        station = Station(code="BAD", name="Bad", latitude=Decimal("95"), longitude=Decimal("4"))
        with self.assertRaises(ValidationError):
            station.full_clean()

    def test_observation_measurements_are_validated(self):
        item = Observation(station=self.station, observed_at=timezone.now(), relative_humidity_pct=105)
        with self.assertRaises(ValidationError):
            item.full_clean()

    def test_station_observation_timestamp_must_be_unique(self):
        stamp = timezone.now().replace(microsecond=0)
        Observation.objects.create(station=self.station, observed_at=stamp)
        duplicate = Observation(station=self.station, observed_at=stamp)
        with self.assertRaises(ValidationError):
            duplicate.full_clean()

    def test_public_pages_load(self):
        self.assertContains(self.client.get("/"), "Meteorological Data Depository")
        self.assertEqual(self.client.get("/stations/").status_code, 200)
        self.assertContains(self.client.get(f"/stations/{self.station.pk}/"), "OAU-TEST-01")

    def test_import_page_requires_staff_login(self):
        self.assertEqual(self.client.get("/observations/import/").status_code, 302)

    def test_staff_can_import_valid_csv(self):
        self.client.login(username="data-admin", password="test-password-123")
        payload = (
            "station_code,observed_at,air_temperature_c,relative_humidity_pct,"
            "wind_speed_m_s,wind_direction_deg,atmospheric_pressure_hpa,"
            "rainfall_mm,solar_radiation_w_m2,quality_flag,source_reference\n"
            "OAU-TEST-01,2026-12-17T09:00:00+01:00,30.2,75,2.1,180,1008,0,450,valid,sensor-01\n"
        )
        response = self.client.post("/observations/import/", {
            "file": SimpleUploadedFile("observations.csv", payload.encode("utf-8"), content_type="text/csv"),
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Observation.objects.count(), 1)
        self.assertEqual(Observation.objects.get().air_temperature_c, 30.2)

    def test_import_rejects_unknown_station_without_partial_write(self):
        self.client.login(username="data-admin", password="test-password-123")
        payload = (
            "station_code,observed_at,air_temperature_c,relative_humidity_pct,"
            "wind_speed_m_s,wind_direction_deg,atmospheric_pressure_hpa,"
            "rainfall_mm,solar_radiation_w_m2,quality_flag,source_reference\n"
            "UNKNOWN,2026-12-17T09:00:00+01:00,30.2,75,2.1,180,1008,0,450,valid,test\n"
        )
        response = self.client.post("/observations/import/", {
            "file": SimpleUploadedFile("observations.csv", payload.encode("utf-8"), content_type="text/csv"),
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Observation.objects.count(), 0)

    def test_export_requires_staff_and_returns_csv(self):
        self.assertEqual(self.client.get("/observations/export.csv").status_code, 302)
        self.client.login(username="data-admin", password="test-password-123")
        response = self.client.get("/observations/export.csv")
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/csv", response["Content-Type"])
        self.assertIn("station_code", response.content.decode("utf-8-sig"))



class StationTelemetryAPITests(TestCase):
    def setUp(self):
        import hashlib
        self.station = Station.objects.create(
            code="OAU-TLM-01", name="Telemetry Test Station",
            latitude=Decimal("7.520000"), longitude=Decimal("4.520000"),
            status=Station.Status.ACTIVE,
            api_token_hash=hashlib.sha256(b"test-device-secret").hexdigest(),
        )
        self.headers = {
            "HTTP_X_STATION_CODE": "OAU-TLM-01",
            "HTTP_X_STATION_TOKEN": "test-device-secret",
        }

    def post_batch(self, rows, **headers):
        import json
        return self.client.post(
            "/api/v1/observations/",
            data=json.dumps({"observations": rows}),
            content_type="application/json",
            **(headers or self.headers),
        )

    def test_unauthenticated_station_is_rejected(self):
        response = self.client.post(
            "/api/v1/observations/",
            data='{"observations":[{"observed_at":"2026-12-17T10:00:00+01:00"}]}',
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 401)

    def test_authenticated_device_posts_observations(self):
        response = self.post_batch([{
            "observed_at": "2026-12-17T10:00:00+01:00",
            "air_temperature_c": 31.1,
            "relative_humidity_pct": 70,
            "wind_speed_m_s": 2.5,
            "wind_direction_deg": 180,
            "atmospheric_pressure_hpa": 1008,
            "rainfall_mm": 0,
            "solar_radiation_w_m2": 500,
            "source_reference": "sensor-packet-001",
        }])
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["created"], 1)
        self.assertEqual(Observation.objects.filter(station=self.station).count(), 1)
        self.station.refresh_from_db()
        self.assertIsNotNone(self.station.last_seen_at)

    def test_retried_timestamp_is_skipped_idempotently(self):
        row = {"observed_at": "2026-12-17T10:00:00+01:00", "air_temperature_c": 31.1}
        self.assertEqual(self.post_batch([row]).status_code, 201)
        response = self.post_batch([row])
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["duplicates_skipped"], 1)
        self.assertEqual(Observation.objects.filter(station=self.station).count(), 1)

    def test_invalid_batch_is_rejected_without_partial_data(self):
        rows = [
            {"observed_at": "2026-12-17T10:00:00+01:00", "air_temperature_c": 30},
            {"observed_at": "2026-12-17T10:01:00+01:00", "relative_humidity_pct": 150},
        ]
        response = self.post_batch(rows)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Observation.objects.filter(station=self.station).count(), 0)

    def test_inactive_station_cannot_send(self):
        self.station.status = Station.Status.INACTIVE
        self.station.save()
        response = self.post_batch([{"observed_at": "2026-12-17T10:00:00+01:00"}])
        self.assertEqual(response.status_code, 401)
