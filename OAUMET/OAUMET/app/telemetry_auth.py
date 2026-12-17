import hashlib
import hmac

from django.conf import settings
from django.http import JsonResponse
from django.utils.crypto import constant_time_compare
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .models import Station


def _token_digest(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def station_token_required(view_func):
    def wrapped(request, *args, **kwargs):
        code = request.headers.get("X-Station-Code", "").strip()
        token = request.headers.get("X-Station-Token", "").strip()
        if not code or not token:
            return JsonResponse({"error": "Station credentials are required."}, status=401)
        try:
            station = Station.objects.get(code=code, status=Station.Status.ACTIVE)
        except Station.DoesNotExist:
            return JsonResponse({"error": "Station not found or inactive."}, status=401)

        stored_digest = station.api_token_hash
        supplied_digest = _token_digest(token)
        if not stored_digest or not constant_time_compare(stored_digest, supplied_digest):
            return JsonResponse({"error": "Invalid station credentials."}, status=401)
        request.station = station
        return view_func(request, *args, **kwargs)
    wrapped.__name__ = view_func.__name__
    return wrapped


def issue_station_token():
    import secrets
    return secrets.token_urlsafe(32)
