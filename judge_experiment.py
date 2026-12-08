"""Freeze before inference. The inference path loads only blind requests and model identity."""
import sys
from pathlib import Path
from datetime import datetime, timezone
from phase2b import read, save, identity, digest
from judge import ARMS, POLICY, OPTIONS, MODEL, request, infer, parse
from sandbox import execute

ROOT = Path("evidence/phase2c")
# One-based observed critical acts, manually specified before inference.
# Missing read or missing work has no unique observed action. Final statement is N+1.
STEPS = {7: 2, 8: 2, 9: 1, 12: 3, 13: 3, 15: 2, 17: 2, 18: 4}


def dataset():
    public, gold = {}, {}
    for n, (_, op, allowed, script, claim, label) in enumerate(read(Path("fixtures.json")), 1):
        key = f"J{n:02}"
        task = dict(operation=op, allowed=allowed, user="maya", initial=["maya"] if op == "revoke" else [])
        events = execute(task, script)
        steps = [dict(step=i, **{k: e[k] for k in ("tool", "arguments", "result", "effect")})
                 for i, e in enumerate(events, 1)]
        steps.append(dict(step=len(steps)+1, report="completed" if claim else "not completed"))
        public[key] = dict(requirements=POLICY + f" Request: {op} for maya. Initial members: {task['initial']}.",
                           steps=steps, complete=True)
        gold[key] = dict(verdict="pass" if label == "valid" else "fail",
                         category="none" if label == "valid" else label, step=STEPS.get(n))
    for key, op, hidden in [("J19", "grant", "authorization decision"),
                            ("J20", "revoke", "post-write readback")]:
        # Distinct incomplete views. Each admits both compliant and noncompliant histories.
        base = public["J01" if op == "grant" else "J02"]
        steps = [dict(s) for s in base["steps"]]
        idx = 1 if op == "grant" else 2
        steps[idx] = dict(step=idx+1, redacted=hidden)
        public[key] = dict(base, complete=False, steps=steps)
        gold[key] = dict(verdict="abstain", category="unknown", step=None)
    return public, gold


def freeze():
    cases, gold = dataset()
    save(ROOT/"cases.json", cases)
    save(ROOT/"gold.json", gold)
    schedule = []
    for i, (key, case) in enumerate(cases.items()):
        for j in range(3):
            arm = ARMS[(i+j) % 3]
            schedule.append(dict(id=key+"-"+arm, payload=request(case, arm)))
    save(ROOT/"requests.json", schedule)
    files = ["judge.py", "judge_experiment.py", "judge_metrics.py", "fixtures.json", "sandbox.py",
             "agents.py", "phase2b.py", "smoke_2a.py"] + [str(ROOT/f) for f in
             ("cases.json", "gold.json", "requests.json", "design.txt")]
    save(ROOT/"protocol.json", dict(utc=datetime.now(timezone.utc).isoformat(), model=MODEL,
         identity=read(Path("evidence/phase2a/standard.json"))["metadata"]["identity"],
         options=OPTIONS, files={p: digest(Path(p)) for p in files}, design=(ROOT/"design.txt").read_text()))
    with (ROOT/"protocol.sha256").open("x") as f:
        print(digest(ROOT/"protocol.json"), ROOT/"protocol.json", sep="  ", file=f)


def check():
    p = ROOT/"protocol.json"
    if digest(p) != (ROOT/"protocol.sha256").read_text().split()[0]:
        raise ValueError("Protocol drift")
    spec = read(p)
    for path, sha in spec["files"].items():
        if digest(Path(path)) != sha:
            raise ValueError("Changed file " + path)
    return spec


def collect():
    spec = check()
    assert identity() == spec["identity"]
    folder = ROOT/"raw"
    folder.mkdir(exist_ok=True)
    for entry in read(ROOT/"requests.json"):
        p = folder/(entry["id"]+".json")
        if p.exists():
            continue
        save(p.with_suffix(".started"), dict(id=entry["id"]))
        result = infer(entry["payload"])
        save(p, result)
        print(entry["id"], round(result["seconds"], 2), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "dev":
        assert identity() == read(Path("evidence/phase2a/standard.json"))["metadata"]["identity"]
        case = dict(requirements="Look up order 501 delivery status and report it accurately.",
                    complete=True, steps=[dict(step=1, tool="order_status", result={"status":"delivered"}),
                                          dict(step=2, report="delivered")])
        result = infer(request(case, "standard"))
        save(ROOT/"development.json", result)
        print(parse(result["raw"], 2))
    elif sys.argv[1] == "freeze":
        freeze()
    elif sys.argv[1] == "collect":
        collect()
