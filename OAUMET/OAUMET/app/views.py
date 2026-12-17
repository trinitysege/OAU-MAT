import csv
import io
from datetime import datetime

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.db import IntegrityError, transaction
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import ObservationCSVUploadForm
from .models import Observation, Station


CSV_FIELDS = [
    "station_code", "observed_at", "air_temperature_c", "relative_humidity_pct",
    "wind_speed_m_s", "wind_direction_deg", "atmospheric_pressure_hpa",
    "rainfall_mm", "solar_radiation_w_m2", "quality_flag", "source_reference",
]
MEASUREMENT_FIELDS = CSV_FIELDS[2:9]


def home(request):
    return render(request, "app/index.html", {
        "title": "OAU-MAT",
        "station_count": Station.objects.count(),
        "active_station_count": Station.objects.filter(status=Station.Status.ACTIVE).count(),
        "observation_count": Observation.objects.count(),
        "latest_observations": Observation.objects.select_related("station")[:10],
        "year": timezone.now().year,
    })


def station_list(request):
    return render(request, "app/station_list.html", {
        "title": "Weather stations", "stations": Station.objects.all(), "year": timezone.now().year,
    })


def station_detail(request, pk):
    station = get_object_or_404(Station, pk=pk)
    return render(request, "app/station_detail.html", {
        "title": station.name, "station": station,
        "observations": station.observations.all()[:100], "year": timezone.now().year,
    })


def about(request):
    return render(request, "app/about.html", {"title": "About OAU-MAT", "year": timezone.now().year})


def contact(request):
    return render(request, "app/contact.html", {"title": "Contact", "year": timezone.now().year})


@staff_member_required
def observation_upload(request):
    if request.method == "POST":
        form = ObservationCSVUploadForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                raw = form.cleaned_data["file"].read().decode("utf-8-sig")
                reader = csv.DictReader(io.StringIO(raw))
                if not reader.fieldnames or not set(CSV_FIELDS).issubset(set(reader.fieldnames)):
                    raise ValueError("CSV header is missing one or more required columns.")
                rows = list(reader)
                if not rows:
                    raise ValueError("The CSV file contains no observation rows.")
                if len(rows) > 10000:
                    raise ValueError("A single upload cannot contain more than 10,000 rows.")

                prepared = []
                for line_number, row in enumerate(rows, start=2):
                    try:
                        station = Station.objects.get(code=(row.get("station_code") or "").strip())
                        stamp_text = (row.get("observed_at") or "").strip()
                        observed_at = datetime.fromisoformat(stamp_text.replace("Z", "+00:00"))
                        if timezone.is_naive(observed_at):
                            raise ValueError("observed_at must include a timezone.")
                        values = {}
                        for field in MEASUREMENT_FIELDS:
                            value = (row.get(field) or "").strip()
                            values[field] = float(value) if value else None
                        quality = (row.get("quality_flag") or "unchecked").strip() or "unchecked"
                        observation = Observation(
                            station=station, observed_at=observed_at, quality_flag=quality,
                            source_reference=(row.get("source_reference") or "").strip()[:120],
                            **values,
                        )
                        observation.full_clean()
                        prepared.append(observation)
                    except Station.DoesNotExist as exc:
                        raise ValueError(f"Row {line_number}: unknown station code.") from exc
                    except Exception as exc:
                        raise ValueError(f"Row {line_number}: {exc}") from exc

                with transaction.atomic():
                    Observation.objects.bulk_create(prepared)
                messages.success(request, f"Imported {len(prepared)} observations successfully.")
                return redirect("observation-upload")
            except (UnicodeDecodeError, csv.Error, ValueError, IntegrityError) as exc:
                form.add_error("file", str(exc))
    else:
        form = ObservationCSVUploadForm()
    return render(request, "app/observation_upload.html", {
        "title": "Import observations", "form": form, "year": timezone.now().year,
        "csv_fields": CSV_FIELDS,
    })


@staff_member_required
def observation_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="oau-mat-observations.csv"'
    response.write("\ufeff")
    writer = csv.writer(response)
    writer.writerow(CSV_FIELDS)
    observations = Observation.objects.select_related("station").order_by("observed_at")
    for item in observations.iterator():
        writer.writerow([
            item.station.code, item.observed_at.isoformat(), item.air_temperature_c,
            item.relative_humidity_pct, item.wind_speed_m_s, item.wind_direction_deg,
            item.atmospheric_pressure_hpa, item.rainfall_mm, item.solar_radiation_w_m2,
            item.quality_flag, item.source_reference,
        ])
    return response
