"""Durable OAU-MAT station gateway: collect readings, queue in SQLite, and retry HTTPS uploads."""
from __future__ import annotations
import argparse, json, logging, os, random, sqlite3, subprocess, sys, time, uuid
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

LOG = logging.getLogger("oau_mat_gateway")
ALLOWED_FIELDS = {"observed_at", "air_temperature_c", "relative_humidity_pct", "wind_speed_m_s", "wind_direction_deg", "atmospheric_pressure_hpa", "rainfall_mm", "solar_radiation_w_m2", "source_reference"}
MEASUREMENT_FIELDS = ALLOWED_FIELDS - {"observed_at", "source_reference"}
MAX_BATCH = 500

def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def normalize_observation(row):
    if not isinstance(row, dict):
        raise ValueError("Each sensor reading must be a JSON object.")
    unknown = set(row) - ALLOWED_FIELDS
    if unknown:
        raise ValueError(f"Unsupported sensor fields: {sorted(unknown)}")
    clean = dict(row)
    clean.setdefault("observed_at", utc_now())
    stamp = clean["observed_at"]
    if not isinstance(stamp, str):
        raise ValueError("observed_at must be an ISO-8601 string.")
    try:
        parsed = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("observed_at is not valid ISO-8601.") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("observed_at must include a timezone.")
    for field in MEASUREMENT_FIELDS:
        value = clean.get(field)
        if value is not None and (isinstance(value, bool) or not isinstance(value, (int, float))):
            raise ValueError(f"{field} must be numeric or null.")
    clean.setdefault("source_reference", f"gateway-{uuid.uuid4().hex}")
    clean["source_reference"] = str(clean["source_reference"])[:120]
    return clean

class DurableQueue:
    """SQLite-backed outbox; queued observations survive gateway restarts."""
    def __init__(self, path):
        self.path = path
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with self._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS outbox (
                id INTEGER PRIMARY KEY AUTOINCREMENT, payload TEXT NOT NULL,
                created_at TEXT NOT NULL, attempts INTEGER NOT NULL DEFAULT 0,
                next_attempt_at REAL NOT NULL DEFAULT 0, last_error TEXT NOT NULL DEFAULT '')""")
            db.execute("CREATE INDEX IF NOT EXISTS outbox_due_idx ON outbox(next_attempt_at, id)")
    def _connect(self):
        db = sqlite3.connect(self.path, timeout=30)
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA synchronous=FULL")
        return db
    def enqueue(self, observations):
        rows = [normalize_observation(item) for item in observations]
        with self._connect() as db:
            db.executemany("INSERT INTO outbox(payload, created_at) VALUES (?, ?)",
                [(json.dumps(item, separators=(",", ":")), utc_now()) for item in rows])
        return len(rows)
    def due_batch(self, limit=MAX_BATCH, now=None):
        now = time.time() if now is None else now
        with self._connect() as db:
            rows = db.execute("SELECT id, payload FROM outbox WHERE next_attempt_at <= ? ORDER BY id LIMIT ?",
                (now, min(limit, MAX_BATCH))).fetchall()
        return [(row_id, json.loads(payload)) for row_id, payload in rows]
    def acknowledge(self, row_ids):
        if row_ids:
            with self._connect() as db:
                db.executemany("DELETE FROM outbox WHERE id = ?", [(row_id,) for row_id in row_ids])
    def defer(self, row_ids, error, base_seconds=5, max_seconds=900, now=None):
        if not row_ids:
            return
        now = time.time() if now is None else now
        with self._connect() as db:
            for row_id in row_ids:
                found = db.execute("SELECT attempts FROM outbox WHERE id=?", (row_id,)).fetchone()
                if not found: continue
                attempts = found[0] + 1
                delay = min(max_seconds, base_seconds * (2 ** min(attempts - 1, 10))) * random.uniform(.85, 1.15)
                db.execute("UPDATE outbox SET attempts=?, next_attempt_at=?, last_error=? WHERE id=?",
                    (attempts, now + delay, str(error)[:1000], row_id))
    def count(self):
        with self._connect() as db:
            return db.execute("SELECT COUNT(*) FROM outbox").fetchone()[0]

def collect_from_command(command, timeout=30):
    """Run a sensor adapter command that prints JSON to stdout."""
    result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True, timeout=timeout)
    try: payload = json.loads(result.stdout)
    except json.JSONDecodeError as exc: raise ValueError("Sensor adapter stdout must be valid JSON.") from exc
    if isinstance(payload, dict) and "observations" in payload: payload = payload["observations"]
    if isinstance(payload, dict): payload = [payload]
    if not isinstance(payload, list) or not payload: raise ValueError("Adapter must return one reading or a non-empty list.")
    return [normalize_observation(item) for item in payload]

def transmit_batch(server_url, station_code, station_token, observations, timeout=25):
    if not server_url.lower().startswith("https://"): raise ValueError("OAU-MAT telemetry requires HTTPS.")
    if not 1 <= len(observations) <= MAX_BATCH: raise ValueError(f"Batch must contain 1 to {MAX_BATCH} observations.")
    request = Request(server_url.rstrip("/") + "/api/v1/observations/",
        data=json.dumps({"observations": observations}).encode("utf-8"),
        headers={"Content-Type":"application/json", "X-Station-Code":station_code,
                 "X-Station-Token":station_token, "User-Agent":"OAU-MAT-Station-Gateway/1.0"}, method="POST")
    try:
        with urlopen(request, timeout=timeout) as response: status, body = response.status, response.read().decode("utf-8")
    except HTTPError as exc: status, body = exc.code, exc.read().decode("utf-8", errors="replace")
    except (URLError, TimeoutError, OSError) as exc: raise RuntimeError(f"Network/send error: {exc}") from exc
    if status not in (200, 201): raise RuntimeError(f"Server returned HTTP {status}: {body[:500]}")
    try: result = json.loads(body)
    except json.JSONDecodeError as exc: raise RuntimeError("Success response was not valid JSON.") from exc
    if result.get("status") != "accepted": raise RuntimeError(f"Server did not confirm acceptance: {result}")
    return result

def run_cycle(queue, server_url, station_code, station_token, sensor_command=None):
    if sensor_command:
        try:
            queue.enqueue(collect_from_command(sensor_command))
            LOG.info("Collected and locally queued sensor readings.")
        except Exception: LOG.exception("Sensor collection failed; will still transmit older queued readings.")
    batch = queue.due_batch()
    if not batch:
        LOG.info("No queued readings are due for transmission."); return
    ids, observations = zip(*batch)
    try:
        result = transmit_batch(server_url, station_code, station_token, list(observations))
        queue.acknowledge(ids)
        LOG.info("Accepted=%s created=%s duplicates=%s; queue=%d", result.get("received"), result.get("created"), result.get("duplicates_skipped"), queue.count())
    except Exception as exc:
        queue.defer(ids, exc)
        LOG.warning("Transmission failed; %d reading(s) retained for retry: %s", len(ids), exc)

def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="OAU-MAT durable station gateway")
    parser.add_argument("--server-url", default=os.getenv("OAUMAT_SERVER_URL"))
    parser.add_argument("--station-code", default=os.getenv("OAUMAT_STATION_CODE"))
    parser.add_argument("--station-token", default=os.getenv("OAUMAT_STATION_TOKEN"))
    parser.add_argument("--db", default=os.getenv("OAUMAT_QUEUE_DB", "oau_mat_outbox.sqlite3"))
    parser.add_argument("--sensor-command", default=os.getenv("OAUMAT_SENSOR_COMMAND"))
    parser.add_argument("--interval", type=float, default=float(os.getenv("OAUMAT_INTERVAL_SECONDS", "60")))
    parser.add_argument("--once", action="store_true", help="Run one collection/send cycle")
    parser.add_argument("--log-level", default=os.getenv("OAUMAT_LOG_LEVEL", "INFO"))
    args = parser.parse_args(argv)
    if not args.server_url or not args.station_code or not args.station_token:
        parser.error("Set server URL, station code and token via flags or OAUMAT_* environment variables.")
    if args.interval <= 0: parser.error("--interval must be greater than zero.")
    return args

def main(argv=None):
    args = parse_args(argv)
    logging.basicConfig(level=getattr(logging, args.log_level.upper(), logging.INFO), format="%(asctime)s %(levelname)s %(message)s")
    queue = DurableQueue(args.db)
    LOG.info("Gateway started for %s; local queue=%d", args.station_code, queue.count())
    while True:
        run_cycle(queue, args.server_url, args.station_code, args.station_token, args.sensor_command)
        if args.once: return 0
        time.sleep(args.interval)

if __name__ == "__main__": sys.exit(main())
