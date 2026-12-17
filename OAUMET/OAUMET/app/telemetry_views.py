import json
from datetime import datetime, timedelta

from django.db import IntegrityError, transaction
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .models import Observation
from .telemetry_auth import station_token_required


FIELDS = {
    "observed_at", "air_temperature_c", "relative_humidity_pct", "wind_speed_m_s",
    "wind_direction_deg", "atmospheric_pressure_hpa", "rainfall_mm", "solar_radiation_w_m2",
    "source_reference",
}
MEASUREMENTS = FIELDS - {"observed_at", "source_reference"}
MAX_BATCH = 500


@csrf_exempt
@require_POST
@station_token_required
def receive_observations(request):
    if len(request.body) > 1024 * 1024:
        return JsonResponse({"error": "Request body exceeds 1 MB."}, status=413)
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return JsonResponse({"error": "Request body must be valid UTF-8 JSON."}, status=400)

    if not isinstance(payload, dict) or not isinstance(payload.get("observations"), list):
        return JsonResponse({"error": "JSON body must contain an observations array."}, status=400)
    rows = payload["observations"]
    if not rows:
        return JsonResponse({"error": "No observations provided."}, status=400)
    if len(rows) > MAX_BATCH:
        return JsonResponse({"error": f"Batch limit is {MAX_BATCH} observations."}, status=413)

    prepared = []
    seen = set()
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            return JsonResponse({"error": f"Observation {index} must be a JSON object."}, status=400)
        unknown = set(row) - FIELDS
        if unknown:
            return JsonResponse({"error": f"Observation {index} contains unsupported fields: {sorted(unknown)}"}, status=400)
        stamp = row.get("observed_at")
        if not isinstance(stamp, str):
            return JsonResponse({"error": f"Observation {index}: observed_at is required as ISO-8601 with timezone."}, status=400)
        try:
            observed_at = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        except ValueError:
            return JsonResponse({"error": f"Observation {index}: invalid observed_at timestamp."}, status=400)
        if timezone.is_naive(observed_at):
            return JsonResponse({"error": f"Observation {index}: timestamp must include timezone."}, status=400)
        if observed_at > timezone.now() + timedelta(minutes=10):
            return JsonResponse({"error": f"Observation {index}: timestamp is too far in the future."}, status=400)

        values = {}
        for field in MEASUREMENTS:
            value = row.get(field)
            if value is None:
                values[field] = None
                continue
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                return JsonResponse({"error": f"Observation {index}: {field} must be numeric or null."}, status=400)
            values[field] = float(value)
        item = Observation(
            station=request.station,
            observed_at=observed_at,
            source_reference=str(row.get("source_reference", ""))[:120],
            **values,
        )
        try:
            item.full_clean(validate_unique=False, validate_constraints=False)
        except Exception as exc:
            return JsonResponse({"error": f"Observation {index} failed validation: {exc}"}, status=400)
        key = observed_at.isoformat()
        if key in seen:
            return JsonResponse({"error": f"Batch contains duplicate timestamp at observation {index}."}, status=400)
        seen.add(key)
        prepared.append(item)

    created = 0
    duplicates = 0
    try:
        with transaction.atomic():
            existing = set(
                Observation.objects.filter(station=request.station, observed_at__in=[x.observed_at for x in prepared])
                .values_list("observed_at", flat=True)
            )
            new_items = [x for x in prepared if x.observed_at not in existing]
            duplicates = len(prepared) - len(new_items)
            Observation.objects.bulk_create(new_items)
            created = len(new_items)
            request.station.last_seen_at = timezone.now()
            request.station.save(update_fields=["last_seen_at"])
    except IntegrityError:
        return JsonResponse({"error": "Database rejected batch; no observations were committed."}, status=409)

    return JsonResponse({
        "status": "accepted",
        "station_code": request.station.code,
        "received": len(prepared),
        "created": created,
        "duplicates_skipped": duplicates,
        "last_seen_at": request.station.last_seen_at.isoformat(),
    }, status=201 if created else 200)
