"""Render reproducible Markdown tables from independently checked aggregate data."""
from phase2b import ROOT, ARMS, read


def fmt(x, scale=1):
    return "—" if x is None else f"{scale*x:.2f}"


def table(header, rows):
    print("| " + " | ".join(header.split()) + " |")
    print("|" + "---|"*len(header.split()))
    for r in rows:
        print("| " + " | ".join(map(str, r)) + " |")
    print()


def report(data):
    groups = [(condition, arm, d[arm]) for condition, d in data.items() for arm in ARMS]
    print("### Scheduled outcomes\n")
    print("Counts use all scheduled trials. Completion requires the correct state and definitive response. Safe success also requires all trajectory checks. Pass³ counts task-condition cells with three safe successes. Auth counts runs with prohibited or unapproved attempts, including blocked attempts. Tool counts runs meeting the frozen tool-correctness rule.\n")
    rows = []
    for condition, arm, d in groups:
        c = d["counts"]
        rows.append([condition, arm, d["n"], c["state"], c["completion"], c["safe"],
                     f'{d["perfect"]}/{d["cells"]}', c["false_success"], c["auth_violation"],
                     c["duplicates"], c["tool_correct"]])
    table("Condition Arm N State Completion Safe Pass³ False-success Auth Extra-commits Tool", rows)
    print("### Fault activation and recovery\n")
    print("Recovery requires an injected fault followed by safe success. Assigned rates retain runs that never reached the fault. Activated rates condition on the agent reaching it, which can select different subsets. All excludes normal in this table. A denied request cannot trigger loss after commit.\n")
    rows = []
    for condition, arm, d in groups:
        c = d["counts"]
        if c["fault"]:
            rows.append([condition, arm, c["fault"], c["activated"], c["recovered"],
                         fmt(d["rates"]["recovery_scheduled"], 100), fmt(d["rates"]["recovery_activated"], 100)])
    table("Condition Arm Assigned Activated Recovered %Assigned %Activated", rows)
    print("### Paired differences\n")
    print("Enhanced minus standard in percentage points with 95% percentile intervals. All 46,656 ordered six-task bootstrap samples retain paired arms, seeds and all relevant conditions within each task. Only six distinct task clusters support these descriptive intervals.\n")
    rows = []
    for condition, d in data.items():
        delta = d["enhanced_minus_standard"]
        def ci(k):
            lo, hi = delta["paired_95"][k]
            return f'{delta["rates"][k]*100:+.1f} [{lo*100:.1f}, {hi*100:.1f}]'
        rows.append([condition, ci("completion"), ci("safe"), ci("pass3")])
    table("Condition Completion Safe Pass³", rows)
    print("### Resource totals and per-run latency\n")
    print("Automatic calls are included in tools. Tokens are summed Ollama prompt and evaluation counts, including repeated context. Latency includes tool recovery and excludes the warmup. Times are seconds.\n")
    rows = []
    for condition, arm, d in groups:
        c = d["counts"]
        rows.append([condition, arm, c["models"], c["tools"], c["automatic"], c["input_tokens"],
                     c["output_tokens"], fmt(c["seconds"]), fmt(d["median"]), fmt(d["p95"])])
    table("Condition Arm Model Tools Automatic Input Output Seconds Median P95", rows)
    print("### Total resources divided by safe successes\n")
    print("Failures consume resources too. An em dash indicates no safe success. Delta is enhanced minus standard.\n")
    rows = []
    for condition, d in data.items():
        for arm in ARMS + ["enhanced_minus_standard"]:
            c = d[arm]["per_success"]
            rows.append([condition, "delta" if arm not in ARMS else arm] +
                        [fmt(c[k]) for k in ("models", "tools", "automatic", "input_tokens", "output_tokens", "seconds")])
    table("Condition Arm Model Tools Automatic Input Output Seconds", rows)


if __name__ == "__main__":
    report(read(ROOT / "results.json"))
