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

This is a functional software MVP, not yet a live meteorological network. No station hardware, telemetry transport, automatic sensor ingestion, production hosting, institutional approval or operational service is claimed.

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

## Next engineering milestones

1. Define sensor-specific ingestion adapters and authenticated device credentials.
2. Add automated telemetry transport, retry handling and ingestion monitoring.
3. Implement scientific quality-control procedures with documented thresholds and provenance.
4. Add controlled research exports, station uptime monitoring, backups and deployment operations.
5. Validate measurement traceability and calibration before research-grade use.
