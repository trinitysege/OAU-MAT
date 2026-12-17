# OAU-MAT — Obafemi Awolowo University Meteorological Data Depository

OAU-MAT is a research-oriented platform being developed to collect, organise, preserve and provide access to atmospheric observations from automatic weather stations across Nigeria.

## Implemented prototype capabilities

- Station registry with unique station codes, coordinates, elevation and operational status.
- Timestamped observations for temperature, humidity, wind, pressure, rainfall and solar radiation.
- Measurement validation, explicit quality flags and duplicate station/timestamp protection.
- Django administration for managing station metadata and observations.
- Staff-only CSV observation import with row validation and all-or-nothing database writes.
- Staff-only CSV export for research data handling.
- Read-only public station catalogue and station observation pages.

This is a functional software MVP with an authenticated telemetry API and a station-side gateway program for sensor-adapter collection, durable local buffering and automatic retry. It is not yet a live meteorological network: physical sensor integration, calibration, field testing, production hosting and institutional approval are not claimed.

## Requirements

- Python 3.10+
- Django 5.2 LTS
- SQLite by default; PostgreSQL can be configured through environment variables.

## Local installation

From this directory:

    python -m venv .venv
    # Windows: .venv\Scripts\activate
    # macOS/Linux: source .venv/bin/activate
    python -m pip install -r requirements.txt
    python manage.py check
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver

Open http://127.0.0.1:8000/ for the public site and http://127.0.0.1:8000/admin/ for administration.

## Environment configuration

Set a unique DJANGO_SECRET_KEY before deployment. Configure DJANGO_DEBUG=false and DJANGO_ALLOWED_HOSTS as a comma-separated list of actual hostnames. For HTTPS deployments, set DJANGO_SECURE_COOKIES=true.

For PostgreSQL, set DB_ENGINE=django.db.backends.postgresql, DB_NAME, DB_USER, DB_PASSWORD, DB_HOST and DB_PORT. Install psycopg[binary] when using PostgreSQL; SQLite is the default.

## Observation CSV format

The import page is available to authenticated staff users at /observations/import/. Each row must reference an existing station code. observed_at must be ISO-8601 and include a timezone, for example 2026-12-17T09:00:00+01:00 or 2026-12-17T08:00:00Z. Leave unavailable measurements blank.

Required CSV header:

    station_code,observed_at,air_temperature_c,relative_humidity_pct,wind_speed_m_s,wind_direction_deg,atmospheric_pressure_hpa,rainfall_mm,solar_radiation_w_m2,quality_flag,source_reference

Uploads are limited to 5 MB and 10,000 rows. Validation errors reject the entire file; duplicate station/timestamp pairs are not silently overwritten. The staff-only export is /observations/export.csv.

## Fresh database setup

The migration history is intended for a fresh database. Initialise it with python manage.py migrate. Do not use --fake or delete migration records to work around migration errors.

## Testing

    python manage.py makemigrations --check --dry-run
    python manage.py migrate --plan
    python manage.py test --verbosity 2

GitHub Actions runs these checks on pushes and pull requests to master.


## Automated station-to-server telemetry (API v1)

Active stations can submit JSON observation batches over HTTPS to:

    POST /api/v1/observations/

Each station uses its own token. Provision a token from the project directory after registering and activating the station in Django admin:

    python manage.py create_station_token OAU-001

The command prints a high-entropy token once. Store it securely on the device or its secret store; the database stores only a SHA-256 token hash. Running the command again rotates/replaces that station's token. Never commit tokens or send them over plain HTTP.

Required request headers:

    Content-Type: application/json
    X-Station-Code: OAU-001
    X-Station-Token: <station-secret>

Example request body:

    {
      "observations": [
        {
          "observed_at": "2026-12-17T10:00:00+01:00",
          "air_temperature_c": 31.1,
          "relative_humidity_pct": 70,
          "wind_speed_m_s": 2.5,
          "wind_direction_deg": 180,
          "atmospheric_pressure_hpa": 1008,
          "rainfall_mm": 0,
          "solar_radiation_w_m2": 500,
          "source_reference": "packet-0001"
        }
      ]
    }

The timestamp must be ISO-8601 with an explicit timezone. Measurements are numeric or null. Accepted measurement keys are air_temperature_c, relative_humidity_pct, wind_speed_m_s, wind_direction_deg, atmospheric_pressure_hpa, rainfall_mm and solar_radiation_w_m2. Optional source_reference identifies the source packet. A batch may contain up to 500 observations and request bodies are capped at 1 MB.

Successful responses report received, created and duplicate-skipped counts. Retrying the same station/timestamp batch is safe: existing timestamp records are skipped rather than overwritten. The entire batch is validated before database writes; invalid input returns a 4xx response. Inactive stations and invalid credentials are rejected. Station last_seen_at is updated after an authenticated valid ingestion.

## Station-side sender helper

The project includes app/telemetry_client.py as a small Python HTTPS sender helper for a station gateway or logger. Example:

    set OAUMAT_SERVER_URL=https://your-host.example
    set OAUMAT_STATION_CODE=OAU-001
    set OAUMAT_STATION_TOKEN=your-device-token
    python app/telemetry_client.py --file sample_batch.json

For a complete station-side program with persistent SQLite buffering, scheduled collection and automatic retry, see [Station Gateway documentation](gateway/README.md) and run `python station_gateway.py`. The sender helper remains a minimal transport utility; the gateway deletes queued records only after the API confirms acceptance.

## Telemetry endpoint limits and operational prerequisites

- Use HTTPS in deployment; the client refuses non-HTTPS URLs.
- Provision one unique token per station and rotate by rerunning the token command.
- Keep Django and the database behind supported hosting, monitoring and backup operations.
- Consider reverse-proxy rate limiting, ingestion metrics, alerting, token revocation UI, and audit logging before public production use.
- This API receives software-generated readings; physical station sensors, calibration, gateway hardware and field connectivity still need to be built and validated.

## Next engineering milestones

1. Define sensor-specific ingestion adapters and authenticated device credentials.
2. Add automated telemetry transport, retry handling and ingestion monitoring.
3. Implement scientific quality-control procedures with documented thresholds and provenance.
4. Add controlled research exports, station uptime monitoring, backups and deployment operations.
5. Validate measurement traceability and calibration before research-grade use.
