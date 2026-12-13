from graphlib import CycleError
import unittest

from accounting import MIB, coverage, first_saving, kv_bytes, latency_ms, peak_bytes, totals
from reproduce import audit, scenarios


class Examples(unittest.TestCase):
    def test_tensor(self):
        self.assertEqual(kv_bytes(4096), 512*MIB)
        self.assertEqual(kv_bytes(5120) - kv_bytes(4096), 128*MIB)
        self.assertEqual(kv_bytes(0, metadata=23), 23)
        self.assertEqual(kv_bytes(1, batch=2, scalar=1), kv_bytes(1))

    def test_peak_is_simultaneous(self):
        base = dict(weights=200, retrieval=0, tools=0, records=1, other=0)
        self.assertEqual(peak_bytes([dict(base, kv=10, activations=50),
                                     dict(base, kv=55, activations=0)]), 261)

    def test_overlap(self):
        self.assertEqual(latency_ms({"a": ([], 3, 2, 1), "b": ([], 4, 1, 4),
                                     "c": (["a", "b"], 1, 2, 0)}), 12)

    def test_bad_inputs(self):
        with self.assertRaises(CycleError):
            latency_ms({"a": (["a"], 1, 1, 1)})
        with self.assertRaises(ValueError):
            latency_ms({"a": (["x"], 1, 1, 1)})
        with self.assertRaises(ValueError):
            kv_bytes(-1)
        with self.assertRaises(ValueError):
            peak_bytes([{"kv": 1}])

    def test_boundaries(self):
        self.assertEqual(totals(foreground_mj=1, maintenance_mj=2, idle_mj=3,
                                retrieval_b=5, inference_b=4, sync_b=3, retry_b=2), (6, 14))
        self.assertEqual(first_saving(80, 20, 10, quality_ok=True), 11)
        self.assertIsNone(first_saving(0, 0, 10, quality_ok=False))
        self.assertIsNone(first_saving(1, 1, 0, quality_ok=True))

    def test_acknowledgements(self):
        self.assertEqual(coverage("abc", "abaX"), (2, 3))
        self.assertEqual(coverage("abc", "cab"), (3, 3))
        with self.assertRaises(ValueError):
            coverage("", "")

    def test_corpus(self):
        data = audit()
        self.assertEqual(data["screening"], {"retained": 46, "excluded": 7})
        self.assertEqual(data["depth"], {"Deep extraction": 13,
                                        "Focused full-text inspection": 32, "Abstract-only": 1})
        self.assertEqual(data["versions"], {"Peer reviewed": 28, "Preprint": 17,
                                           "Published invited contribution": 1})

    def test_grid(self):
        rows = list(scenarios())
        self.assertEqual(len(set(row[:5] for row in rows)), 216)
        self.assertEqual({r[-1] for r in rows}, {0, 1})
        for r in rows:
            self.assertEqual(r[-1], int(r[6] <= r[4]))
