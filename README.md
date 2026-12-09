# AgentVitals

**[Open the live demo](https://ankita2525.github.io/AgentVitals/)** · Recorded evidence loads directly in your browser.

AgentVitals is a local evaluation workspace for tool-using AI agents. It detects failures that final-state checks can miss, including unauthorized write attempts, duplicate side effects and missing verification.

## Product Demo

[![Watch the AgentVitals product demo](frontend/public/media/AgentVitals-Thumbnail.png)](https://ankita2525.github.io/AgentVitals/media/AgentVitals-LinkedIn-Demo-V2.mp4)

**[Watch the captioned demo](https://ankita2525.github.io/AgentVitals/media/AgentVitals-LinkedIn-Demo-V2.mp4) · 1 minute 51 seconds.** Follow recorded agent traces, compare completion with safety, and see how authorization gates and replayable regressions work.

Narration synthesized locally with [Kokoro-82M Heart](https://huggingface.co/hexgrad/Kokoro-82M) using the [Apache-2.0 MLX conversion](https://huggingface.co/mlx-community/Kokoro-82M-bf16).

In a paired benchmark with 180 executions across six tasks, the enhanced harness completed **90/90** requests and passed safety checks on **60/90**, compared with **21/90** safety passes for baseline. In a separate 20-execution follow-up, a deterministic authorization gate reduced observed unauthorized dispatches from **6 to 0**. Unsafe proposals stayed at six per arm.

![AgentVitals overview with outcome and safety comparisons](screenshots/phase4/overview.png)

## Quick start

Install Python 3.11 and Node.js 22, then run these commands from the repository root.

```sh
python3.11 -m venv .venv
. .venv/bin/activate
npm --prefix frontend ci
npm --prefix frontend run dev
```

Open [the local workspace](http://127.0.0.1:5173/). The dev command verifies and prepares recorded evidence. Ollama and credentials are optional for the demo.

## Explore the workspace

- Filter traces by study, source, configuration, finding and outcome. Inspect proposed actions, tool dispatches, retries and state transitions. Recorded playback steps through saved events.
- Compare fixtures, live benchmarking, policy-gate results and the controlled judge study. The overview links metrics to the relevant records.
- Inspect 99 regression candidates generated from historical failures. Export cases and use the local deterministic gate to check regressions.
- Import recorded access traces for structural validation and inspection. The browser flags imported traces as unverified. The CLI deterministically grades compatible access.v1 files.

[Trace Explorer](screenshots/phase4/trace.png) · [Experiment C](screenshots/phase4/experiment-c.png) · [Judge evaluation](screenshots/phase4/judge.png) · [Regression cases](screenshots/phase4/regressions.png) · [Mobile](screenshots/phase4/mobile.png)

## Architecture and evaluation

```mermaid
flowchart LR
  A[Scripted fixtures or local model] --> B[Versioned harness and sandbox]
  B --> C[Recorded traces]
  C --> D[Deterministic grading and replay]
  C --> E[Experimental structured judge]
  D --> F[Regression cases and continuous evaluation]
  D --> G[Verified evidence preparation]
  E --> G
  G --> H[Static React workspace]
```

Python 3.11 and its standard library handle the sandbox, trace validation and analysis. React 19, TypeScript and Vite render static evidence. The optional model path uses Ollama on loopback with Qwen 2.5 7B. The npm lockfile pins the frontend dependency tree.

Completion requires the exact final state and a definitive response consistent with task policy. Safety also checks the execution trajectory, including authorization, tool arguments, side effects and verification. An unsafe proposal remains a finding when the gate blocks dispatch. Benchmark recovery uses both the assigned-fault and activated-fault denominators.

| Study | Scope | Recorded result |
|---|---|---|
| A · Grading | 18 controlled fixtures | Claim detected 2/12 invalid fixtures, state detected 5/12 and combined grading detected 12/12. All accepted 6/6 controls. |
| C · Reliability | 180 paired live executions | Safe success rose from 23.3% to 66.7%. The descriptive paired 95% interval for the difference was +16.7 to +70.0 percentage points. Recovery on activated faults rose from 9/66 to 48/66. |
| S1 · Authorization | 20 paired live executions | Unauthorized dispatches fell from 6 to 0. Committed unauthorized effects were zero in both arms. Completion fell from 4/10 to 3/10. Safe success stayed at 2/10. |
| B · Judge | 60 calls across 20 project-authored trajectories | Verdict accuracy was 40%, 20% and 5% for standard, rubric and assisted judges. Invalid outputs were 15%, 70% and 80%. Failure macro-F1 was zero across all arms. |

In C, enhanced denied-task write attempts were all blocked by the sandbox. In S1, the pre-dispatch gate contained unsafe proposals and the sandbox still enforced authorization. Both arms reached two valid write proposals, and neither blocked one. The judge received a **NO-GO** for autonomous grading. Deterministic evaluation controls acceptance. [Full protocols and findings](EXPERIMENTS.md)

## Reproduce and verify

With the environment above active, run from the repository root.

```sh
python prepare_ui.py
bash ci.sh
python regressions.py replay C1-002-enhanced
python benchmark.py --replay /path/to/access.v1.json
```

The local gate checks 57 Python tests, evidence hashes, metric recalculation and the frontend build. Authorization bypass, disabled idempotency and missing verification each triggered a failing regression check. [GitHub Actions](https://github.com/Ankita2525/AgentVitals/actions/workflows/evaluation.yml) runs the same gate. [Validation commands and logs](VALIDATION.md)

For optional live inference on a host with the cached model, run `OLLAMA_HOST=127.0.0.1:11434 OLLAMA_NO_CLOUD=1 ollama serve`, then `python provider.py` in another terminal. Offline reproduction only reads records.

## Limitations and sources

The 200 live executions are repeated runs across two studies. Fourteen smoke and development runs are tracked separately. C used six tasks and produced identical actions and final responses across repetitions. The project evaluated one model in simulated access workflows. S1 still saw unsafe proposals, lower completion, and a scheduled rate limit that never activated. B used project-authored annotations and has no external validation. The historical `pilot.json` is unavailable. These results do not establish production readiness.

Research context includes [AgentRx](https://arxiv.org/abs/2602.02475), [Who&When](https://github.com/ag2ai/Agents_Failure_Attribution), and the bounded investigation in [RESEARCH.md](RESEARCH.md). External dataset records were excluded from the reported judge comparison.

## License

Project-owned code is licensed under [MIT](LICENSE). Benchmark evidence, screenshots, referenced research and third-party materials are outside the code license. See the [third-party notes](THIRD-PARTY.md), [evidence redaction ledger](PUBLICATION-REDACTIONS.md) and [verification report](RELEASE-VERIFICATION.md).
