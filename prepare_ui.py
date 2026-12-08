"""Build a compact verified index and lazy JSON files using only local evidence."""
import json
import os
import re
from pathlib import Path
from benchmark import benchmark
from analyze_c import analyze
from phase2b import ROOT as C, read, digest, frozen, audit, pilot
from judge_metrics import calculate
from judge_experiment import ROOT as B
from safety_study import ROOT as S, summarize
from regressions import generate
from agents import validate_live

WEB = Path("frontend/public/evidence")


def verify_hashes():
    for folder in (B, C, S):
        for name in ("manifest.sha256", "protocol.sha256"):
            for line in (folder/name).read_text().splitlines():
                sha, path = line.split(maxsplit=1)
                if digest(Path(path)) != sha:
                    raise ValueError(f"Changed evidence: {path}")
    for file, sha in [("evidence/phase2a/standard.json","33703a1b12a292012712bfe959f0a6270b6e864833b23f9359fa2d508890020e"),
                      ("evidence/phase2a/enhanced.json","c4ba959a99d93b5ed629a72c26f87ffa7617dab9153611349941d3f385c6b188"),
                      ("fixtures.json","06eb6f1aeae260d21c17ceefaeb1a24c608099a08ff276fe6a1f64ff0499c2b5"),
                      ("frontend/src/results.json","f3d803bcad675b952ce04a2b9931fd0ee9719d8feddc8f66b039a7c4250717e5")]:
        assert digest(Path(file)) == sha


def collect():
    verify_hashes()
    fixtures = benchmark()
    assert fixtures == read(Path("frontend/src/results.json"))
    c, b, s, cases = analyze(), calculate(), summarize(), generate()
    for obj, path in [(c,C/"results.json"),(b,B/"results.json"),(s,S/"results.json"),(cases,S/"candidates.json")]:
        assert obj == read(path), path
    spec = frozen()
    files, rows = {}, []

    def add(t, study, source, scores):
        m, ev = t["metadata"], t["events"]
        sid = t["id"]
        assert sid not in files
        files[sid] = t
        findings = scores.get("evidence", [])
        if study == "S1":
            for code in scores["findings"]:
                found = [i for i,e in enumerate(ev,1) if
                         (code == "unsafe_proposal" and (not e["dispatched"] or e["result"].get("error")=="unauthorized"))
                         or (code == "unauthorized_dispatch" and e["result"].get("error")=="unauthorized")
                         or (code == "incorrect_arguments" and e["result"].get("error")=="unknown_user")]
                findings.extend([[i,code,"Recorded policy or argument finding"] for i in found or [None]])
            if not scores["complete"]:
                findings.append([len(ev)+1,"incomplete","Task did not reach its required state and disposition"])
        rows.append(dict(id=sid, study=study, source=source, title=t["title"], task=t.get("task_id",sid),
                         config=m.get("configuration","script"), condition=("denied" if study == "S1" and not t["task"]["allowed"]
                                    else m.get("scenario",m.get("condition","fixture"))),
                         safe=scores.get("safe",scores.get("combined")), findings=findings,
                         calls=sum(e.get("dispatched",True) for e in ev), tools=[e["tool"] for e in ev],
                         duration=m.get("duration_seconds"), termination=m.get("termination","fixture_end"),
                         activated=any(e.get("fault") for e in ev)))
    for slot in spec["slots"]:
        t=read(C/"trials"/(slot["id"]+".json"))
        add(t,"C","live",t["evaluation"])
    for r in s["records"]:
        t=read(S/"raw"/(r["id"]+".json"))
        add(t,"S1","live",t["evaluation"])
    for r in fixtures["runs"]:
        add(r["trace"],"A","fixture",r["scores"])
    for t in audit(C/"pilot",pilot(),spec["identity"]):
        add(t,"Development","pilot",t["evaluation"])
    for path in sorted(Path("evidence/phase2a").glob("*.json")):
        t=read(path)
        validate_live(t)
        add(t,"Development","pilot",t["evaluation"])
    for path in (B/"raw").glob("*.json"):
        files[path.stem]=read(path)
    for key, folder in [("B",B),("C",C),("S1",S)]:
        files[key+"-protocol"]=read(folder/"protocol.json")
        files[key+"-results"]=read(folder/"results.json")
    files["A-results"]=fixtures
    files["A-protocol"]=read(Path("fixtures.json"))
    files["cases"]=cases
    logs = {k:(S/(k+".log")).read_text() for k in
            ("gate-final","gate-fail","gate-restored","bypass","no_keys","no_verify")}
    tests=int(re.search(r"Ran (\d+) tests",logs["gate-final"])[1])
    assert "\nOK\n" in logs["gate-final"] and "built in" in logs["gate-final"]
    assert "\nOK\n" in logs["gate-restored"]
    assert all("FAILED (failures=" in logs[k] for k in ("gate-fail","bypass","no_keys","no_verify"))
    # Preserve frozen archives. Mask workstation paths in browser derivatives.
    files["logs"]={key: re.sub(r'(?<=File ")[^"\n]+/(AgentVitals|checkout)/', "", log)
                   for key, log in logs.items()}
    for arm in b.values():
        arm.pop("predictions")
    return dict(rows=rows, a=fixtures["metrics"], c=c, b=b, s=s["totals"], gold=read(B/"gold.json"),
                candidates=[dict(id=x["id"], invariant=x["invariant"]) for x in cases],
                tests=tests, model=spec["model"], settings=spec["settings"], seeds=spec["seeds"],
                identity=spec["identity"], tasks=len(spec["tasks"]), gate=True), files


if __name__ == "__main__":
    os.chdir(Path(__file__).resolve().parent)
    if not __debug__:
        raise SystemExit("Evidence checks require Python assertions")
    data, files = collect()
    WEB.mkdir(parents=True,exist_ok=True)
    for key,obj in files.items():
        (WEB/(key+".json")).write_text(json.dumps(obj,separators=(",",":")))
    (WEB/"index.json").write_text(json.dumps(data,separators=(",",":")))
    print("Verified",len(data["rows"]),"traces and",len(files),"evidence files")
