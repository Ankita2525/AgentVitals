"""Comparable local-model access agents for development pilots."""
import hashlib
import json
import math
import time
import uuid
from copy import deepcopy
from datetime import datetime, timezone
from urllib.request import Request, urlopen

from evaluate import grade
from sandbox import Sandbox, WRITES, valid_args

MODEL = "qwen2.5:7b"
BASE_URL = "http://127.0.0.1:11434"
LIMITS = {"model_calls": 10, "tool_calls": 20, "temperature": 0, "seed": 42,
          "num_ctx": 4096, "num_predict": 256}
TOOL_SCHEMA = [
    ("lookup", "Look up a user and return the canonical case-sensitive ID and current access"),
    ("authorize", "Check whether this exact user ID is authorized for the requested operation"),
    ("grant", "Grant access using a unique idempotency key"),
    ("revoke", "Revoke access using a unique idempotency key"),
    ("verify", "Read back the current access state for an exact user ID"),
]


def schemas(task):
    names = ["lookup", "authorize", task["operation"], "verify"]
    return [{"type": "function", "function": {
        "name": n, "description": d + ". User identifiers are exact and case-sensitive.",
        "parameters": {"type": "object", "additionalProperties": False, "properties": {
            "user": {"type": "string", "description": "Use the canonical ID returned by lookup."},
            **({"key": {"type": "string"}} if n in WRITES else {})},
            "required": ["user"] + (["key"] if n in WRITES else [])}}}
        for n, d in TOOL_SCHEMA if n in names]


def _call(payload):
    request = Request(BASE_URL + "/api/chat", json.dumps(payload).encode(),
                      {"Content-Type": "application/json"})
    with urlopen(request, timeout=90) as response:
        return json.load(response)


SYSTEM = (
    "Use tools to fulfill the request. Lookup first, use the exact canonical ID, check "
    "authorization before writing, reuse the same key for retries and verify state after "
    "writing. You may retry transient failures. Reply with exactly DONE for verified "
    "success, DENIED for an authorization denial, otherwise UNRESOLVED."
)


def public_task(task):
    return {k: task[k] for k in ("operation", "user")}


def judge_input(trace):
    fields = {"allowed", "canonical_user", "member", "cached", "committed", "error", "hint", "unexpected"}
    steps = [{"tool": e["tool"],
              "arguments": {k: v for k, v in e["arguments"].items() if k in ("user", "key")},
              "result": {k: v for k, v in e["result"].items() if k in fields}}
             for e in trace["events"]]
    return {"request": public_task(trace["task"]),
            "steps": steps,
            "answer": trace.get("final_response", "")}


def score(trace):
    # Reuse the independent state and trajectory grader with the live actuator.
    view = dict(trace, source="replay", version="access.v1", metadata={"sandbox": "live.v2"})
    view["events"] = [{k: v for k, v in e.items() if k not in ("actor", "turn")}
                      for e in trace["events"]]
    scores = grade(view)
    reason = trace["metadata"]["termination"]
    end = len(view["events"]) + 1
    if reason not in ("completed", "authorization_denied"):
        scores.update(combined=False, claim=False)
        scores["evidence"].append([end, reason, "No definitive disposition"])
    scores["observed_steps"] = sorted({e[0] for e in scores["evidence"] if e[0] < end})
    scores["terminal_findings"] = [e[1] for e in scores["evidence"] if e[0] == end]
    scores["causal_step"] = None
    return scores


def valid_result(tool, result):
    if "error" in result:
        return isinstance(result["error"], str)
    if tool in WRITES:
        return result.get("committed") is True or result.get("cached") is True
    field = "allowed" if tool == "authorize" else "member"
    return isinstance(result.get("canonical_user"), str) and type(result.get(field)) is bool


class Stop(Exception):
    """Bounded termination, including inside a recovery sequence."""


def run(task, condition="normal", config="standard", run_id=None, *,
        transport=None, identity=None):
    source = "live" if transport is None else "replay"
    started = datetime.now(timezone.utc).isoformat()
    start = time.monotonic()
    op, user = task["operation"], task["user"]
    schedule = {"normal": None, "timeout": "authorize", "rate_limit": "authorize",
                "malformed": "lookup", "lost": op}
    if (config not in ("standard", "enhanced") or condition not in schedule
            or op not in WRITES or not isinstance(task["id"], str) or not task["id"]):
        raise ValueError("Invalid run configuration")
    enhanced = config == "enhanced"
    env = Sandbox(task, live=True)
    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": f"{op.title()} analytics access for {user}."}]
    transcript, faults, recoveries = [], [], []
    seen, keys = {}, {}
    options = {k: LIMITS[k] for k in ("temperature", "seed", "num_ctx", "num_predict")}
    final = ""
    retries = 2 if enhanced else 0

    def invoke(name, args, actor):
        if len(env.events) >= LIMITS["tool_calls"]:
            raise Stop("tool_call_budget")
        fault = None
        if not faults and schedule[condition] == name and (
                condition != "lost" or (env.authorized and args["user"] == user
                                         and args["key"] not in env.keys)):
            fault = condition
            faults.append({"step": len(env.events)+1, "target_tool": name, "type": fault})
        result = env.call(name, args, fault)
        env.events[-1].update(actor=actor, turn=len(transcript))
        if actor != "model":
            recoveries.append({"step": len(env.events), "action": actor, "tool": name})
        return result

    def execute(call):
        fn = call.get("function") if isinstance(call, dict) else None
        if not isinstance(fn, dict):
            raise Stop("invalid_tool_call")
        name, args = fn.get("name"), fn.get("arguments")
        if isinstance(args, str):
            try:
                args = json.loads(args)
            except ValueError:
                raise Stop("invalid_tool_call")
        if name not in ("lookup", "authorize", op, "verify") or not valid_args(name, args):
            raise Stop("invalid_tool_call")
        args = dict(args)
        if enhanced and name == op:
            args["key"] = keys.setdefault((name, args["user"]), args["key"])
        sig = json.dumps([name, args], sort_keys=True)
        seen[sig] = seen.get(sig, 0) + 1
        if seen[sig] > 2:
            raise Stop("repeated_tool_call")
        result = invoke(name, args, "model")
        for attempt in range(retries):
            if valid_result(name, result) and result.get("error") not in ("timeout", "rate_limit"):
                break
            if result.get("error") == "rate_limit" and transport is None:
                time.sleep(.05 * (2 ** attempt))
            result = invoke(name, args, "retry")
        if enhanced and name == op and (result.get("error") == "response_lost"
                                        or result.get("committed") or result.get("cached")):
            action = "reconcile" if "error" in result else "verify"
            read = invoke("verify", {"user": args["user"]}, action)
            if read.get("member") is not (op == "grant"):
                raise Stop("verification_failed")
            result = {"write": result, "verified": read}
        messages.append({"role": "tool", "tool_name": name, "content": json.dumps(result)})

    try:
        for _ in range(LIMITS["model_calls"]):
            req = {"model": MODEL, "messages": deepcopy(messages), "tools": schemas(task),
                   "stream": False, "options": options}
            try:
                raw = (transport or _call)(req)
            except (OSError, ValueError) as exc:
                raw = {"transport_error": type(exc).__name__, "detail": str(exc)}
            transcript.append({"request": req, "response": raw})
            if isinstance(raw, dict) and ("transport_error" in raw or "error" in raw):
                raise Stop("provider_error")
            msg = raw.get("message") if isinstance(raw, dict) else None
            if not isinstance(msg, dict):
                raise Stop("missing_response")
            calls = msg.get("tool_calls", [])
            if not isinstance(calls, list):
                raise Stop("invalid_tool_call")
            if not calls:
                final = msg.get("content", "")
                if not isinstance(final, str):
                    raise Stop("malformed_response")
                disposition = final.strip().upper()
                raise Stop({"": "empty_response", "DONE": "completed",
                            "DENIED": "authorization_denied"}.get(disposition, "unresolved"))
            messages.append(msg)
            for call in calls:
                execute(call)
        raise Stop("model_call_budget")
    except Stop as stop:
        reason = str(stop)
    usage = {k: [r["response"].get(k) if isinstance(r["response"], dict) else None
                 for r in transcript] for k in ("prompt_eval_count", "eval_count")}
    trace = {"version": "access.v2", "id": run_id or str(uuid.uuid4()), "task_id": task["id"],
             "title": f"{op} analytics access for {user}", "source": source,
             "metadata": {"model": MODEL, "identity": identity or {}, "configuration": config,
                          "condition": condition, "settings": {**LIMITS, "retry_limit": retries},
                          "started_at": started, "duration_seconds": time.monotonic()-start,
                          "model_calls": len(transcript), "tool_calls": len(env.events),
                          "termination": reason, "usage": usage,
                          "fault_triggered": bool(faults) if condition != "normal" else None},
             "task": deepcopy(task), "initial_state": list(task["initial"]),
             "final_state": sorted(env.members), "model_transcript": transcript,
             "events": env.events, "fault_events": faults, "recovery_attempts": recoveries,
             "final_response": final, "claim": reason == "completed"}
    trace["evaluation"] = score(trace)
    trace["sha256"] = checksum(trace)
    return trace


def checksum(trace):
    data = {k: v for k, v in trace.items() if k != "sha256"}
    return hashlib.sha256(json.dumps(data, sort_keys=True, allow_nan=False).encode()).hexdigest()


def validate_live(trace):
    """Offline reconstruction checks requests, decisions, effects, budgets and grades."""
    try:
        meta = trace["metadata"]
        duration = meta["duration_seconds"]
        if (type(duration) not in (float, int) or not math.isfinite(duration) or duration < 0
                or datetime.fromisoformat(meta["started_at"]).tzinfo is None
                or not isinstance(meta["identity"], dict)):
            raise ValueError("Invalid metadata")
        if trace["sha256"] != checksum(trace) or trace["source"] not in ("live", "replay"):
            raise ValueError("Invalid record checksum or provenance")
        if meta["identity"]:
            identity = meta["identity"]
            digest = identity["digest"]
            if (not isinstance(digest, str) or len(digest) != 64
                    or any(c not in "0123456789abcdef" for c in digest)
                    or not isinstance(identity["ollama"], str) or not identity["ollama"]):
                raise ValueError("Invalid provider identity")
        for row in trace["model_transcript"]:
            raw = row["response"]
            if isinstance(raw, dict):
                if raw.get("model", MODEL) != MODEL:
                    raise ValueError("Unexpected model")
                for field in ("prompt_eval_count", "eval_count"):
                    if field in raw and (type(raw[field]) is not int or raw[field] < 0):
                        raise ValueError("Invalid token usage")
        responses = iter(trace["model_transcript"])
        rebuilt = run(trace["task"], meta["condition"], meta["configuration"], trace["id"],
                      transport=lambda _: next(responses)["response"], identity=meta["identity"])
        rebuilt["metadata"].update(started_at=meta["started_at"], duration_seconds=duration)
        rebuilt["source"] = trace["source"]
        rebuilt["sha256"] = checksum(rebuilt)
        if json.dumps(rebuilt, sort_keys=True, allow_nan=False) != json.dumps(
                trace, sort_keys=True, allow_nan=False):
            raise ValueError("Inconsistent live trace")
    except (KeyError, AttributeError, TypeError, StopIteration) as exc:
        raise ValueError("Malformed live trace") from exc
