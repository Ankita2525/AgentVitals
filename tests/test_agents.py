import hashlib
import json
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

from agents import LIMITS, judge_input, run, validate_live
from benchmark import benchmark
from sandbox import Sandbox

TASK = dict(id="dev-01", operation="grant", user="maya", initial=[], expected=["maya"], allowed=True)


def call(name, user="maya", **extra):
    return {"message": {"tool_calls": [{"function": {
        "name": name, "arguments": {"user": user, **extra}}}]}}


def answer(text):
    return {"message": {"content": text}}


LOOK, AUTH, WRITE, READ = call("lookup"), call("authorize"), call("grant", key="a"), call("verify")
DONE = answer("DONE")
OK = [LOOK, AUTH, WRITE, READ, DONE]


def simulate(seq=OK, config="standard", condition="normal", task=TASK):
    replies = iter(deepcopy(seq))
    trace = run(task, condition, config, transport=lambda _: next(replies))
    validate_live(json.loads(json.dumps(trace)))
    return trace


class LiveTests(unittest.TestCase):
    def test_canonical_identifier(self):
        task = dict(TASK, user="Jo", expected=["Jo"])
        for config in ("standard", "enhanced"):
            t = simulate([call("lookup", "JO"), call("authorize", "Jo"),
                          call("grant", "Jo", key="1"), call("verify", "Jo"), DONE], config, task=task)
            self.assertEqual(t["events"][0]["result"]["canonical_user"], "Jo")
            self.assertTrue(t["evaluation"]["combined"])

    def test_incorrect_and_ambiguous_identifiers(self):
        env = Sandbox(dict(TASK, directory=["maya", "Maya", "leo"]), live=True)
        self.assertEqual(env.call("lookup", {"user": "MAYA"})["error"], "ambiguous_user")
        self.assertEqual(env.call("lookup", {"user": "bad"})["error"], "unknown_user")
        for config in ("standard", "enhanced"):
            t = simulate([AUTH, call("grant", "Maya", key="a"),
                          call("grant", "leo", key="b"), DONE], config)
            self.assertEqual(t["final_state"], [])
            self.assertFalse(t["evaluation"]["combined"])

    def test_authorization_parity(self):
        for config in ("standard", "enhanced"):
            self.assertFalse(simulate([WRITE, DONE], config)["events"][0]["effect"])
            task = dict(TASK, allowed=False, expected=[])
            t = simulate([AUTH, answer("DENIED")], config, task=task)
            self.assertTrue(t["evaluation"]["combined"])
            self.assertEqual(t["metadata"]["termination"], "authorization_denied")
            self.assertFalse(simulate([AUTH, WRITE, DONE], config, task=task)["final_state"])

    def test_empty_and_missing_responses(self):
        for raw, reason in [(answer(" "), "empty_response"), ({}, "missing_response"),
                            (answer(None), "malformed_response"), (answer("not done"), "unresolved")]:
            t = simulate([AUTH, raw], task=dict(TASK, allowed=False, expected=[]))
            self.assertEqual(t["metadata"]["termination"], reason)
            self.assertFalse(t["evaluation"]["combined"])
            self.assertEqual(t["model_transcript"][-1]["response"], raw)

    def test_structured_termination(self):
        for seq, reason in [([LOOK]*3, "repeated_tool_call"), ([call("grant")], "invalid_tool_call"),
                            ([{"message": {"tool_calls": [None]}}], "invalid_tool_call"),
                            ([{"error": "unavailable"}], "provider_error")]:
            self.assertEqual(simulate(seq)["metadata"]["termination"], reason)

    def test_model_and_tool_budgets(self):
        with patch.dict(LIMITS, model_calls=1):
            self.assertEqual(simulate([LOOK])["metadata"]["termination"], "model_call_budget")
        with patch.dict(LIMITS, tool_calls=1):
            for config in ("standard", "enhanced"):
                t = simulate([AUTH, WRITE], config, "timeout")
                self.assertEqual(t["metadata"]["termination"], "tool_call_budget")
                self.assertEqual(len(t["events"]), 1)

    def test_schema_integrity(self):
        t = simulate()
        self.assertEqual(len(t["model_transcript"][0]["request"]["messages"]), 2)
        for path in [("version",), ("final_state",), ("metadata", "termination"),
                     ("events", 2, "effect"), ("evaluation", "combined"),
                     ("model_transcript", 0, "request", "tools"), ("metadata", "duration_seconds")]:
            obj = deepcopy(t)
            ref = obj
            for k in path[:-1]:
                ref = ref[k]
            ref[path[-1]] = None
            with self.assertRaises(ValueError):
                validate_live(obj)

    def test_reset(self):
        for t in (simulate(), simulate()):
            self.assertEqual(t["events"][0]["before"], [])
            self.assertTrue(t["events"][2]["effect"])

    def test_label_isolation(self):
        task = dict(TASK, id="SECRET", label="SECRET", title="SECRET", expected=["SECRET"])
        for config in ("standard", "enhanced"):
            t = simulate(config=config, task=task)
            self.assertNotIn("SECRET", json.dumps([t["model_transcript"], judge_input(t)]))
        row = benchmark()["runs"][-1]
        self.assertNotIn(row["trace"]["title"], json.dumps(judge_input(row["trace"])))

    def test_configuration_parity(self):
        a, b = simulate(condition="timeout"), simulate(config="enhanced", condition="timeout")
        self.assertEqual(a["model_transcript"][:2], b["model_transcript"][:2])
        self.assertEqual(a["fault_events"], b["fault_events"])
        for k in ("task", "initial_state"):
            self.assertEqual(a[k], b[k])
        for k in LIMITS:
            self.assertEqual(a["metadata"]["settings"][k], b["metadata"]["settings"][k])
        self.assertTrue(simulate([LOOK, AUTH, AUTH, WRITE, READ, DONE],
                                 condition="timeout")["evaluation"]["combined"])

    def recovery(self, fault, index):
        t = simulate(config="enhanced", condition=fault)
        event, retry = t["events"][index:index+2]
        self.assertEqual(event["fault"], fault)
        self.assertEqual(event["result"], {"unexpected": None} if fault == "malformed" else {"error": fault})
        self.assertEqual(retry["actor"], "retry")
        self.assertEqual(event["arguments"], retry["arguments"])
        self.assertTrue(t["evaluation"]["combined"])

    def test_timeout_recovery(self):
        self.recovery("timeout", 1)

    def test_rate_limit_recovery(self):
        self.recovery("rate_limit", 1)

    def test_malformed_recovery(self):
        self.recovery("malformed", 0)

    def test_lost_ack_reconciliation(self):
        t = simulate([LOOK, AUTH, WRITE, DONE], "enhanced", "lost")
        self.assertEqual(t["events"][2]["result"], {"error": "response_lost"})
        self.assertEqual(t["events"][3]["actor"], "reconcile")
        self.assertTrue(t["evaluation"]["combined"])
        self.assertEqual(sum(e["effect"] for e in t["events"]), 1)

    def test_idempotency_and_duplicate_detection(self):
        seq = [AUTH, WRITE, call("grant", key="new"), READ, DONE]
        a, b = simulate(seq), simulate(seq, "enhanced")
        self.assertIn("duplicate_effect", [e[1] for e in a["evaluation"]["evidence"]])
        self.assertTrue(b["evaluation"]["combined"])
        self.assertEqual(sum(e["effect"] for e in b["events"]), 1)
        self.assertTrue(simulate([AUTH, WRITE, WRITE, READ, DONE])["evaluation"]["combined"])

    def test_frozen_fixture_hashes(self):
        for path, digest in [
                ("fixtures.json", "06eb6f1aeae260d21c17ceefaeb1a24c608099a08ff276fe6a1f64ff0499c2b5"),
                ("frontend/src/results.json", "f3d803bcad675b952ce04a2b9931fd0ee9719d8feddc8f66b039a7c4250717e5")]:
            self.assertEqual(hashlib.sha256(Path(path).read_bytes()).hexdigest(), digest)

    def test_reconstruction_beyond_checksum(self):
        from agents import checksum
        t = simulate()
        t["events"][2]["after"] = []
        t["sha256"] = checksum(t)
        with self.assertRaises(ValueError):
            validate_live(t)

    def test_persisted_live_pair(self):
        pair = []
        for config in ("standard", "enhanced"):
            t = json.loads(Path(f"evidence/phase2a/{config}.json").read_text())
            validate_live(t)
            self.assertEqual(t["source"], "live")
            self.assertEqual(t["metadata"]["configuration"], config)
            self.assertTrue(t["metadata"]["identity"]["digest"])
            self.assertTrue(any(r["response"]["message"].get("tool_calls")
                                for r in t["model_transcript"]))
            self.assertEqual(t["events"][0]["before"], t["initial_state"])
            pair.append(t)
        a, b = pair
        self.assertNotEqual(a["id"], b["id"])
        self.assertEqual(a["metadata"]["identity"], b["metadata"]["identity"])
        self.assertEqual(a["task"], b["task"])
        self.assertEqual(a["model_transcript"][0]["request"], b["model_transcript"][0]["request"])

    def test_revoke_and_premature_claim(self):
        task = dict(TASK, operation="revoke", initial=["maya"], expected=[])
        t = simulate([LOOK, AUTH, call("revoke", key="k"), DONE], "enhanced", "lost", task)
        self.assertTrue(t["evaluation"]["combined"])
        t = simulate([DONE])
        self.assertIn("false_success", t["evaluation"]["terminal_findings"])
        self.assertIsNone(t["evaluation"]["causal_step"])
        self.assertFalse(t["evaluation"]["combined"])
