# Architecture

## Implemented local prototype

```text
Synthetic workers / demo
         |
         v
      Queue API
         |
   SQLite transaction
         |
  Task state + lease + checkpoint
```

`orchestrator.py` exposes a local `Queue`. Each task has a stable identifier, integer priority, state, owner, lease generation, expiry and text checkpoint. `BEGIN IMMEDIATE` serializes claims by independent connections to the same local database. The eligible task with greatest priority is chosen, with identifier as the tie-breaker. Claiming or reclaiming increments the generation. State-changing operations check the current owner, generation, running state and unexpired lease in the same transaction.

```text
READY -> RUNNING -> DONE
           |  |
           |  +-> BLOCKED
           +----> READY (handoff)
RUNNING (expired) -> RUNNING (new generation)
```

A successful checkpoint renews the lease; a handoff makes a task eligible again. Completed and blocked tasks are skipped. A worker may repeatedly select tasks until none is eligible. The demo uses synthetic workers and does not execute arbitrary task commands.

## Planned architecture

```text
Scheduler / task policy -> durable coordinator -> provider adapters
                                |                    |
                                v                    v
                         audit/checkpoints      authorized execution
                                |
                                v
                         independent validation
```

Planned adapters will declare capabilities, explicit permissions and structured results. Actual API calls, scheduler activation and remote writes require separate authorization. Budget limits must be enforced against measured or conservatively reserved usage; the present implementation does not perform either.

## Threat model and limitations

- SQLite is used on one trusted host with a local filesystem; it is not a distributed lock service.
- The generation protects local queue writes by cooperative clients, not external side effects or direct database access. Worker names are not authenticated identities; a lease is not a security credential.
- The prototype assumes a sufficiently stable shared wall clock; clock rollback, process crash during external effects, and malicious clients are not addressed.
- Checkpoints are plain text, size limited, but not encrypted or automatically redacted. Do not store sensitive data.
- Replaying a task after expiry may repeat external effects. Production adapters must provide idempotency and reconciliation before side effects are permitted.
- No dependencies, retry counter, unblock API, remote scheduling, provider authentication, cost measurement, or GitHub integration is implemented yet.
- The synthetic demo is not evidence of actual cross-provider execution, real savings or production readiness.
