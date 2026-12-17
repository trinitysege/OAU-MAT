"""Minimal station-side HTTPS sender helper.

A sensor program can call send_observations() after collecting a batch.
Keep station credentials in device secrets/environment variables, not source control.
"""
import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def send_observations(server_url, station_code, station_token, observations, timeout=20):
    if not server_url.lower().startswith("https://"):
        raise ValueError("Telemetry must use HTTPS outside local development.")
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
        body = exc.read().decode("utf-8", errors="replace")
        return exc.code, {"error": body}
    except URLError as exc:
        # Caller should retain the batch locally and retry with backoff.
        return 0, {"error": str(exc), "retryable": True}


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Send a sample JSON batch to OAU-MAT.")
    parser.add_argument("--server", default=os.environ.get("OAUMAT_SERVER_URL", ""))
    parser.add_argument("--station", default=os.environ.get("OAUMAT_STATION_CODE", ""))
    parser.add_argument("--token", default=os.environ.get("OAUMAT_STATION_TOKEN", ""))
    parser.add_argument("--file", required=True, help="JSON file containing an observations array.")
    args = parser.parse_args()
    with open(args.file, encoding="utf-8") as stream:
        batch = json.load(stream)
    status, result = send_observations(args.server, args.station, args.token, batch["observations"])
    print(status, result)
