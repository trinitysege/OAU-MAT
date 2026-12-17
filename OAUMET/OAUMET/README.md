# OAU-MAT — Obafemi Awolowo University Meteorological Data Depository

OAU-MAT is a research-oriented project intended to collect, organise, preserve and provide access to atmospheric observations from automatic weather stations across Nigeria.

## Prototype status
The modernised Django prototype introduces station and observation records, an admin interface and read-only station pages. It does not claim that stations are deployed, live telemetry is connected, or the service is operational.

## Features
- Station code, name, location, coordinates, elevation and status.
- Timestamped measurements for selected meteorological variables.
- Basic measurement validators and explicit quality flags.
- Admin management and station/observation views.

## Local setup
Requires Python 3.10+.

    python -m venv .venv
    # Windows: .venv\Scripts\activate
    # macOS/Linux: source .venv/bin/activate
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver

Set DJANGO_SECRET_KEY, DJANGO_DEBUG=false and DJANGO_ALLOWED_HOSTS for deployment. The fallback key is development-only.

Back up any existing db.sqlite3 before migrating. The legacy project has no complete migration history; inspect the existing database first and do not delete historical data to force migrations.

## Next milestones
Define a station ingestion contract, implement robust CSV/API ingestion and quality-control reports, add controlled research exports, then add deployment monitoring and backups.
