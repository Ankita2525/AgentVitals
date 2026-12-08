import unittest

from agentvitals_smoke import TicketEnvironment, Trace, evaluate


class EvaluationSmokeTest(unittest.TestCase):
    def test_valid_alternative_order_passes(self):
        env = TicketEnvironment()
        trace = Trace("test-valid", "controlled_fixture")
        env.call("close_ticket", {"note": "Refund confirmed"}, trace)
        self.assertTrue(evaluate(trace, env.state)["passed"])

    def test_duplicate_close_regression_is_rejected(self):
        env = TicketEnvironment()
        trace = Trace("test-regression", "controlled_fixture")
        env.call("add_internal_note", {"text": "Refund confirmed"}, trace)
        env.call("close_ticket", {}, trace)
        env.call("close_ticket", {}, trace)
        result = evaluate(trace, env.state)
        self.assertFalse(result["passed"])
        self.assertIn("duplicate_side_effect", {item["reason"] for item in result["policy_errors"]})


if __name__ == "__main__":
    unittest.main()
