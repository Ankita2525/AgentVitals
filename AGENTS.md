# AgentVitals contributor instructions

## Project rules

- Treat recorded fixtures, replays, and live model executions as distinct provenance classes.
- Derive displayed metrics from persisted run records. Never hard-code benchmark results in the product UI.
- Keep experiments reproducible with versioned task definitions, deterministic seeds, and recorded configuration.
- Prefer deterministic checks for state, policy, arguments, and side effects. Use model judges only where a semantic judgment is needed.
- Do not make paid APIs, credentials, or gated datasets required for the local demo.
- Record limitations and negative results plainly.

## Development

- Keep the reference agent independent of any single agent framework.
- Use standard-library Python where practical and add dependencies only for a clear need.
- Run the checks documented in the README and record actual outputs in `PROGRESS.md`.
