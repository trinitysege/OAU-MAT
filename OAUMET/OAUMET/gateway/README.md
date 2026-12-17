# OAU-MAT Station Gateway — local buffer and automatic retry

The gateway is the station-side companion to OAU-MAT's authenticated
`POST /api/v1/observations/` endpoint. A sensor adapter emits JSON; the gateway
writes readings to a local SQLite outbox before attempting delivery.

## Capabilities

- Runs a configured sensor adapter on a repeat interval.
- Validates observation fields and timezone-aware timestamps.
- Persists readings in SQLite (WAL + FULL synchronous mode), including across restarts.
- Sends batches of up to 500 readings over HTTPS with the station token headers.
- Removes queued rows only after the server confirms an accepted response.
- Retains readings on network, server, and credential errors and retries with
  exponential backoff (starting at 5 seconds, capped at 15 minutes, with jitter).
- Still tries older queued readings if the latest sensor collection fails.

## Setup

Python 3.10+; standard library only. From the project folder:

    cd OAUMET/OAUMET

Provision a station token on the server (station must be registered and active):

    python manage.py create_station_token OAU-001

Configure environment variables; never commit the token to Git.

**Windows PowerShell**

    $env:OAUMAT_SERVER_URL = "https://your-oau-mat-host.example"
    $env:OAUMAT_STATION_CODE = "OAU-001"
    $env:OAUMAT_STATION_TOKEN = "paste-your-device-token"
    $env:OAUMAT_SENSOR_COMMAND = "python sample_sensor_adapter.py"
    python station_gateway.py

**Linux / Raspberry Pi**

    export OAUMAT_SERVER_URL="https://your-oau-mat-host.example"
    export OAUMAT_STATION_CODE="OAU-001"
    export OAUMAT_STATION_TOKEN="paste-your-device-token"
    export OAUMAT_SENSOR_COMMAND="python3 sample_sensor_adapter.py"
    python3 station_gateway.py

The base server URL must be HTTPS; the gateway appends `/api/v1/observations/`.
The local queue defaults to `oau_mat_outbox.sqlite3` (override with
`OAUMAT_QUEUE_DB` or `--db`). Collection interval defaults to 60 seconds
(override with `OAUMAT_INTERVAL_SECONDS` or `--interval 60`). `--once` runs
one collection/transmission cycle.

## Sensor adapter interface

The adapter command must exit successfully and print valid JSON to stdout. It may
return one observation:

    {"air_temperature_c": 30.2, "relative_humidity_pct": 70}

or a list / envelope:

    {"observations": [{"observed_at": "2026-12-17T10:00:00+01:00",
                       "air_temperature_c": 30.2, "relative_humidity_pct": 70}]}

If `observed_at` is missing, the gateway adds the current UTC time. For real
instrumentation, provide the instrument acquisition time and calibrated values.
Supported keys: `observed_at`, `air_temperature_c`, `relative_humidity_pct`,
`wind_speed_m_s`, `wind_direction_deg`, `atmospheric_pressure_hpa`,
`rainfall_mm`, `solar_radiation_w_m2`, and optional `source_reference`.
Unavailable measurements may be omitted or set to null.

`sample_sensor_adapter.py` emits illustrative demo data only. Replace it with
the driver for the deployed sensor/logger; it does not read physical instruments.

## Operation and tests

    python station_gateway.py --interval 60
    python station_gateway.py --once --db test_outbox.sqlite3
    python -m unittest discover -s gateway/tests -v

The gateway logs collection, send status, and queue depth. Use a supervised service
(e.g. systemd or Windows Task Scheduler/service wrapper) to restart it after reboot.
Protect the gateway host, SQLite file, and station token; monitor disk space and
outbox growth. API station/timestamp duplicate handling makes resend safe if the
server accepted a batch but the response was lost.

Gateway software is added, but sensor hardware drivers, calibration, installation,
field connectivity testing, and production operation remain station-specific work.
