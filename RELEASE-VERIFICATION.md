# Publication verification · 2026-12-08

**Engineering verification passed. MIT applies to project-owned code.**

The new deterministic authorization regression reproduced the historical grant after a second authorization request timed out. The historical evaluator accepted the committed and verified grant. Policy v1 cleared the old approval before the request and blocked the attempted write before dispatch. The original implementations and experiment records remain intact.

| Check | Source workspace | Sanitized publication copy |
|---|---|---|
| Complete Python test suite | 57/57 passed | 57/57 passed |
| Evidence checks | 567 manifest entries verified | 568 manifest entries verified |
| A fixture/report and Phase 2A smoke hashes | Passed | Passed |
| Offline metric recalculation and 99 regression candidates | Passed | Passed |
| Frontend evidence preparation | 232 traces and 302 evidence files | 232 traces and 302 evidence files |
| TypeScript and Vite production build | Passed | Passed |

The separate [redaction ledger](PUBLICATION-REDACTIONS.md) records four sanitized logs and the original and publication hashes. The workspace keeps all original bytes. The publication manifest updates three entries and adds the sanitized failing-gate log. The package uses an explicit source-and-evidence allowlist. Pattern checks cover recognizable credentials, workstation account paths and transient checkout paths. The ZIP excludes real environment files, installed dependencies, model weights, generated evidence, build output, Git data and prior archives.

The Python package is `agentvitals` and the frontend package is `agentvitals-ui`. Runtime constraints and dependency versions stayed the same. The npm lockfile differs from the previous review package only in its two project name fields. A fresh venv and a clean cache-backed npm install verified the publication copy.

Run from the extracted archive with Python 3.11 and Node 22:

```sh
python3.11 -m venv .venv
. .venv/bin/activate
npm --prefix frontend ci
bash ci.sh
```

For the clean-copy verification, the npm install used `npm --prefix frontend ci --offline --no-fund --no-audit`. The gate ran the full Python suite, verified the published evidence, recalculated the archived metrics, generated browser data and built the frontend. The [initial public GitHub Actions run](https://github.com/Ankita2525/AgentVitals/actions/runs/48024567059) passed the complete gate on Ubuntu, including 57 Python tests. Chrome also verified the public README and decoded the overview screenshot in a signed-out session. No model calls, paid API charges, push or deployment occurred.

The [MIT license](LICENSE) was approved for project-owned code. [Third-party notes](THIRD-PARTY.md) document license findings and packaging scope.
