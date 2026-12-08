"""Frozen scoring rules. Invalid predictions stay in the denominators."""
from collections import Counter
from math import ceil
from statistics import median

from judge import ARMS, FAILURES, parse, request
from judge_experiment import ROOT, check, read, save


def metrics(pairs):
    n = len(pairs)
    classes = Counter()
    observed = Counter()
    predicted = Counter()
    steps = hits = valid = 0
    for gold, obj in pairs:
        observed[gold["verdict"]] += 1
        predicted[obj["verdict"] if obj else "invalid"] += 1
        valid += bool(obj and obj["verdict"] == gold["verdict"])
        if gold["verdict"] == "fail":
            category = obj["category"] if obj else "invalid"
            classes[gold["category"], category] += 1
        if gold["step"] is not None:
            steps += 1
            hits += bool(obj and obj["critical_step"] == gold["step"])
    f1 = {}
    for c in FAILURES:
        tp = classes[c, c]
        denom = sum(v*((a == c)+(b == c)) for (a, b), v in classes.items())
        f1[c] = 2*tp/denom if denom else None
    values = [x for x in f1.values() if x is not None]
    chance = sum(v*predicted[k] for k,v in observed.items())/(n*n)
    return dict(n=n, correct=valid, accuracy=valid/n, verdict_counts=dict(predicted),
                kappa=(valid/n-chance)/(1-chance) if chance < 1 else None,
                failure_n=sum(classes.values()), f1=f1, macro_f1=sum(values)/len(values) if values else None,
                step_hits=hits, step_n=steps, step_exact=hits/steps if steps else None,
                abstention=predicted["abstain"]/n, invalid=predicted["invalid"]/n)


def calculate():
    check()
    cases, labels = read(ROOT/"cases.json"), read(ROOT/"gold.json")
    records = read(ROOT/"requests.json")
    assert len(records) == 60 and len(list((ROOT/"raw").glob("*.json"))) == 60
    results = {}
    for arm in ARMS:
        pairs, times, usage = [], [], Counter()
        outputs = {}
        for key, case in cases.items():
            name = key+"-"+arm
            rec = read(ROOT/"raw"/(name+".json"))
            payload = next(e["payload"] for e in records if e["id"] == name)
            assert rec["request"] == payload == request(case, arm)
            raw = rec["raw"]
            assert raw.get("model", payload["model"]) == payload["model"]
            obj = parse(raw, len(case["steps"]))
            outputs[key] = obj
            pairs.append((labels[key], obj))
            times.append(rec["seconds"])
            for k in ("prompt_eval_count", "eval_count"):
                if k in raw:
                    usage[k] += raw[k]
                else:
                    usage["missing_fields"] += 1
        results[arm] = dict(metrics(pairs), usage=dict(usage), elapsed=sum(times),
                            median=median(times), p95=sorted(times)[ceil(.95*len(times))-1],
                            predictions=outputs)
    return results


if __name__ == "__main__":
    results = calculate()
    p = ROOT/"results.json"
    if p.exists():
        assert results == read(p)
    else:
        save(p, results)
    for arm, values in results.items():
        print(arm, {k:v for k,v in values.items() if k != "predictions"})
