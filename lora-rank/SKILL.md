---
name: lora-rank-bit-sizing
description: Estimate minimum LoRA rank and decide between LoRA and full fine-tuning using information-theoretic bit sizing (dataset surprise in bits under the base model vs. adapter bit capacity). Use when choosing LoRA rank, avoiding rank sweeps, estimating adapter memory/capacity, or deciding when LoRA is insufficient versus full fine-tuning.
---

# lora-rank-bit-sizing

Estimate minimum LoRA rank and decide whether LoRA or full fine-tuning fits a fine-tuning dataset by measuring both dataset information (in bits) and adapter capacity (in bits).

## When to Use

Use this skill when the user wants to:

* Pick a LoRA rank without running multi-rank hyperparameter sweeps
* Estimate how much new information (in bits) a fine-tuning dataset contains relative to a base LLM
* Size adapter capacity across target ranks and layer counts to cut wasted GPU time and adapter size
* Decide when LoRA capacity is exceeded and full fine-tuning is the better choice

## Steps

1. **Frame the base model as a compressor**: Treat the base LLM as a predictive compressor over target tokens. High base-model prediction loss (cross-entropy) on the dataset means more unlearned bits that the adapter must absorb.
2. **Quantify dataset information in bits**: Convert token cross-entropy or log-loss on the training dataset under the base model into total bits needed (accounting for target memorization depth, such as 95% dataset memorization). If exact loss values are not provided, state assumptions and show how to compute total bits from token count and base-model cross-entropy in nats or bits (`1 nat = 1 / ln(2) bits`).
3. **Estimate adapter capacity in bits**: Calculate adapter parameter count for candidate ranks and layer coverage, then multiply by bit-per-parameter capacity. Use the reference scaling intuition:
   * Low-rank LoRA stores roughly 1.3-1.4 bits per parameter
   * Full-rank updates drop toward roughly 0.48 bits per parameter
   * Spreading LoRA across more layers can yield super-additive capacity gains (for example, rising from roughly 1.5 to 3.3 bits per parameter across 24 layers in reference benchmarks)
   * Account for forgetting trade-offs, as models tend to forget roughly as much as they learn when absorbing new information
4. **Select the minimum rank or recommend full fine-tuning**: Choose the smallest rank and layer spread whose bit capacity covers the required dataset bits without excessive rank overhead. Recommend full fine-tuning when required bits exceed practical LoRA capacity or when rank growth becomes uneconomical.
5. **Note generalization and scale caveats**: Treat reference bit-per-parameter figures as empirical baselines (such as Qwen3.5-0.8B across benchmarks like SWE-bench Django, MATH-500, GSM8K, Tulu 3, and MMMLU) and explicitly flag that larger base models or distinct task distributions may shift exact constants, requiring validation on a small sample.

## Gotchas

* Do not treat bit-per-parameter constants from a single model scale as universal laws across all model sizes or architectures without flagging scale uncertainty.
* Do not pick a high rank by default when spreading moderate rank across more layers or tightening dataset filtering can satisfy the bit budget more cheaply.
* Remember that memorizing more bits under a compressor carries forgetting alongside new capability gains, so align target memorization with task goals rather than blindly maximizing memorization.