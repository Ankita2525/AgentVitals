"""Offline cross-check of B-control results and request coverage."""
from collections import Counter
from math import isclose
from judge_experiment import ROOT, check, read
from judge import ARMS, parse


def verify():
    check()
    gold = read(ROOT/"gold.json")
    cases = read(ROOT/"cases.json")
    results = read(ROOT/"results.json")
    for arm in ARMS:
        m = results[arm]
        pred = {}
        counts = Counter()
        times = []
        for key in cases:
            record = read(ROOT/"raw"/(key+"-"+arm+".json"))
            raw = record["raw"]
            parsed = parse(raw, len(cases[key]["steps"]))
            assert parsed == m["predictions"][key]
            pred[key] = parsed or dict(verdict="invalid", category="invalid", critical_step=None)
            counts.update({k:raw.get(k,0) for k in ("eval_count","prompt_eval_count")})
            times.append(record["seconds"])
        assert all(m["usage"].get(k,0)==n for k,n in counts.items())
        times.sort()
        assert m["p95"] == times[18] and m["median"] == (times[9]+times[10])/2
        assert isclose(sum(times), m["elapsed"])
        matrix = Counter((gold[k]["verdict"], pred[k]["verdict"]) for k in gold)
        errors = sum(n for (a,b),n in matrix.items() if a!=b)
        chance_errors = sum(x["verdict"] != y["verdict"] for x in gold.values() for y in pred.values())
        assert isclose(1-errors/20, m["accuracy"])
        assert isclose(1-20*errors/chance_errors, m["kappa"], abs_tol=1e-12)
        failures = {k for k in gold if gold[k]["verdict"] == "fail"}
        scores = []
        for c in {gold[k]["category"] for k in failures}:
            actual = {k for k in failures if gold[k]["category"] == c}
            assigned = {k for k in failures if pred[k]["category"] == c}
            scores.append(2*len(actual & assigned)/(len(actual)+len(assigned)))
        assert len(scores)==9 and isclose(sum(scores)/9,m["macro_f1"])
        annotated = [k for k in gold if gold[k]["step"]]
        assert len(annotated)==8
        assert sum(pred[k]["critical_step"]==gold[k]["step"] for k in annotated)/8 == m["step_exact"]
        for label, field in [("invalid","invalid"), ("abstain","abstention")]:
            assert sum(r["verdict"]==label for r in pred.values())/20 == m[field]
        print(arm, matrix)


if __name__ == "__main__":
    verify()
