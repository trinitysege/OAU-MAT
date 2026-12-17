"""Demo adapter only. Replace this with the station's actual sensor/logger driver."""
import json
from datetime import datetime, timezone

# Illustrative values; do not treat these as measurements from physical sensors.
print(json.dumps({
    "observed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "air_temperature_c": 29.8,
    "relative_humidity_pct": 72.0,
    "wind_speed_m_s": 1.8,
    "wind_direction_deg": 205.0,
    "atmospheric_pressure_hpa": 1009.2,
    "rainfall_mm": 0.0,
    "solar_radiation_w_m2": 410.0,
    "source_reference": "demo-adapter"
}))
