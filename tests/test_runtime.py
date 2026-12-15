import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pipelines.runtime import Bookmark, integrity_check, run_batch, stable_hash  # noqa: E402


class TestRuntime(unittest.TestCase):
    def test_stable_hash_deterministic(self):
        self.assertEqual(stable_hash({"a": 1, "b": 2}), stable_hash({"b": 2, "a": 1}))

    def test_integrity_duplicates(self):
        recs = [{"id": "a"}, {"id": "a"}, {"x": 1}]
        check = integrity_check(recs, "id")
        self.assertFalse(check["ok"])
        self.assertEqual(check["duplicates"], ["a"])

    def test_failure_does_not_advance_bookmark(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "bookmark.json"
            bm = Bookmark()
            bm.cursor = 0

            def boom(_batch):
                raise RuntimeError("collector down")

            with self.assertRaises(RuntimeError):
                run_batch([{"id": "r1"}], bookmark=bm, bookmark_path=path, id_field="id", processor=boom, commit=True)
            self.assertEqual(bm.cursor, 0)
            self.assertFalse(path.exists())  # bookmark file untouched on failure

    def test_success_advances_and_is_idempotent_at_cursor(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "bookmark.json"
            bm = Bookmark()
            records = [{"id": "r1"}, {"id": "r2"}]

            def proc(batch):
                return [{"signal_id": f"sig-{r['id']}"} for r in batch]

            summary = run_batch(records, bookmark=bm, bookmark_path=path, id_field="signal_id", processor=proc, commit=True)
            self.assertTrue(summary["committed"])
            self.assertEqual(bm.cursor, 2)
            self.assertTrue(path.with_suffix(".receipt.json").exists())
            again = run_batch(records, bookmark=bm, bookmark_path=path, id_field="signal_id", processor=proc, commit=True)
            self.assertEqual(again["reason"], "nothing_new")


if __name__ == "__main__":
    unittest.main()
