"""Small HTTPS sender helper for an OAU-MAT station-side data logger.

The device program should persist unsent batches locally and retry transient
network errors with exponential backoff. Keep its token out of source control.
"""
import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def send_observations(server_url, station_code, station_token, observations, timeout=20):
    if not server_url.lower().startswith("https://"):
        raise ValueError("Telemetry must use HTTPS outside local development.")
    if not isinstance(observations, list) or not 1 <= len(observations) <= 500:
        raise ValueError("Send a list containing 1 to 500 observations per batch.")
    payload = json.dumps({"observations": observations}).encode("utf-8")
    request = Request(
        server_url.rstrip("/") + "/api/v1/observations/",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "X-Station-Code": station_code,
            "X-Station-Token": station_token,
            "User-Agent": "OAU-MAT-Station-Client/1.0",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        return exc.code, {"error": exc.read().decode("utf-8", errors="replace")}
    except URLError as exc:
        return 0, {"error": str(exc), "retryable": True}
