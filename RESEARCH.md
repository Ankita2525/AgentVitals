# Phase 0 research and feasibility

Research checked 2026-12-07. Web search results can be stale. Job listings are volatile and should be reopened before relying on their status. This pass verifies 15 distinct currently indexed role listings/pages. It does not claim a complete job-market survey, and some roles are senior or recently indexed rather than confirmed active on the employer's application page.

## Primary research and infrastructure sources

| Source | Verified details | Relevance and limitation |
|---|---|---|
| Yao, Shinn, Razavi, and Narasimhan, *τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains*, arXiv:2406.12045, submitted 2024-06-17 | Paper compares database state with annotated goal state and defines pass^k. The abstract reports its own model/task results. [Paper](https://arxiv.org/abs/2406.12045) | Supports repeated-run reliability and stateful task evaluation. No τ-bench dataset was downloaded for this prototype. |
| Anthropic, *Demystifying evals for AI agents*, research article, 2025 | Discusses task-specific agent evals and distinguishes pass@k from pass^k. [Article](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) | Supports measuring both capability and consistency. It is practitioner guidance, not an independent benchmark result. |
| Barke et al., *AgentRx: Diagnosing AI Agent Failures from Execution Trajectories*, arXiv:2602.02475, submitted 2026-02-02, v2 2026-08-31, accepted to EMNLP Findings 2026 per arXiv comments | The current paper describes 170 manually annotated trajectories across 11 settings and a 10-category taxonomy. The public GitHub repository is MIT licensed. The Hugging Face dataset card identifies CC-BY-4.0 and describes `trajectory_id`, `failure_summary`, `failures[]`, `root_cause`, `root_cause_failure_id`, and `num_failures`. [Paper](https://arxiv.org/abs/2602.02475) [Repository](https://github.com/microsoft/AgentRx) [Dataset card](https://huggingface.co/datasets/microsoft/AgentRx) | Dataset files are gated behind accepting HF conditions and sharing HF account information. The GitHub repo lists ground-truth files and example trajectories, but its web file view did not expose the actual trace record in this run. Do not claim row-level inspection. Could be revisited through the public GitHub sample files if fetch is feasible. |
| Gupta, *ReliabilityBench: Evaluating LLM Agent Reliability Under Production-Like Stress Conditions*, arXiv:2601.06112, submitted 2026-01-03 | arXiv metadata and abstract describe repeated execution, semantically equivalent perturbation, and controlled tool/API failures, and state the paper's own 1,280-episode study. [Paper](https://arxiv.org/abs/2601.06112) | No original repository or dataset identified in this verification pass. Treat the described results as paper-reported and do not rely on it for reproducible inputs. |
| LangChain AgentEvals | Framework provides trajectory evaluation including exact and LLM-based trajectory evaluators. [Documentation](https://docs.langchain.com/oss/python/langchain/test) | Supports trajectory-level comparison. Keep AgentVitals framework-agnostic and avoid treating exact sequence match as the only valid path. |
| Braintrust | Current product/docs describe evaluation, datasets, experiments, and tracing. [Docs](https://www.braintrust.dev/docs) | Product precedent for linked traces and experiments. Hosted service is not an MVP dependency. |
| Arize Phoenix | Open-source observability/evaluation project built around OpenTelemetry and OpenInference instrumentation. [Repository](https://github.com/Arize-ai/phoenix) | Supports standard trace interoperability. Avoid a Phoenix dependency unless integration is needed. |
| OpenInference | OpenTelemetry semantic conventions and instrumentation for AI applications. [Repository](https://github.com/Arize-ai/openinference) | Potential export/import format; start with a small internal schema and map later. |

### Source caveats

AgentRx metadata corrected from the original search notes after opening the paper and dataset card. Its dataset license is CC-BY-4.0, but access requires accepting HF conditions and sharing account information. The public repository's code license is MIT and does not replace the dataset license. An officially distributed sample trace was inspected in the GitHub UI, but it is not identified as an independently annotated benchmark record. ReliabilityBench's paper is verifiable but a redistributable dataset artifact was not located. No external dataset is an MVP dependency. No model API was called.

## Job listing sample

The 15 listings are a dated search sample from 2026-12-07, not proof that 15 suitable jobs are open. Status grouping from accessible sources: directly accessible employer ATS pages were indexed for Labhouse, Reindeer, Pronoia, Guild.ai, Plato/Hexa, BoWatt, True Talent, and Doctolib. YC company-job pages were accessible for Eloquent AI, Lemma, Wayline, Automat, Artisan, Nucleo, and Retell. These pages returned job descriptions, but this research pass did not submit applications or verify that each listing is still accepting candidates. No listing was affirmatively identified as closed. Treat all 15 as indexed, with active status unconfirmed. Several are senior/staff roles and should not be represented as early-career matches. More accessible listings with explicit new-grad eligibility include Lemma and Nucleo. This is not a complete status audit.

| Role | Organization | Requirements observed in listing | Source |
|---|---|---|---|
| AI Engineer, Agent | Eloquent AI (YC) | Agents for financial workflows, platform engineering, policies, testing cases, action logs | [YC jobs](https://www.ycombinator.com/companies/eloquent-ai/jobs) |
| AI/ML Engineer | Lemma (YC) | Detect tool-call errors, lost context, loops, production monitoring | [YC listing](https://www.ycombinator.com/companies/uselemma/jobs/vyHNWKs-ai-ml-engineer) |
| AI Engineer | Wayline (YC) | Python/full stack, agents, tool integrations and permissions, evals, monitoring, latency/cost | [YC listing](https://www.ycombinator.com/companies/wayline/jobs/E8Covrm-ai-engineer) |
| Applied AI Engineer | Automat (YC) | Python, TypeScript, LLM APIs, full-stack product, rapid prototyping | [YC listing](https://www.ycombinator.com/companies/automat/jobs/JyD9j1f-applied-ai-engineer) |
| Staff AI Engineer, Agent Architecture & Behavior | Artisan (YC) | Agent behavior, coordination, execution, evaluation | [YC jobs](https://www.ycombinator.com/companies/artisan/jobs) |
| AI Engineer - Agents | Labhouse | Orchestration, tool use, context management, evaluation, human-in-loop controls | [Ashby](https://jobs.ashbyhq.com/labhouse/dc17de96-b02c-423a-80e1-68604f5aacd4/) |
| AI Engineer | Reindeer | Enterprise workflow agents, document processing, data extraction | [Ashby](https://jobs.ashbyhq.com/reindeer-ai/091d4a1b-9d84-4038-a7b1-f376af854023) |
| AI Engineer, Agents and Evaluation | Pronoia Energy | Orchestration, verification gates, evaluation harness, local open-weight serving | [Ashby](https://jobs.ashbyhq.com/pronoia/9c968709-3652-46a8-a3b7-262a51e079df) |
| AI Engineer, Production Agents | Guild.ai | Python, TypeScript, tool use, APIs, reliability, observability, evaluation | [Ashby](https://jobs.ashbyhq.com/guild/c4182f04-28e4-4acf-a505-75730cd0feb1) |
| Founding AI Engineer, Plato | Hexa | Production workflows, outcome evaluation, tests and iteration | [Ashby](https://jobs.ashbyhq.com/hexa/2a1651cd-820c-45f4-a1ac-4e9a72aa7366) |
| Applied AI Engineer | BoWatt | Python, LLM integrations, agent workflows, production deployment, data hygiene | [Ashby](https://jobs.ashbyhq.com/bowatt/e6a64c99-477b-40a7-bd84-1f0c5cde942b/) |
| AI Engineer | Nucleo (YC) | Python, TypeScript, ML, platform engineering, evaluation runs | [YC listing](https://www.ycombinator.com/companies/nucleo/jobs/SqQtFek-ai-engineer) |
| Full-Stack Engineer, Agent Evaluation & Reliability | True Talent Solutions Partners | Evaluation datasets and runs, agent traces, production integrations, reliability, full-stack ownership | [Ashby](https://jobs.ashbyhq.com/true-talent-solutions-partners/782e807e-e209-4188-81dd-70e72e1334b7) |
| Staff AI Engineer, Agent Evaluation Platform | Doctolib | Production evaluation APIs, deterministic and judge-based evals, simulation, quality gates | [Ashby](https://jobs.ashbyhq.com/doctolib/75d2e4d3-4ddc-40e1-9e6c-b5cc499e27a1/) |
| Applied AI Engineer, Customer Facing | Retell AI (YC) | Production agent workflows, customer-facing applied AI engineering | [YC listing](https://www.ycombinator.com/companies/retell-ai/jobs/zDGmmKB-applied-ai-engineer-customer-facing) |

Recurring requirements include Python, full-stack TypeScript, tool and API integrations, production reliability, evaluation, tracing/monitoring, workflow context, and taking features from design through operating/customer feedback. The MVP maps these to a provider-neutral trace, deterministic state and policy checks, replay, and regression export. This is a qualitative feature mapping. Senior/staff roles are context for platform direction, not evidence of entry-level demand.

## Feasibility and experiment gates

| Work | Initial decision | Rationale / gate |
|---|---|---|
| Deterministic controlled workflow and Experiment A fixtures | Go | No paid model or external dataset required. Tests can have explicit expected state and action records. |
| Repeated-trial reliability and injected faults (Experiment C) | Go for deterministic harness feasibility; defer agent comparison | Measure only after the baseline and enhanced agents, paired fault schedules, and scoring are frozen. Report fixture execution separately from model executions. |
| External AgentRx validation | Conditional | Dataset card gives schema and CC-BY-4.0; dataset host requires accepting access terms and sharing HF account information. Public repo sample trace is viewable. No labeled record row was inspected. |
| External ReliabilityBench validation | Defer | Paper is accessible. No repository or redistributable dataset was identified in this bounded pass. |
| LLM judge comparison (Experiment B) | Conditional | Ollama local execution fails on host. Gemini advertises free API use for some models but no credentials/quota are available. Provider docs confirm tool calling and schema outputs, which have not been smoke-tested in this account. |
| Browser UI | Go | Node 22/npm 10 dependency install and Vite production build passed. Python 3.11 used for core smoke test. |

## Runtime feasibility observed

- Workspace was empty apart from `.git` at start.
- Python 3.9.6 system runtime and Python 3.11.15 at `/opt/homebrew/opt/python@3.11/bin/python3.11` are installed. No Python 3.12 path was found. Python 3.11 satisfies the declared prototype constraint and a repository `.venv` was created without changing system Python.
- Node v22.23.5 and npm 10.9.9 are available at `/opt/homebrew/opt/node@22/bin`. The default Homebrew `node` symlink targets v26.11.1, which cannot launch due to missing `simdjson.34.dylib`.
- Git 2.47.1 is installed. Ollama 0.16.2 is installed but crashes at initialization in this environment while initializing MLX/Metal, before reporting a model list. `ollama list` is therefore unverified. No model credential environment variable names were present. Secret values were not inspected or printed.
- No dependencies, dataset, model weights, API credentials, or existing tests were present in the repository.
- A minimal Python 3.11 deterministic tool/use evaluator ran successfully, with 2 unittest checks. A legitimate atomic-close path passed. A deliberately invalid duplicate-close path was rejected with missing-note and duplicate-side-effect policy errors. The command emitted structured JSON for both fixture runs.
- A React 19, TypeScript 5.8, Vite 6 frontend shell was authored. Node 22 npm install succeeded and the production build passed.
- Gemini's official pricing page currently advertises free access for certain model tiers, with quotas and data-use terms. No account credentials or quota were verified. Official Gemini and Ollama docs support tool calls and JSON schema outputs, but no actual model call was possible here.
- Actual expenditure: $0. No cloud/API model calls. Frontend dependencies were installed locally.

## Remaining Phase 0 work

- A model smoke test requires a working local model runtime/model or user-configured free API key with verified quota. No paid route is approved.
- A judge comparison needs accessible independently labeled held-out records. AgentRx labels require accepting the dataset host conditions or obtaining them from an official public repository artifact.
- Experiment definitions and measurable acceptance criteria have been drafted in `EXPERIMENTS.md`; preregistration of the final task set and thresholds is still required before final benchmark execution.
