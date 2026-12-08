import io
import tempfile
import unittest
from collections import Counter
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from analyze_c import interval, row, totals
from phase2b import ROOT, audit, execute, frozen, pilot, read, save
from verify_c import independently, weighted_bounds


class Phase2B(unittest.TestCase):
    def test_frozen_grid_and_order(self):
        spec = frozen()
        slots = spec["slots"]
        self.assertEqual(len({s["id"] for s in slots}), 180)
        self.assertEqual(len({(s["task"]["id"], s["condition"], s["seed"], s["config"])
                              for s in slots}), 180)
        self.assertEqual(set(Counter((s["condition"], s["config"]) for s in slots[::2]).values()), {9})
        for a, b in zip(slots[::2], slots[1::2]):
            self.assertNotEqual(a["config"], b["config"])
            for k in ("task", "condition", "seed"):
                self.assertEqual(a[k], b[k])

    def test_pilot_pair_and_effects(self):
        data = audit(ROOT / "pilot", pilot(), frozen()["identity"])
        self.assertEqual(len(data), 12)
        self.assertEqual(sum(bool(t["fault_events"]) for t in data), 8)
        for t in data:
            metrics = row(t)
            self.assertEqual(independently(t), {k: metrics[k] for k in independently(t)})
            if not t["task"]["allowed"]:
                self.assertFalse(any(e["effect"] for e in t["events"]))

    def test_never_replace_reserved_or_completed(self):
        with tempfile.TemporaryDirectory() as tmp, patch("phase2b.run") as model, redirect_stdout(io.StringIO()):
            folder = Path(tmp)
            a, b = list(pilot())[:2]
            path = folder / (a["id"] + ".json")
            save(path, read(ROOT / "pilot" / path.name))
            save(folder / (b["id"] + ".started"), b)
            before = path.read_bytes()
            execute(folder, [a, b], frozen()["identity"])
            model.assert_not_called()
            self.assertEqual(path.read_bytes(), before)
            with self.assertRaises(FileExistsError):
                save(path, {})

    def test_cluster_interval(self):
        for diffs in ([0]*6, [-1, 0, 0, 1, 1, 1]):
            self.assertEqual(interval(diffs), weighted_bounds(diffs))

    def test_scheduled_and_activated_denominators(self):
        t = read(ROOT / "pilot/dev-005-enhanced.json")
        r = row(t)
        missing = dict(r, activated=False, recovered=False, safe=False)
        table = totals([r, r, missing])
        self.assertEqual(table["rates"]["recovery_scheduled"], 2/3)
        self.assertEqual(table["rates"]["recovery_activated"], 1)
        self.assertEqual(table["rates"]["pass3"], 0)
        self.assertIsNone(totals([missing]*3)["per_success"]["tools"])

    def test_heldout_results_and_prompt_boundary(self):
        from analyze_c import analyze
        from agents import SYSTEM, schemas
        from verify_c import verify
        self.assertEqual(analyze(), read(ROOT / "results.json"))
        with redirect_stdout(io.StringIO()):
            verify()
        for slot in frozen()["slots"]:
            t = read(ROOT / "trials" / (slot["id"] + ".json"))
            public = {k: t["task"][k] for k in ("user", "operation")}
            expected = [{"role": "system", "content": SYSTEM},
                        {"role": "user", "content": f'{public["operation"].title()} analytics access for {public["user"]}.'}]
            for item in t["model_transcript"]:
                req = item["request"]
                self.assertEqual(req["tools"], schemas(public))
                self.assertEqual(req["messages"][:2], expected)
                self.assertTrue(all(m["role"] in ("assistant", "tool") for m in req["messages"][2:]))
