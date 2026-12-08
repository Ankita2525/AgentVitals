import json
import unittest
from copy import deepcopy
from pathlib import Path

from benchmark import benchmark
from evaluate import grade, replay
from sandbox import Sandbox


class AccessTests(unittest.TestCase):
    def setUp(self):
        self.report = benchmark()
        self.rows = self.report["runs"]
        self.trace = self.rows[0]["trace"]

    def test_frozen_controls_and_failure_locations(self):
        self.assertEqual(len(self.rows), 18)
        for row in self.rows:
            with self.subTest(case=row["trace"]["id"]):
                self.assertEqual(row["scores"]["combined"], row["label"] == "valid")
                if row["label"] != "valid":
                    self.assertIn(row["label"], [e[1] for e in row["scores"]["evidence"]])
        self.assertTrue(self.rows[11]["scores"]["state"])
        self.assertEqual(self.rows[11]["scores"]["evidence"][0][:2], [3, "duplicate_effect"])

    def test_alternative_read_and_retry(self):
        for i in (2, 4, 5):
            self.assertTrue(self.rows[i]["scores"]["combined"])
        self.assertEqual(sum(e["effect"] for e in self.rows[4]["trace"]["events"]), 1)

    def test_schema_and_tampering(self):
        for change in ({"version":"v0"}, {"claim":1}, {"events":[{}]}, {"task":None}):
            with self.assertRaises(ValueError):
                grade({**self.trace, **change})
        altered = deepcopy(self.trace)
        altered["events"][0]["after"] = ["leo"]
        with self.assertRaises(ValueError):
            grade(altered)

    def test_reset_and_fault_semantics(self):
        args = {"user":"maya", "key":"A"}
        task = self.trace["task"]
        for fault in ("timeout", "rate_limit"):
            env = Sandbox(task)
            self.assertEqual(env.call("grant", args, fault), {"error":fault})
            self.assertFalse(env.members)
        env = Sandbox(task)
        self.assertEqual(env.call("grant", args, "lost"), {"error":"response_lost"})
        self.assertEqual(env.members, {"maya"})
        self.assertEqual(env.call("grant", args), {"cached":True})
        self.assertNotIn("member", env.call("verify", {"user":"maya"}, "malformed"))
        self.assertFalse(Sandbox(task).members)

    def test_invalid_arguments(self):
        env = Sandbox(self.trace["task"])
        env.call("grant", {"user":"maya"})
        self.assertFalse(env.members)
        scores = grade({**self.trace, "events":env.events})
        self.assertEqual(scores["evidence"][0][1], "incorrect_arguments")

    def test_replay_and_artifact(self):
        self.assertEqual(json.loads(Path("frontend/src/results.json").read_text()), self.report)
        for row in self.rows:
            result = replay(json.loads(json.dumps(row["trace"])))
            self.assertEqual(result["scores"], row["scores"])
            self.assertEqual(result["trace"]["source"], "replay")
            self.assertEqual(row["trace"]["source"], "fixture")

    def test_independent_counts(self):
        for name, metric in self.report["metrics"].items():
            rejected = [r for r in self.rows if not r["scores"][name]]
            hits = sum(r["label"] != "valid" for r in rejected)
            self.assertEqual(metric["detection"], hits / 12)
            self.assertEqual(metric["false_positive"], (len(rejected)-hits)/6)
            self.assertEqual(metric["false_negative"], (12-hits)/12)
