# Initial local test evidence

Python 3.13.5, SQLite 3.46.1.

Executed locally during preparation of the starter package. No external provider or GitHub CI was used.

## Regression tests

Command: `python -m unittest discover -s tests -v`

```text
test_blocked_task_skipped (test_orchestrator.TestQueue.test_blocked_task_skipped) ... ok
test_concurrent_claim (test_orchestrator.TestQueue.test_concurrent_claim) ... ok
test_expiry_and_persistent_checkpoint (test_orchestrator.TestQueue.test_expiry_and_persistent_checkpoint) ... ok
test_handoff_and_stale_owner (test_orchestrator.TestQueue.test_handoff_and_stale_owner) ... ok
test_no_double_finish (test_orchestrator.TestQueue.test_no_double_finish) ... ok
test_priority_and_continuous_selection (test_orchestrator.TestQueue.test_priority_and_continuous_selection) ... ok
test_validation (test_orchestrator.TestQueue.test_validation) ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.310s

OK
```

## Synthetic demonstration

Command: `python demo.py`

```text
('implementation', 'done', 1, 'synthetic completion: implementation', '')
('research', 'done', 2, 'synthetic completion: research', '')
('verification', 'done', 1, 'synthetic completion: verification', '')
```

These results cover the offline prototype only. They do not establish real provider integration, quota recovery, distributed locking, API cost savings, or production readiness.
