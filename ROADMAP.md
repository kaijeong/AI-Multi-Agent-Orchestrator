# Roadmap

Status reflects this repository's own implementation, not related projects.
Dates and delivery commitments are deliberately unspecified.

| Phase | Scope | Acceptance criteria | Status |
|---|---|---|---|
| 0 | Offline coordinator | Priority order, transaction-safe claim, checkpoint recovery, stale lease rejection, blocked-task skipping | Initial prototype implemented; local tests recorded |
| 1 | Robust task model | Dependencies, bounded retries, explicit error taxonomy, event log, clock rollback handling, crash injection and migration tests | Planned |
| 2 | Provider adapter contract | Mock adapters first; capability discovery, permissions, structured results, timeout and cancellation; no secrets in logs | Planned |
| 3 | Real integrations | Opt-in official provider execution, verified two-way handoff, quota recovery, actual scheduler evidence; no automatic paid fallback | Planned |
| 4 | Safe GitHub coordination | Atomic updates where supported, ownership validation, independently tested conflict handling, documented server enforcement limitations | Planned |
| 5 | Cost and quality evaluation | Reproducible synthetic and authorized workloads; measured latency, token usage, task completion and failure rates; explicit budget controls | Planned |
| 6 | Community release | Cross-platform tests, security review, documented interfaces, contributor feedback and tagged release | Planned |

## Priorities

Implement safety and observable behavior before expanding integrations. Reuse validated open-source libraries only after checking licensing, security and maintenance. Prefer local deterministic tests over unnecessary AI calls. A task is complete only with evidence; blocked tasks should be recorded rather than silently treated as successful.

## Proposed funded research

If API credits are awarded, use them for opt-in public-framework adapter development and controlled evaluation of task routing, independent review, recovery and quality/cost trade-offs. Publish reproducible methodology and non-sensitive results. Credits are not assumed to be available and will not be used for unrelated private applications.
