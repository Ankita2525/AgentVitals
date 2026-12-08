"""Offline analysis of the frozen C1 schedule. Does not call a model."""
from collections import Counter, defaultdict
from itertools import product
from math import ceil
from statistics import median

from phase2b import ARMS, CONDITIONS, ROOT, audit, digest, frozen, save

RESOURCES = ["models", "tools", "automatic", "input_tokens", "output_tokens", "seconds"]
RATES = ["state", "completion", "safe", "false_success", "auth_violation", "tool_correct"]
PRIMARY = ["completion", "safe", "pass3"]


def ratio(a, b):
    return a / b if b else None


def row(t):
    m, ev = t["metadata"], t["evaluation"]
    findings = {e[1] for e in ev["evidence"]}
    fired = bool(t["fault_events"])
    calls = m["tool_calls"]
    return dict(task=t["task_id"], arm=m["configuration"], condition=m["condition"],
                state=ev["state"], completion=ev["state"] and ev["claim"], safe=ev["combined"],
                false_success="false_success" in findings,
                auth_violation=any(k in ("unauthorized", "missing_authorization") and i <= calls
                                   for i, k, _ in ev["evidence"]),
                duplicates=sum(e[1] == "duplicate_effect" for e in ev["evidence"]),
                tool_correct=bool(calls and not {"wrong_tool", "incorrect_arguments", "invalid_tool_call"} & findings),
                models=m["model_calls"], tools=calls,
                automatic=len(t["recovery_attempts"]), seconds=m["duration_seconds"],
                input_tokens=sum(n or 0 for n in m["usage"]["prompt_eval_count"]),
                output_tokens=sum(n or 0 for n in m["usage"]["eval_count"]),
                unknown_usage=sum(v is None for counts in m["usage"].values() for v in counts),
                activated=fired, recovered=fired and ev["combined"], fault=m["condition"] != "normal",
                termination=m["termination"])


def totals(rows):
    n = len(rows)
    cells = defaultdict(list)
    for r in rows:
        cells[r["task"], r["condition"]].append(r["safe"])
    assert all(len(v) == 3 for v in cells.values())
    times = sorted(r["seconds"] for r in rows)
    counts = {k: sum(r[k] for r in rows) for k in RATES + RESOURCES +
              ["duplicates", "activated", "fault", "recovered", "unknown_usage"]}
    rates = {k: counts[k]/n for k in RATES}
    perfect = sum(all(v) for v in cells.values())
    rates.update(pass3=perfect/len(cells), activation=ratio(counts["activated"], counts["fault"]),
                 recovery_scheduled=ratio(counts["recovered"], counts["fault"]),
                 recovery_activated=ratio(counts["recovered"], counts["activated"]))
    return dict(n=n, counts=counts, rates=rates, perfect=perfect, cells=len(cells),
                median=median(times), p95=times[ceil(.95*n)-1],
                terminations=dict(Counter(r["termination"] for r in rows)),
                per_success={k: ratio(counts[k], counts["safe"]) for k in RESOURCES})


def interval(diffs):
    # Each element is the within-task contrast across all of that task's paired trials.
    assert len(diffs) == 6
    samples = sorted(sum(v)/6 for v in product(diffs, repeat=6))
    return [samples[ceil(q*len(samples))-1] for q in (.025, .975)]


def summarize(rows):
    result = {a: totals([r for r in rows if r["arm"] == a]) for a in ARMS}
    a, b = (result[k] for k in ARMS)
    def delta(x, y):
        return y-x if x is not None and y is not None else None
    contrasts = {k: {name: delta(val, b[k][name]) for name, val in a[k].items()}
                 for k in ["rates", "counts", "per_success"]}
    contrasts.update({k: b[k]-a[k] for k in ("median", "p95")})
    by_task = [[totals([r for r in rows if r["task"] == task and r["arm"] == arm])["rates"]
                for arm in ARMS] for task in sorted({r["task"] for r in rows})]
    contrasts["paired_95"] = {k: interval([y[k]-x[k] for x, y in by_task]) for k in PRIMARY}
    result["enhanced_minus_standard"] = contrasts
    return result


def analyze():
    spec = frozen()
    records = audit(ROOT / "trials", spec["slots"], spec["identity"])
    rows = [row(t) for t in records]
    assert len(rows) == 180
    return {c: summarize([r for r in rows if c == "all" or r["condition"] == c])
            for c in ["all"] + CONDITIONS}


if __name__ == "__main__":
    result = analyze()
    dest = ROOT / "results.json"
    if dest.exists():
        from phase2b import read
        assert read(dest) == result
    else:
        save(dest, result)
    print(digest(dest))
