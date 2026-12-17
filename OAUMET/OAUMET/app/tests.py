from decimal import Decimal
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone
from .models import Observation, Station


class StationAndObservationTests(TestCase):
    def setUp(self):
        self.station = Station.objects.create(
            code="OAU-TEST-01", name="Test Station", location="Ile-Ife, Nigeria",
            latitude=Decimal("7.520000"), longitude=Decimal("4.520000"),
            status=Station.Status.ACTIVE,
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
        with self.assertRaises(Exception):
            Observation.objects.create(station=self.station, observed_at=stamp)

    def test_home_page_loads_project_overview(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Meteorological Data Depository")

    def test_station_list_page_loads(self):
        self.assertEqual(self.client.get("/stations/").status_code, 200)

    def test_station_detail_page_loads(self):
        response = self.client.get(f"/stations/{self.station.pk}/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "OAU-TEST-01")
