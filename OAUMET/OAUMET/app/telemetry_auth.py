import hashlib
from functools import wraps

from django.http import JsonResponse
from django.utils.crypto import constant_time_compare

from .models import Station


def token_digest(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def station_token_required(view_func):
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        code = request.headers.get("X-Station-Code", "").strip()
        token = request.headers.get("X-Station-Token", "").strip()
        if not code or not token:
            return JsonResponse({"error": "Station credentials are required."}, status=401)
        try:
            station = Station.objects.get(code=code, status=Station.Status.ACTIVE)
        except Station.DoesNotExist:
            return JsonResponse({"error": "Station not found or inactive."}, status=401)
        digest = token_digest(token)
        if not station.api_token_hash or not constant_time_compare(station.api_token_hash, digest):
            return JsonResponse({"error": "Invalid station credentials."}, status=401)
        request.station = station
        return view_func(request, *args, **kwargs)
    return wrapped
