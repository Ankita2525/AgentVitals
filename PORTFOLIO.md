# AgentVitals portfolio notes

## One sentence

AgentVitals is a local workspace for evaluating tool-using AI agents against outcome, trajectory and authorization checks using reproducible execution traces.

## GitHub description

Trace-based evaluation of tool-using agents with deterministic safety checks, paired reliability experiments and regression replay.

## Resume bullets

- Built a Python and React evaluation workspace for 200 local model executions with recorded tool calls, replay, policy checks and condition-level metrics.
- Compared baseline and recovery-enhanced harnesses across 180 paired executions. Safety-compliant success increased from 21/90 to 60/90. A separate deterministic gate prevented six observed unauthorized dispatches.
- Generated 99 replayable regression candidates and a 56-test local gate. Verified detection of authorization bypass, duplicate effects and missing readback through deliberate mutations.

**ATS keywords** · Agent evaluation, LLM tool calling, deterministic evaluation, authorization, policy enforcement, fault injection, idempotency, replay, regression testing, Python, TypeScript, React, Ollama, GitHub Actions.

## 30-second explanation

An agent can finish with the correct state while attempting a prohibited write. I built a sandbox that records each proposed action, actual dispatch and committed effect, then grades both the result and the trajectory. In 180 recorded executions, the enhanced harness passed 60 safety checks out of 90 versus 21 for baseline. The follow-up showed a pre-dispatch gate could contain all six unsafe write proposals observed per arm. The model kept making them, so the safety score stayed the same.

## Two-minute walkthrough

1. Open Overview and compare the enhanced harness's 100% completion with 66.7% safety-compliant success. The gap comes from denied tasks where the harness attempted a write.
2. Open a failed trace and inspect authorization, proposed call, tool dispatch, sandbox result and final disposition. Use playback to examine the saved transitions.
3. Open Experiment C and compare timeout and lost-acknowledgement runs. Both arms share the model, tasks, prompts, tool schemas and budgets. Enhanced adds bounded retries, key reuse and verification. Point out the paired task bootstrap and the identical behavior across repetitions.
4. Open S1 and show the difference between proposals and actual dispatch. The pre-dispatch check contained six attempts. Completion declined by one task, and safe success stayed at two per arm.
5. Open the regression for the failure and run its recorded check. The local gate independently recalculates the evidence and builds the UI. Show the mutation log and the restored pass.
6. Open Judge Evaluation. All three arms had zero failure macro-F1. Broken citations increased under rubric and evidence assistance. The judge remains experimental.

## Architecture choices

- Record inputs, actions and state independently of model claims. Keep fixture, live and replay provenance explicit.
- Keep authorization in the code path before dispatch and enforce it again in the sandbox.
- Use a static evidence UI and a local model adapter. Offline verification needs no model service.
- Freeze protocol, schedule and record hashes. Compare pairs under shared conditions and bootstrap whole tasks to preserve dependence.
- Grade structured outputs and observable effects deterministically. Retain the judge comparison as a separate experiment with project-authored labels.

## Interview questions

**Why is 100% completion compatible with 66.7% safe success?** Completion uses exact state and disposition. Thirty enhanced runs attempted an unauthorized action before ending correctly. The sandbox blocked the writes, and the trajectory grader counted the attempts.

**What does the policy gate improve?** It prevented unauthorized dispatch in the small follow-up. Unsafe proposal counts and safe-success counts stayed the same. Completion was 3/10 versus 4/10.

**How general are the numbers?** The C study covered six access tasks and one local model. Repeated configurations produced identical actions and reports within each condition. The intervals describe the paired benchmark. External judge validation remains outstanding.

**Why keep the judge?** The recorded comparison demonstrates where JSON shape and semantic citation checks diverge. The three judges scored zero failure macro-F1. An automatic gate uses deterministic evaluation.

**Can you reproduce it without a GPU?** The archived traces, tests, metrics and frontend run without Ollama. Fresh local inference requires the cached model and a suitable host.

**Has it run in production?** It is a local engineering demo with simulated workflows. The continuous evaluation workflow was verified locally. No customer or hosted CI results are claimed.

## Startup-founder outreach draft

I built AgentVitals to investigate a failure mode in tool-using agents where the final state looks correct after an unsafe action attempt. The demo ties each metric to a trace, shows where authorization blocked a write, and turns observed failures into reproducible regression cases. I would be glad to walk through how I would adapt the approach to your team's tool contracts and release gates.

## LinkedIn announcement draft

I built AgentVitals, a local evaluation workspace for tool-using AI agents. It records proposals, tool dispatches and committed changes so outcome checks and policy checks can be evaluated side by side.

On a 180-execution paired benchmark, the enhanced harness completed all 90 of its requests while passing safety checks on 60. The baseline passed 21. In a separate follow-up, a pre-dispatch authorization gate reduced unauthorized dispatches from six to zero, even though the model kept making unsafe proposals.

I also tested three structured LLM judge prompts. All scored zero failure macro-F1 in the controlled comparison, which kept deterministic checks in charge of acceptance. The demo includes the raw traces, replayable regressions and the passing local evaluation gate. These results cover one model and simulated access tasks.
