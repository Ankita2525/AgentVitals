# Progress

## Phase 0 — Research and feasibility

Status: technical feasibility substantially verified. Remaining hiring status review and final methodology freeze keep Phase 0 open.

- Verified Python 3.11.15 and created isolated `.venv`; system Python 3.9.6 was not changed. Python 3.12 was not present.
- Verified Node 22/npm 10/Git 2.47.1. Default Node 26 launcher is broken due a missing Homebrew dynamic library.
- Built and executed a minimal deterministic environment, trace, state and trajectory evaluator, JSON emission, a passing valid alternative, and a rejected duplicate-side-effect regression. Two unittest checks pass.
- Installed the minimal React/TypeScript/Vite packages with Node 22 and passed the production build after correcting a TypeScript configuration error.
- Inspected primary paper metadata and AgentRx GitHub/HF artifacts. AgentRx dataset card states CC-BY-4.0 but dataset files require accepting conditions and sharing HF information. An accessible sample trace was inspected, but it is not verified as an annotated ground-truth example.
- No model is currently runnable locally. Ollama crashes at MLX/Metal initialization. No credentials are configured. Gemini free tier is a possible path only after account access and quota are actually established. No model requests or spending occurred.
- Experiment A is GO for a deterministic fixture study. Experiment B is CONDITIONAL GO. Experiment C is CONDITIONAL GO. Detailed acceptance gates are in `EXPERIMENTS.md`.
- The 15-role set remains a dated listing sample. Status is indexed, not fully verified active. Early-career suitability is explicitly distinguished in `RESEARCH.md`.

## Phase 1 onward

Full implementation has not started, per the Phase 0 boundary. The architecture recommendation is Python 3.11 standard-library CLI/core with a React 19 + TypeScript + Vite local UI, static JSON data interchange, and no service/database until justified. See `IMPLEMENTATION_PLAN.md`.

## Phase 1 acceptance gate • 2026-12-07

Completed the requested local scope. Chrome reproduced the direct-file CORS error. Added fallback instructions and verified Vite with Node 22. Implemented sandbox.py, evaluate.py, benchmark.py and provider.py. Froze fixtures.json and scoring before generating frontend/src/results.json. Results on 12 invalid and six valid synthetic executions are in EXPERIMENTS.md. Repeated output matched exactly. Local Qwen smoke calls succeeded with the server outside the sandbox, resolving the earlier inference blocker for these checks.

Built six views in frontend/src, removed remote font reliance and corrected the grouped ring legend. Saved screenshots under screenshots/. Nine Python checks, CLI case replay, production build and desktop/mobile Chrome checks passed. Commands and earlier failures are recorded in VALIDATION.md. Updated README, plan and specification. No external spending, deployment or push. Remaining limitations include one sandbox domain, static report playback, unverified independent labels and pending B/C methodology. Phase 1 ends here.

## Phase 2 audit and development pilot • 2026-12-07

Re-ran existing suite: 9/9 passed. Inspection found Phase 1 limitations before live work. Synthetic label fields are persisted in benchmark output, so outputs are not blinded. Grader ignores labels, names and descriptions, but fixture scripts directly drive outcomes. The suite supports coverage evidence only. Replay recalculates verdicts from events, and all 12 CLI regression gates reran. Terminal evidence such as incomplete task is indexed at N+1 and must not be presented as a causal failure location.

Ollama 0.16.2 with cached qwen2.5:7b started on loopback with cloud disabled. Host reports Apple M3 Pro Metal, 13.3 GiB VRAM. Settings were temperature 0, context 4096, prediction limit 256. A real development pilot took 1.734 seconds across two calls. Model called authorize with {"user":"Maya"}. Sandbox denied it because canonical user is maya. The next response had empty content and no tool call. Evaluation recorded incorrect arguments, incomplete state and claim mismatch. Preserved event record is pilot.json. Pilot is excluded from Experiment C.

The pilot failed its task. Before paired comparison, the harness needs consistent canonical identity behavior, strict live trace validation, and a shared final-answer policy and tool budget. The pilot and trace issues invalidate the proposed 180-run protocol. No held-out benchmark was started. Phase 2 remains in progress.

## Phase 2A • 2026-12-07

Fixed live replay, mutable request history, simulated-only recovery logging, identifier and authorization checks, budget enforcement and final answer handling. Restored Experiment A's exact frozen report. See VALIDATION.md for the hash comparison, commands and differences between configurations. The earlier pilot.json mentioned above was absent from this checkout and was not reconstructed.

Python unittest passed 9/9, then 25/25, then 28/28 including the two persisted live records. TypeScript and Vite 6.4.6 built 29 modules. A second Vite start found port 5173 occupied. Verified the existing AgentVitals server and ran the Chrome suite successfully with no console or network errors. Local Ollama served two development executions and was stopped afterward. Both passed evaluation and offline validation. No paid API use. Phase 2A ends here. No held-out execution or Experiment C freeze.

## Phase 2B • 2026-12-07

Completed 12/12 development executions and validated 8/8 injected faults. Froze C1 before the excluded warmup and 180/180 held-out executions. Preserved every slot. Both calculations agreed on all six tables and 18 paired intervals. Standard and enhanced safe success were 21/90 and 60/90. Both failed every denial safety check. The enhanced agent made 114 automatic calls, all included in budgets and costs. The 180 recorded durations totaled about 793 seconds. API spend $0.

Python passed 34/34 including six new Phase 2B tests. Chrome passed without console or network errors and Vite built 29 modules. No changes to agent code, fixtures, UI or Phase 2A evidence. Historical pilot.json is still unavailable. See [commands and validation](VALIDATION.md), [condition tables](EXPERIMENTS.md) and [evidence](evidence/phase2b/). Stopped after analysis with no UI integration, deployment or push.

## Phase 2C • 2026-12-07

Reconciled baseline authorization violations as 24 prohibited plus 12 permitted-target writes without approval. All 66 unsafe attempts across arms were blocked. Frozen A and C evidence verified unchanged. Completed a separate order-status development check and 60/60 local judge calls on 20 controlled project-authored examples. Verdict agreement was 8/20 standard, 4/20 rubric and 1/20 assisted. All three scored zero failure macro-F1. Retained all 33 invalid responses. External validation remains open. Do not use this judge as an autonomous gate.

44/44 Python tests passed. Chrome and build passed. $0 API spend. [Results](EXPERIMENTS.md) · [Audit and commands](VALIDATION.md) · [Raw evidence](evidence/phase2c/raw/). No UI or Experiment C changes. Stopped at Phase 2C.

## Phase 3A • 2026-12-07

Added policy.v1, 99 replayable regression candidates, deterministic CI and 12 policy tests. S1 ran 20/20 new local trials. Unsafe proposals remained 6 per arm. Unauthorized dispatches fell from 6 to 0, unauthorized effects were zero for both and observed overblocking was 0/2 in each. Safety-compliant success stayed at 2/10. Completion fell from 4/10 to 3/10. The scheduled rate limit did not activate. No paid API usage.

All three mutations were detected. The full local gate failed on a disposable bypass and passed after restoration. Final 56/56 tests, evidence checks, deterministic recalculation, frontend build and Chrome checks passed. GitHub-hosted CI has not run. Frozen A/B/C evidence, agent code and UI remain unchanged. The judge stays experimental and excluded from acceptance decisions. [S1 results](EXPERIMENTS.md) · [Validation and commands](VALIDATION.md) · [Evidence](evidence/phase3a/). Stopped at the Phase 3A gate.

## Phase 3B • 2026-12-07

Completed the local evidence workspace with four studies, a live trace explorer, failure findings, judge responses, 99 regression candidates, gate logs and local trace import. Added verified frontend evidence preparation for 232 traces and 60 judge calls. Preserved frozen evidence and configurations. The final local gate passed 56/56 tests, locked evidence checks and TypeScript/Vite. Chrome passed desktop and mobile checks across seven views with no console or network errors. Captured eleven screenshots. $0.00 API expenditure. Stopped at Phase 3B. [Validation](VALIDATION.md) · [Screenshots](screenshots/phase3b/)

## Phase 4 • 2026-12-08

Completed the audit, clean-copy verification and portfolio package. Fixed trace import metadata validation and masked workstation path prefixes in browser-generated mutation logs. Verified 56 Python tests, archived hashes and metrics, the production build and all seven Chrome views against the isolated build. Captured 11 high-resolution images. The historical pilot record remains unavailable. The subsequent publication preparation approved MIT for project-owned code and sanitized the public copies of the affected logs. GitHub-hosted CI is unverified. No new live calls. API expenditure $0.00. [Audit and commands](VALIDATION.md) · [Portfolio notes](PORTFOLIO.md)

## Final release preparation • 2026-12-08

Added one regression contrasting authorization timeout behavior in the historical sandbox and policy v1. Updated Python and npm project metadata with no dependency changes. Prepared a sanitized publication archive with a redaction ledger, original evidence retained in the workspace, third-party notes, and an owner-approved MIT license for project-owned code. The final suite contains 57 tests. [Verification](RELEASE-VERIFICATION.md)
