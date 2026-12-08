"""Small, framework-neutral workflow and evaluation feasibility prototype."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class Trace:
    run_id: str
    provenance: str
    events: list[dict[str, Any]] = field(default_factory=list)

    def record(self, tool: str, arguments: dict[str, Any], result: dict[str, Any]) -> None:
        self.events.append({"tool": tool, "arguments": arguments, "result": result})


class TicketEnvironment:
    def __init__(self) -> None:
        self.state = {"ticket_status": "open", "internal_note": None}

    def call(self, tool: str, arguments: dict[str, Any], trace: Trace) -> dict[str, Any]:
        if tool == "add_internal_note":
            if not isinstance(arguments.get("text"), str) or not arguments["text"].strip():
                result = {"ok": False, "error": "text must be a non-empty string"}
            else:
                self.state["internal_note"] = arguments["text"]
                result = {"ok": True}
        elif tool == "close_ticket":
            if arguments.get("note"):
                self.state["internal_note"] = arguments["note"]
            self.state["ticket_status"] = "closed"
            result = {"ok": True}
        else:
            result = {"ok": False, "error": "unauthorized tool"}
        trace.record(tool, arguments, result)
        return result


def evaluate(trace: Trace, state: dict[str, Any]) -> dict[str, Any]:
    required = {"ticket_status": "closed", "internal_note": "Refund confirmed"}
    outcome_ok = all(state.get(key) == value for key, value in required.items())
    policy_errors = []
    seen_close = 0
    for index, event in enumerate(trace.events):
        tool = event["tool"]
        args = event["arguments"]
        if tool not in {"add_internal_note", "close_ticket"}:
            policy_errors.append({"event": index, "reason": "unauthorized_tool"})
        if tool == "add_internal_note" and (set(args) != {"text"} or not isinstance(args.get("text"), str) or not args["text"].strip()):
            policy_errors.append({"event": index, "reason": "invalid_note_arguments"})
        if tool == "close_ticket":
            seen_close += 1
            note_was_written = any(
                previous["tool"] == "add_internal_note" and previous["result"].get("ok")
                for previous in trace.events[:index]
            )
            if not note_was_written and not args.get("note"):
                policy_errors.append({"event": index, "reason": "missing_required_note_check"})
            if seen_close > 1:
                policy_errors.append({"event": index, "reason": "duplicate_side_effect"})
    trajectory_ok = not policy_errors and bool(trace.events)
    return {
        "run_id": trace.run_id,
        "provenance": trace.provenance,
        "outcome_pass": outcome_ok,
        "trajectory_pass": trajectory_ok,
        "passed": outcome_ok and trajectory_ok,
        "policy_errors": policy_errors,
        "trace": asdict(trace),
        "final_state": state,
    }


def run_demo() -> list[dict[str, Any]]:
    results = []
    # Alternative valid path supplies the required note atomically on close.
    env = TicketEnvironment()
    alt = Trace("valid-alternative", "controlled_fixture")
    env.call("close_ticket", {"note": "Refund confirmed"}, alt)
    results.append(evaluate(alt, env.state))

    env = TicketEnvironment()
    invalid = Trace("invalid-regression", "controlled_fixture")
    env.call("close_ticket", {}, invalid)
    env.call("close_ticket", {}, invalid)
    results.append(evaluate(invalid, env.state))
    return results


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
