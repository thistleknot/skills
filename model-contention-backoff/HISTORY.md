## 2026-11-22 — Promoted from staged
**Changed:** Published the verified contention backoff procedure as an active skill and added a bounded-jitter caveat for multiple independent clients.
**Reason:** User requested promotion; official AWS and Google Cloud retry guidance supports classified retries, bounded backoff, jitter, and idempotency, while a verified local session validates the readiness-check and dispatch rules.
**Evidence:** Tier 2 AWS SDK and Google Cloud Storage retry documentation; Tier 4 local contention workflow; see `EVIDENCE.md`.
**Supersedes:** Staged draft at `integrate/staged/model-contention-backoff/`, retained as evidence corpus.
