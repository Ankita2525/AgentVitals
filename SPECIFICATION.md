# AgentVitals specification

## Goal

Provide a local-first harness for evaluating tool-using agents against a controlled workflow with verifiable state, policy constraints, tool-call traces, replay, and regression cases.

## Initial user

An engineer building or reviewing an agent that changes business records through tools and needs evidence of task completion, correct tool use, and safe side effects.

## MVP boundaries

- One deterministic enterprise-style workflow environment.
- A provider-neutral trace and run record schema.
- Deterministic outcome and trajectory graders.
- Fault injection and recorded replay, clearly distinguished from fresh execution.
- Local result persistence and a browser UI for overview, traces, failures, regressions, and methodology.
- No paid model provider, hosted infrastructure, or gated external dataset required.
- Python 3.11 is the verified local runtime target. Core evaluator can remain standard-library Python. React 19, TypeScript 5.8, and Vite 6 have passed a minimal production build under Node 22.
- A local Python CLI plus static frontend build is sufficient for the first demo. Add a local API or database only if a concrete workflow requires it.

## Evaluation principles

- A final response alone cannot prove a state change succeeded.
- State verification checks requested outcomes independently of the agent's claim.
- Trajectory checks validate action authorization, tool choice, arguments, and mandatory checks while allowing alternative valid paths.
- Every reported score includes its sample count and provenance.
- Empty data is shown as empty, not as a fabricated zero-performance benchmark.

## Acceptance criteria

1. A user can run the deterministic demo locally and inspect the resulting records.
2. A successful alternative trajectory passes when it reaches the required state without policy violations.
3. False success, unauthorized actions, malformed arguments, duplicate writes, and missing checks are independently detectable.
4. Replaying a recorded trace does not label it as a new agent execution.
5. Regression cases can be exported and rerun.
6. UI metrics are calculated from run records and display provenance and sample counts.
7. Local validation commands and known limitations are documented.

## Phase 0 feasibility result

The minimal evaluation path is feasible at zero API cost. The React/TypeScript/Vite stack is compatible after selecting Node 22 explicitly. Ollama is installed but not runnable in this host's current MLX/Metal environment. AgentRx annotations are licensed CC-BY-4.0 but gated on the dataset host. Experiment A can proceed with a carefully frozen deterministic fixture set. Experiment B remains conditional on an accessible independent label set and a genuinely free callable judge. Experiment C is conditional on implementing paired agent variants and fault schedules. See `EXPERIMENTS.md` and `VALIDATION.md` for gates and actual evidence.

## Phase 1 contract • supersedes the ticket feasibility example

Python 3.11 CLI → static JSON → React 19, TypeScript and Vite on Node 22. The old ticket smoke module remains isolated as a historical check. The access implementation reuses its reset, call recording and independent grading pattern. No backend process is required for data access.

- access.v1 records carry id, title, source (fixture/live/replay), metadata, task, ordered events and Boolean completion claim. A.v1 metadata identifies resource and script. The task supplies user, operation, allowed decision and sorted initial and expected memberships.
- Each event records tool, arguments, result, before/after membership, committed effect and optional fault. Write identity uses user, operation and idempotency key. Authorization is evaluated independently of the deliberately permissive sandbox. A new key produces another audit effect. Malformed responses obscure the result, lost acknowledgements follow commit, timeout and rate limiting prevent execution.
- Import validates sandbox transitions by reconstruction in memory. Replay grades the recorded events without external effects. Only compatible sandbox traces are supported. Evidence uses one-based event positions with the final response at N+1. A generated case expects rejection and its primary failure category. See EXPERIMENTS.md for exact rules.
- The UI reads the saved report at build time. Overview, Trace Explorer, Experiments, Failure Intelligence, Regression Cases and Methodology share that artifact. Recent means reverse suite order. Search and filters scope the table. Rebuild static assets after regeneration. Live metrics are unavailable.
- provider.Provider separates tool and judge calls. Local Ollama succeeded outside the restricted process. This supersedes the earlier runtime limitation for those two smoke prompts only.
