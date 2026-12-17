import os
import tempfile
import unittest
from station_gateway import DurableQueue, normalize_observation, collect_from_command

class GatewayQueueTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tempdir.name, "outbox.sqlite3")
        self.queue = DurableQueue(self.db_path)
    def tearDown(self):
        self.tempdir.cleanup()
    def test_queue_persists_after_reopening_and_orders_records(self):
        self.queue.enqueue([{"observed_at":"2026-12-17T10:00:00+01:00","air_temperature_c":30},
                            {"observed_at":"2026-12-17T10:01:00+01:00","relative_humidity_pct":75}])
        reopened = DurableQueue(self.db_path)
        batch = reopened.due_batch()
        self.assertEqual(len(batch), 2)
        self.assertEqual(batch[0][1]["air_temperature_c"], 30)
    def test_acknowledge_deletes_only_confirmed_rows(self):
        self.queue.enqueue([{"air_temperature_c":30}, {"air_temperature_c":31}])
        first_id, _ = self.queue.due_batch()[0]
        self.queue.acknowledge([first_id])
        self.assertEqual(self.queue.count(), 1)
        self.assertEqual(self.queue.due_batch()[0][1]["air_temperature_c"], 31)
    def test_failed_send_is_deferred_until_backoff_expires(self):
        self.queue.enqueue([{"air_temperature_c":30}])
        row_id, _ = self.queue.due_batch()[0]
        self.queue.defer([row_id], "offline", base_seconds=10, max_seconds=60, now=100)
        self.assertEqual(self.queue.due_batch(now=100), [])
        self.assertEqual(len(self.queue.due_batch(now=120)), 1)
    def test_timezone_and_fields_are_validated(self):
        with self.assertRaises(ValueError): normalize_observation({"observed_at":"2026-12-17T10:00:00"})
        with self.assertRaises(ValueError): normalize_observation({"unknown_field":1})
    def test_adapter_json_is_collected(self):
        rows = collect_from_command("python -c 'import json; print(json.dumps({\"air_temperature_c\":25}))'")
        self.assertEqual(len(rows), 1)
        self.assertIn("observed_at", rows[0])

if __name__ == "__main__": unittest.main()
