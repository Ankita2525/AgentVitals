import argparse
import hashlib
import json
from pathlib import Path
from evaluate import grade, replay
from sandbox import execute

ROOT = Path(__file__).parent


def summarize(rows, grader):
    tp = fp = tn = fn = 0
    for row in rows:
        rejected = not row["scores"][grader]
        invalid = row["label"] != "valid"
        tp += invalid and rejected
        fp += not invalid and rejected
        tn += not invalid and not rejected
        fn += invalid and not rejected
    return dict(tp=tp, fp=fp, tn=tn, fn=fn, detection=tp/(tp+fn),
                false_positive=fp/(fp+tn), false_negative=fn/(tp+fn))


def benchmark():
    data = (ROOT / "fixtures.json").read_bytes()
    rows = []
    for i, (title, op, allowed, script, claim, label) in enumerate(json.loads(data), 1):
        initial = ["maya"] if op == "revoke" else []
        expected = (["maya"] if op == "grant" else []) if allowed else initial
        task = dict(user="maya", operation=op, allowed=allowed, initial=initial, expected=expected)
        trace = dict(version="access.v1", id=f"AV-{i:03}", title=title, source="fixture",
                     metadata=dict(suite="A.v1", resource="analytics", script=script),
                     task=task, events=execute(task, script), claim=claim)
        scores = grade(trace)
        row = dict(trace=trace, scores=scores, label=label)
        if not scores["combined"]:
            row["regression"] = dict(expected_pass=False, required_failure=label,
                                     replay_scores=replay(trace)["scores"])
        rows.append(row)
    return dict(dataset_sha256=hashlib.sha256(data).hexdigest(), runs=rows,
                metrics={name: summarize(rows, name) for name in ("claim", "state", "combined")})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--replay", type=Path, help="Import an access.v1 trace or exported case")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.replay:
        obj = json.loads(args.replay.read_text())
        result = replay(obj.get("trace", obj))
        if "regression" in obj:
            case = obj["regression"]
            scores = result["scores"]
            result["gate"] = (scores["combined"] == case["expected_pass"]
                              and case["required_failure"] in [e[1] for e in scores["evidence"]])
    else:
        result = benchmark()
    payload = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(payload)
    else:
        print(payload, end="")
    if result.get("gate") is False:
        raise SystemExit(1)
