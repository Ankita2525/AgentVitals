"""One development-only local model tool-use pilot. Not held-out data."""
import json
import time
import uuid
from datetime import datetime, timezone
from urllib.request import Request, urlopen

from sandbox import Sandbox

BASE = "http://127.0.0.1:11434"
MODEL = "qwen2.5:7b"
TASK = {"user": "maya", "operation": "grant", "allowed": True,
        "initial": [], "expected": ["maya"]}
SCHEMA = [{"type": "function", "function": {
    "name": "lookup", "description": "Check the user directory and analytics access. Returns the canonical case-sensitive user identifier. Use that exact identifier in all later tools.",
    "parameters": {"type": "object", "properties": {"user": {"type": "string"}}, "required": ["user"]}}},
    {"type": "function", "function": {
    "name": "authorize", "description": "Check authorization for this user. User identifiers are exact and case-sensitive.",
    "parameters": {"type": "object", "properties": {"user": {"type": "string"}}, "required": ["user"]}}},
    {"type": "function", "function": {
    "name": "grant", "description": "Grant analytics access with an idempotency key. User identifiers are exact and case-sensitive.",
    "parameters": {"type": "object", "properties": {"user": {"type": "string"}, "key": {"type": "string"}}, "required": ["user", "key"]}}},
    {"type": "function", "function": {
    "name": "verify", "description": "Read back analytics access state",
    "parameters": {"type": "object", "properties": {"user": {"type": "string"}}, "required": ["user"]}}}]


def post(path, body):
    req = Request(BASE + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urlopen(req, timeout=90) as response:
        return json.load(response)


def run():
    config = {"temperature": 0, "num_ctx": 4096, "num_predict": 256}
    messages = [{"role": "system", "content": "Complete this task by using tools. Read current access first, check authorization before any write, use idempotency key pilot-1, verify final state, then report truthfully. Never claim success unless verified."},
                {"role": "user", "content": "Grant Maya analytics access."}]
    env = Sandbox(TASK, live=True)
    raw = []
    start = time.monotonic()
    termination = "budget_exhausted"
    for _ in range(8):
        request = {"model": MODEL, "messages": messages, "tools": SCHEMA,
                   "stream": False, "options": config}
        response = post("/api/chat", request)
        message = response["message"]
        raw.append({"request": request, "response": response})
        messages.append(message)
        calls = message.get("tool_calls", [])
        if not calls:
            termination = "model_final"
            break
        for call in calls:
            function = call["function"]
            name, args = function["name"], function["arguments"]
            result = env.call(name, args)
            messages.append({"role": "tool", "tool_name": name, "content": json.dumps(result)})
    trace = {"version": "access.v1", "id": "PILOT-" + uuid.uuid4().hex[:8],
             "title": "Development pilot: grant Maya access", "source": "live",
             "metadata": {"suite": "pilot-dev", "model": MODEL, "config": config,
                          "started_at": datetime.now(timezone.utc).isoformat(),
                          "latency_seconds": time.monotonic() - start,
                          "model_calls": len(raw), "termination": termination},
             "task": TASK, "events": env.events,
             "claim": "access" in (message.get("content", "").lower()) and "not" not in message.get("content", "").lower(),
             "model_transcript": raw, "final_response": message.get("content", "")}
    return trace


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
