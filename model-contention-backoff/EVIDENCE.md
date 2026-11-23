## Evidence Index

| Tier | Source | Claim | Contract section grounded |
|---|---|---|---|
| User specification | User request, 2026-11-22 | Use 21, 34, 54, 89, 144, 233, 377 second intervals; reset after success; successful availability at the 233-second point dispatches the next request immediately. | Wait schedule and dispatch behavior |
| Tier 4 | Local contention workflow, 2026-11-22 | After 21 seconds, direct runner-slot inspection showed both slots idle; a resident model and 15% GPU utilization had not established contention. Work dispatched immediately after the successful readiness check. | Signal discrimination, success reset, and dispatch behavior |
| Tier 2 | [AWS SDK retry behavior](https://docs.aws.amazon.com/sdkref/latest/guide/feature-retry-behavior.html) | A production SDK classifies retryable errors, increases retry delay with exponential backoff, caps delay, and uses jitter; server-directed retry timing is supported. This grounds classified retries, bounded waits, and the multi-client jitter caveat, not the user-selected Fibonacci-like intervals. | Confirm contention, bounded retries, distributed-client caveat |
| Tier 2 | [Google Cloud Storage retry strategy](https://docs.cloud.google.com/storage/docs/retry-strategy) | Production client guidance recommends exponential backoff with jitter for eligible retryable, idempotent requests and warns against immediate retries and retries of non-idempotent operations. | Single-flight/retry safety and backoff rationale |

**Contradictions:** 0 known.
**Promotion status:** active. Tier 2 production retry guidance plus Tier 4 local validation passed the skill-wiki promotion gate on 2026-11-22; the exact intervals and reset rule remain user-specified policy.
