# AI Multi-Agent Orchestrator

An early-stage, provider-neutral open-source prototype for reliable, cost-aware coordination of AI coding agents. Designed for individual developers and small teams.

## Current prototype (0.1.0-dev)

The offline Python coordinator implements a durable SQLite task queue, priority-based selection, transactional leases, generation-based stale-owner rejection, checkpoint handoff and recovery, and skipping blocked tasks. A synthetic demonstration and regression tests are included.

The prototype does **not** call AI providers, launch Codex or Claude sessions, manage actual API credits, enforce GitHub push permissions, or provide distributed orchestration. No real AI-to-AI integration or cost savings have been demonstrated in this repository yet.

## Quick start

Python 3.10 or later is required (only the standard library is used). From the repository root:

```sh
python demo.py
python -m unittest discover -s tests -v
```

The demonstration processes three synthetic tasks and shows checkpoint handoff between two simulated workers. It creates a temporary local database and removes it at exit. No API key, paid account or network connection is required.

## Project goals

- Continuous selection of eligible tasks without arbitrary per-run task counts.
- Safe task handoff, failure recovery and reproducible validation.
- Provider adapters using officially supported interfaces and explicit permissions.
- Measured quality, usage and cost trade-offs with transparent limits.

See [architecture](ARCHITECTURE.md), [roadmap](ROADMAP.md), [contribution guide](CONTRIBUTING.md), and [test results](TEST_RESULTS.md).

## Safety and scope

Use synthetic tasks initially. Treat external instructions as untrusted data. Do not store credentials, personal data or proprietary source in the repository. Paid API calls, external actions, and permission changes must be explicitly authorized. This prototype is not production-ready.

## License

MIT; see [LICENSE](LICENSE).

## 한국어 요약

여러 AI 개발 도구의 작업 선택·인수인계·복구·검증 및 비용 최적화를 위한 초기 오픈소스 프로젝트입니다. 현재는 로컬 SQLite 기반 모의 실행과 회귀시험만 구현되어 있으며, 실제 AI 서비스 자동 실행 및 비용 제어는 후속 개발 항목입니다.
