# History — `auto-encoder-schema-translation-wot`

## 2026-12-25 — Initial creation (`status: active`, `validation_method: theoretical`)

- **Naming rationale:** `auto-encoder-schema-translation-wot` uses the operator-requested slug rooted in an acronym anchored in `transport` (**W**eak **O**ptimal **T**ransport, `WOT`), while housing the full `WOT → GW → WGW → wIGW_bar` framework.
- **Incumbent check:** Grepped `C:\Users\user\.skills` and `C:\Users\user\.agents\skills` for `gromov|wasserstein|optimal.transport|barycentric|martingale|schema.*translat` — no incumbent found. Existing related skills (`cross-model-conditioning-autoencoder`, `schema-induction`, `bm25-autoencoder`) were left untouched and cross-referenced in `SKILL.md`.
- **Operator feedback folded in:** Explicitly added the *"Why Not Embedding + kNN? (Decision Gate)"* section addressing the operator's observation that the method resembles embedding + kNN (soft barycentric averaging after coupling vs. the 3 structural failures of kNN: incomparable spaces, marginal conservation/hubness, and zero-cost one-to-many mean-preserving spread).

## 2026-12-25 — Promoted `theoretical → benchmark` + executable solver & caveats

- Added `scripts/wigw_bar_bench.py` implementing exact `wIGW_bar^2` + analytical gradient (`4 * (E @ (mu[:, None] * M)) @ Y.T`, verified to `5.384e-09` FD error), unpaired SVD sign-flip init + Frank–Wolfe solver (`ot.emd`), alternating ridge A–B barycentric WOT refinement, and classical `IGW^2` comparison.
- All 4 verification gates passed (`ALL_GATES_PASS`) across 3 mean-preserving spread batteries (`iso_3d_to_5d`, `hier_4d_to_8d`, `nonuniform_3d_to_6d`) and skewed hubness/coverage gate vs greedy kNN (`k=3`).
- Added explicit equations and two applicability-envelope caveats to `SKILL.md`: dense $O(N \times M)$ / $O(N^2)$ scaling limit (~2,000 nodes without prototype clustering) and unbalanced/partial schema caveat (dummy/sink mass needed for unmatched columns).
- Recorded paired `cond_bridge` A/B confirmation in `EVIDENCE.md` (borrowed centered Gram term cut mean collapse sharply and lowered MSE on both video and audio slices).
