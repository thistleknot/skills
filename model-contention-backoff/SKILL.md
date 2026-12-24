---
name: model-contention-backoff
description: >
  Coordinate retries and mutual exclusion against a contended local or shared model
  service using a fail-closed semaphore and a Fibonacci/phi-based wait schedule
  (21, 34, 54, 89, 144, 233, 377s), immediate dispatch after availability, and a
  bounded retry window. Triggers on explicit busy/queue-full signals or verified
  competing work; excludes slow or hung generations without contention evidence.
metadata:
  status: active
  last_validated: 2026-11-22
  validation_method: session
---

# Model Contention Backoff

## Context

A shared model server or compute device may be occupied by another request. Repeated immediate submissions add load and can create duplicate work, while model residency alone does not prove contention. Use observable busy/queue evidence, wait between readiness checks, and dispatch queued work as soon as capacity is confirmed.

## Steps

1. **Confirm contention.** Use an explicit server busy/queue-full response, active request/queue state, or direct evidence of competing work. A loaded model, GPU utilization by itself, or a slow response does not establish contention. If the request is merely slow or silent, use the timeout/hang procedure instead.
2. **Acquire a fail-closed semaphore (single-flight mutual exclusion).** Before dispatching to a shared local GPU/model server (e.g., Ollama, local HF cross-encoder), acquire a cross-process lock/semaphore (with PID + start-time/heartbeat metadata) so concurrent sessions or subagents do not stampede VRAM/CPU. Never resubmit a generation while its prior request may still be running. A semaphore timeout **fails closed** (aborts the wait; it never grants permission to start). If no semaphore is held and the server exposes a safe readiness/status probe, poll that; otherwise retry only after a definitive retryable contention response and only when the request is safe to retry.
3. **Wait using the phi-based / Fibonacci schedule (`21, 34, 54, 89, 144, 233, 377`s).** For consecutive confirmed contention observations (occupied semaphore or busy/queue-full response), use delays of 21, 34, 54, 89, 144, 233, then 377 seconds (approx. $\phi \approx 1.618\times$ scaling); cap subsequent delays at 377 seconds. Respect a server-provided longer `Retry-After` only when the caller's total wait budget permits it.
   For multiple independent clients polling the same service, add bounded jitter or use the service's built-in retry policy to avoid synchronized retry bursts. Keep a single operator-managed queue on the specified deterministic schedule.
4. **Dispatch on success.** If capacity is confirmed after any delay, immediately dispatch the queued request. Reset the contention cursor to 21 seconds for a later contention episode. Specifically, a successful availability check after the 233-second interval means the next queued request is immediate; do not wait 377 seconds first. If the 233-second check still reports contention, the next delay is 377 seconds.
5. **Bound the episode.** Stop when the caller's time budget expires; do not silently extend it. For a 15-minute budget, clip the final delay to the remaining time and report that contention persisted at the deadline. Preserve the next interval cursor if the same episode is deliberately resumed; reset only after a confirmed successful dispatch or when starting a new independent episode.
6. **Record the result.** Report the contention signal, checks and delays used, whether a request was dispatched, and the remaining blocker. Do not claim contention cleared based only on a model being resident or an idle-looking dashboard.

## Example

Confirmed busy at t=0. Check again after 21s. If still busy, check after 34s, then 54s, 89s, 144s, and 233s. If the 233s check is available, submit the queued request immediately and reset the cursor. If it is still busy, use 377s next, subject to the remaining total time budget.

## Dead Ends — Do Not Use

### Treating model residency as a busy signal

A loaded model can be idle. Check active request/queue state or an explicit busy response before starting the contention schedule.

### Reissuing an in-flight generation

A timeout or silence does not prove the original request stopped. Check/cancel its request state before retrying, or use the timeout/hang workflow.

### Immediate retry loops

Repeatedly sending the same request while the server reports capacity pressure can add work to the queue and obscure whether capacity recovered.

## Applicability Envelope

**Works well when:**
- A shared local model server reports busy or has verifiable competing work.
- A bounded readiness check can distinguish busy from available.
- The caller can avoid duplicate in-flight generation requests.

**Fails or degrades when:**
- The only signal is model residency, GPU utilization, latency, or silence.
- The server does not distinguish capacity rejection from accepted work still running.
- The needed wait exceeds the caller's deadline; stop and report instead of extending the budget.

**Environment assumptions:**
- A server readiness endpoint, queue state, or explicit retryable capacity response is available.
- The caller can distinguish accepted in-flight work from a rejected request before retrying.
