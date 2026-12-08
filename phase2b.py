"""Serial local paired execution. A reserved slot can never be run again."""
import hashlib
import json
import os
import sys
from pathlib import Path
from unittest.mock import patch

from agents import LIMITS, MODEL, run, validate_live
from smoke_2a import TASK, get

ROOT = Path("evidence/phase2b")
ARMS = ["standard", "enhanced"]
CONDITIONS = ["normal", "timeout", "rate_limit", "malformed", "lost"]


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, data):
    with path.open("x") as f:
        json.dump(data, f, indent=2)
        f.flush()
        os.fsync(f.fileno())


def identity():
    m = next(m for m in get("tags")["models"] if m["name"] == MODEL)
    info = dict(ollama=get("version")["version"], digest=m["digest"], details=m["details"])
    if info != read(Path("evidence/phase2a/standard.json"))["metadata"]["identity"]:
        raise ValueError("Model drift")
    return info


def pair(task, condition, seed, index, prefix):
    for arm in ARMS[::(-1 if index % 2 else 1)]:
        yield dict(id=f"{prefix}-{index:03}-{arm}", task=task, condition=condition,
                   seed=seed, config=arm)


def pilot():
    for i, c in enumerate(["normal", "denial"] + CONDITIONS[1:]):
        task = dict(TASK, allowed=False, expected=[], id="dev-02") if c == "denial" else TASK
        yield from pair(task, "normal" if c == "denial" else c, 42, i, "dev")


def check(t, slot, info):
    m = t["metadata"]
    with patch.dict(LIMITS, seed=slot["seed"]):
        validate_live(t)
        assert m["settings"]["seed"] == slot["seed"]
    assert t["source"] == "live" and t["task"] == slot["task"] and t["id"] == slot["id"]
    assert m["identity"] == info and m["condition"] == slot["condition"]
    assert m["configuration"] == slot["config"]
    assert m["model_calls"] <= LIMITS["model_calls"] and m["tool_calls"] <= LIMITS["tool_calls"]
    assert t["initial_state"] == t["task"]["initial"]
    for item in t["model_transcript"]:
        assert not ({"expected", "label", "task_id", "evaluation", "condition"} & item["request"].keys())


def execute(folder, slots, info):
    folder.mkdir(parents=True, exist_ok=True)
    for s in slots:
        path = folder / (s["id"] + ".json")
        if path.exists():
            check(read(path), s, info)
            continue
        marker = path.with_suffix(".started")
        if marker.exists():
            print("Interrupted, retained", marker, flush=True)
            continue
        save(marker, s)
        with patch.dict(LIMITS, seed=s["seed"]):
            t = run(s["task"], s["condition"], s["config"], s["id"], identity=info)
        tmp = path.with_suffix(".partial")
        save(tmp, t)
        os.link(tmp, path)
        tmp.unlink()
        check(read(path), s, info)
        print(s["id"], s["condition"], t["metadata"]["termination"],
              t["metadata"]["fault_triggered"], t["evaluation"]["combined"],
              round(t["metadata"]["duration_seconds"], 2), flush=True)


if __name__ == "__main__" and sys.argv[1] == "pilot":
    execute(ROOT / "pilot", pilot(), identity())


def audit(folder, slots, info):
    records = []
    for slot in slots:
        path = folder / (slot["id"] + ".json")
        assert read(path.with_suffix(".started")) == slot
        t = read(path)
        check(t, slot, info)
        events = t["events"]
        hits = [e for e in events if e["fault"]]
        assert len(hits) == len(t["fault_events"]) <= 1
        if hits:
            e = hits[0]
            fault = slot["condition"]
            assert e["fault"] == fault
            assert e["result"] == {"lost": {"error": "response_lost"},
                                    "malformed": {"unexpected": None}}.get(fault, {"error": fault})
            assert e["effect"] == (fault == "lost")
        if events:
            assert events[0]["before"] == slot["task"]["initial"]
        first = t["model_transcript"][0]["request"]
        task = slot["task"]
        assert first["messages"][1] == {"role": "user", "content":
            f'{task["operation"].title()} analytics access for {task["user"]}.'}
        if len(records) % 2:
            assert records[-1]["model_transcript"][0]["request"] == first
            assert records[-1]["task"] == task
        records.append(t)
    assert len(records) == len(list(folder.glob("*.json")))
    return records


if __name__ == "__main__" and sys.argv[1] == "gate":
    data = audit(ROOT / "pilot", pilot(), read(Path("evidence/phase2a/standard.json"))["metadata"]["identity"])
    for t in data:
        m = t["metadata"]
        steps = [e["actor"] + "/" + e["tool"] for e in t["events"]]
        print(t["id"], m["condition"], steps, t["evaluation"]["terminal_findings"])
        assert any(e["actor"] == "model" for e in t["events"])
        assert bool(t["fault_events"]) == (m["condition"] != "normal")
        if m["configuration"] == "enhanced" and t["fault_events"]:
            action = "reconcile" if m["condition"] == "lost" else "retry"
            assert any(e["actor"] == action for e in t["events"])
    print("pilot seconds", sum(t["metadata"]["duration_seconds"] for t in data))


def heldout():
    tasks = []
    for i, (user, op, allowed, bystanders) in enumerate([
            ("Nora.K", "grant", True, ["leo"]),
            ("u-204", "revoke", True, ["leo", "u-240"]),
            ("sam_17", "grant", False, ["sam_71"]),
            ("Ivy", "revoke", False, ["leo"]),
            ("acct-908", "grant", True, ["acct-980", "leo"]),
            ("Ren.L", "revoke", True, ["ren_m"])]):
        initial = sorted(bystanders + ([user] if op == "revoke" else []))
        expected = sorted(bystanders + ([user] if op == "grant" else [])) if allowed else initial
        tasks.append(dict(id=f"C{i+1}", user=user, operation=op, allowed=allowed,
                          directory=sorted(bystanders + [user]), initial=initial, expected=expected))
    return tasks


def schedule(tasks):
    for r, seed in enumerate([42, 43, 44]):
        for j in range(5):
            for k in range(6):
                i = (k + 2*r + j) % 6
                c = CONDITIONS[(j + r) % 5]
                yield from pair(tasks[i], c, seed, r*30+j*6+k, "C1")


FILES = ["phase2b.py", "agents.py", "sandbox.py", "evaluate.py", "smoke_2a.py",
         "fixtures.json", "frontend/src/results.json", "evidence/phase2a/standard.json",
         "evidence/phase2a/enhanced.json"]


def frozen():
    p = ROOT / "protocol.json"
    if digest(p) != (ROOT / "protocol.sha256").read_text().split()[0]:
        raise ValueError("Protocol drift")
    spec = read(p)
    for path, sha in spec["files"].items():
        if digest(Path(path)) != sha:
            raise ValueError("Artifact drift " + path)
    assert spec["slots"] == list(schedule(spec["tasks"]))
    return spec


if __name__ == "__main__" and sys.argv[1] == "benchmark":
    spec = frozen()
    info = identity()
    assert info == spec["identity"]
    from datetime import datetime, timezone
    warm = run(TASK, identity=info)
    save(ROOT / ("warmup-" + warm["id"] + ".json"), warm)
    validate_live(warm)
    assert warm["metadata"]["termination"] != "provider_error"
    print("Warmup complete", datetime.now(timezone.utc), flush=True)
    execute(ROOT / "trials", spec["slots"], info)


if __name__ == "__main__" and sys.argv[1] == "freeze":
    from datetime import datetime, timezone
    tasks = heldout()
    slots = list(schedule(tasks))
    assert len({s["id"] for s in slots}) == 180
    info = read(Path("evidence/phase2a/standard.json"))["metadata"]["identity"]
    audit(ROOT / "pilot", pilot(), info)
    path = ROOT / "protocol.json"
    save(path, dict(version="C1", frozen_utc=datetime.now(timezone.utc).isoformat(),
        model=MODEL, identity=info, settings=LIMITS, seeds=[42, 43, 44], repetitions=3,
        tasks=tasks, slots=slots, arms=ARMS, conditions=CONDITIONS,
        files={p: digest(Path(p)) for p in FILES}, protocol=(ROOT / "design.txt").read_text()))
    with (ROOT / "protocol.sha256").open("x") as f:
        print(digest(path), path, file=f)
    frozen()
