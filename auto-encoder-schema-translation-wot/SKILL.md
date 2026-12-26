---
name: auto-encoder-schema-translation-wot
description: >
  Translate between unpaired, incomparable, or multi-scale schemas and
  autoencoder latent manifolds using Weak Optimal Transport (WOT), Weak
  Gromov–Wasserstein (WGW), and Barycentric Weak Inner-Product
  Gromov–Wasserstein (wIGW_bar). Use when one source element or prototype must
  map to a distribution of target elements (one-to-many / hierarchical schema
  translation, cross-modal or cross-lingual alignment without paired anchors,
  convex-order martingale gluing, or ridge-regularized A–B min-max solving)
  rather than naive embedding + k-Nearest Neighbors (kNN).
status: active
last_validated: 2026-12-25
supersedes: []
validation_method: benchmark
---

# Autoencoder Schema Translation via Weak Optimal Transport (`WOT` / `WGW`)

## Core Thesis

Translate between unpaired schemas or autoencoder latent spaces of differing
granularity by replacing pointwise alignment with **distributional relational
alignment**: **Optimal Transport (OT)** → **Weak Optimal Transport (WOT)** →
**Gromov–Wasserstein (GW)** → **Weak Gromov–Wasserstein (WGW)** → **Barycentric
Weak Inner-Product Gromov–Wasserstein (`wIGW_bar`)**.

Instead of forcing one source schema node or latent code $x \in \mathcal{X}$ to
match a single target point $y \in \mathcal{Y}$, the coupling $\pi$ maps $x$ to
a conditional target law $\pi_x = \pi(\cdot \mid x)$. Under barycentric weak
inner-product geometry, only the conditional barycenter
$m_\pi(x) = \mathbb{E}_\pi[Y \mid X = x]$ governs the relational distortion, so
refining a coarse source prototype into a cluster of target instances incurs
**zero cost** for mean-preserving spread.

---

## Why Not Embedding + kNN? (Decision Gate)

**Where the intuition holds:** Once a coupling $\pi$ has been computed, the
barycentric projection $m_\pi(x) = \int y\,d\pi_x(y)$ behaves like a soft
**k-Nearest Neighbors (kNN)** weighted average over target vectors.

**Where embedding + kNN structurally fails:**

1. **Incomparable spaces (no cross-space metric):** kNN requires a shared
   coordinate system to evaluate $d(x, y)$. Distinct schemas or separately
   trained autoencoder latents live in incomparable spaces; GW and WGW align
   them purely through internal pairwise relations ($d_{\mathcal{X}}(x, x')$ vs
   $d_{\mathcal{Y}}(y, y')$).
2. **Global marginal conservation (hubness and coverage collapse):** kNN picks
   neighbors greedily per query, causing many source items to collapse onto
   high-centrality target hubs while leaving other target schema nodes unused.
   OT, WOT, and WGW enforce $\pi \in \Pi(\mu, \nu)$, balancing total mass across
   both source and target distributions.
3. **Zero-cost one-to-many mean-preserving spread:** Standard GW penalizes
   splitting mass from one source point $x$ onto two distant target points
   $y_1, y_2$ through the diagonal self-distortion term
   $L(d_{\mathcal{X}}(x, x), d_{\mathcal{Y}}(y_1, y_2)) = L(0, d_{\mathcal{Y}}(y_1, y_2)) > 0$.
   Barycentric WGW and `wIGW_bar` align $\mu$ to an intermediate coarser law
   $\eta \preceq_{\mathrm{cx}} \nu$ (convex order), allowing a prototype to
   spread into a target cluster with zero penalty while preserving pairwise
   inner products between conditional means.

### Method Selection Gate

| Regime | Shared / paired coordinates? | Granularity | Method |
|---|---|---|---|
| Shared space OR paired anchor examples exist | Yes | Any | Use embedding + kNN or `cross-model-conditioning-autoencoder` (**exit — do not invoke this skill**) |
| Shared space, unpaired | Yes (shared space, no pairs) | 1-to-many spread | **WOT** (barycentric OT) |
| Incomparable spaces, unpaired | No | 1-to-1 | Classical / entropic **GW** |
| Incomparable spaces, unpaired | No | 1-to-many / hierarchical / prototype-to-instance | **WGW / `wIGW_bar` (this skill)** |

---

## Mathematical Contract (`WOT` → `GW` → `WGW` → `wIGW_bar`)

### 1. Classical OT vs Weak Optimal Transport (WOT)

Classical Kantorovich OT between $\mu \in \mathcal{P}(\mathcal{X})$ and
$\nu \in \mathcal{P}(\mathcal{Y})$ is linear in the coupling
$\pi \in \Pi(\mu, \nu)$:

$$\mathcal{T}_c(\mu, \nu) = \inf_{\pi \in \Pi(\mu, \nu)} \int_{\mathcal{X} \times \mathcal{Y}} c(x, y)\,d\pi(x, y)$$

WOT (Gozlan et al.) replaces the pointwise cost $c(x, y)$ with a nonlinear cost
functional $C : \mathcal{X} \times \mathcal{P}(\mathcal{Y}) \to \mathbb{R}$
evaluated on the conditional target law $\pi_x = \pi(\cdot \mid x)$:

$$\mathcal{W}_C(\mu, \nu) = \inf_{\pi \in \Pi(\mu, \nu)} \int_{\mathcal{X}} C(x, \pi_x)\,d\mu(x)$$

- **Linear OT special case:** $C(x, p) = \int c(x, y)\,dp(y)$ recovers $\mathcal{T}_c$.
- **Barycentric OT special case:** $C(x, p) = \|x - \int y\,dp(y)\|^2$ penalizes distance from $x$ to the target cloud's center of mass rather than every individual point.
- **Convexity & duality:** When $p \mapsto C(x, p)$ is lower semicontinuous and convex, WOT retains convex structure, admits Kantorovich-type duality, and connects directly to martingale optimal transport and Strassen's theorem.

### 2. Gromov–Wasserstein (GW)

Standard OT and WOT require a cross-space cost, assuming a shared ambient space.
GW removes that requirement by comparing two metric-measure spaces
$(\mathcal{X}, d_{\mathcal{X}}, \mu)$ and $(\mathcal{Y}, d_{\mathcal{Y}}, \nu)$
solely via internal pairwise distances:

$$\mathrm{GW}(\mu, \nu) = \inf_{\pi \in \Pi(\mu, \nu)} \iint_{(\mathcal{X} \times \mathcal{Y})^2} L\big(d_{\mathcal{X}}(x, x'), d_{\mathcal{Y}}(y, y')\big)\,d\pi(x, y)\,d\pi(x', y')$$

- **Trade-off:** Gains invariance to isometries (rotations, translations, arbitrary coordinate bases), but becomes a non-convex quadratic assignment problem that heavily penalizes mass splitting.

### 3. Weak Gromov–Wasserstein (WGW)

WGW replaces the pointwise distortion $L(d_{\mathcal{X}}(x, x'), d_{\mathcal{Y}}(y, y'))$
with a relational cost over the induced conditional laws $(\pi_x, \pi_{x'})$:

$$\mathrm{WGW}(\mu, \nu) = \inf_{\pi \in \Pi(\mu, \nu)} \iint_{\mathcal{X} \times \mathcal{X}} \mathcal{L}\big(d_{\mathcal{X}}(x, x'),\,\pi_x,\,\pi_{x'}\big)\,d\mu(x)\,d\mu(x')$$

| Formulation | Cost Functional $\mathcal{L}(d_{\mathcal{X}}(x, x'), \pi_x, \pi_{x'})$ | Geometric Interpretation |
|---|---|---|
| **Classical GW** | $\iint L\big(d_{\mathcal{X}}(x, x'), d_{\mathcal{Y}}(y, y')\big)\,d\pi_x(y)\,d\pi_{x'}(y')$ | Matches every individual pair $(y, y')$ to $(x, x')$; penalizes mass splitting across distant points. |
| **Barycentric / Mean-Field WGW** | $L\left(d_{\mathcal{X}}(x, x'),\,\iint d_{\mathcal{Y}}(y, y')\,d\pi_x(y)\,d\pi_{x'}(y')\right)$ | Matches $d_{\mathcal{X}}(x, x')$ to the expected distance between target clouds $\pi_x$ and $\pi_{x'}$. |
| **Wasserstein-Lifted WGW** | $L\big(d_{\mathcal{X}}(x, x'),\,W_p(\pi_x, \pi_{x'})\big)$ | Maps each source point to a measure $\pi_x \in \mathcal{P}(\mathcal{Y})$, aligning $d_{\mathcal{X}}$ with the Wasserstein metric on $\mathcal{P}(\mathcal{Y})$. |

### 4. Barycentric Weak Inner-Product GW (`wIGW_bar`, Mroueh `arXiv:2608.25145`)

For **Inner-Product Gromov–Wasserstein (IGW)** relations, the barycentric weak
relaxation depends only on the conditional means $m_\pi(x) = \mathbb{E}_\pi[Y \mid X = x]$
and satisfies the convex-order characterization:

$$\mathrm{wIGW}_{\mathrm{bar}}^2(\mu, \nu) = \inf_{\eta \preceq_{\mathrm{cx}} \nu} \mathrm{IGW}^2(\mu, \eta)$$

- **Convex order ($\eta \preceq_{\mathrm{cx}} \nu$):** $\nu$ is a mean-preserving spread of $\eta$. `wIGW_bar` finds a coarser intermediate target geometry $\eta$ matching $\mu$ that refines into $\nu$ without changing conditional means (zero cost for mean-preserving refinements).
- **Existence & coupling recovery:** Under finite second moments, an optimal intermediate law $\eta$ exists, and an optimal coupling $\pi$ is recovered via **martingale gluing**.
- **Ridge-regularized A–B min-max optimization:** Adding ridge regularization and applying moment duality yields an outer optimization over matrices $(A, B)$ and an inner solve that reduces directly to WOT with a quadratic cost parameterized by $(A, B)$. For finitely supported measures, alternating inner WOT solves with projected outer updates on $(A, B)$ yields a convex–concave reduced objective under a quantitative ridge condition, with an explicit contraction bound even when the inner WOT step is solved inexactly.

### 5. Reference Algorithm & Equations (`scripts/wigw_bar_bench.py`)

For finitely supported centered measures $X \in \mathbb{R}^{n \times d_x}$ ($\mu \in \Delta_n$) and $Y \in \mathbb{R}^{m \times d_y}$ ($\nu \in \Delta_m$), define conditional barycenters $M_\pi = \mathrm{diag}(\mu)^{-1} \pi Y$ and Gram residual $E = M_\pi M_\pi^\top - X X^\top$:

$$F(\pi) = \sum_{i, i'} \mu_i \mu_{i'} E_{ii'}^2, \qquad \nabla_\pi F(\pi) = 4\, E\, (\mathrm{diag}(\mu) M_\pi)\, Y^\top = 4\, (M_\pi M_\pi^\top - X X^\top)(\pi Y) Y^\top$$

(verified against finite differences to `max_err = 5.384e-09`).

- **Frank–Wolfe LMO (strict marginal preservation):** Initialize from weighted SVD sign-flips (zero paired anchors), solve $\pi_{\text{lmo}} = \arg\min_{\tilde\pi \in \Pi(\mu, \nu)} \langle \nabla_\pi F(\pi), \tilde\pi \rangle$ via `ot.emd(mu, nu, grad)`, and update $\pi \leftarrow (1 - \alpha)\pi + \alpha \pi_{\text{lmo}}$ with exact 1D line search $\alpha \in [0, 1]$. Every iterate satisfies $\|\pi \mathbf{1} - \mu\|_1 = 0$ and $\|\pi^\top \mathbf{1} - \nu\|_1 = 0$.
- **Alternating ridge A–B barycentric WOT refinement:** For $J(\pi, A) = \sum_i \mu_i \|A x_i - m_\pi(x_i)\|^2 + \lambda \|A\|_F^2$, alternate the closed-form ridge update $A = (M_\pi^\top D_\mu X)(X^\top D_\mu X + \lambda I)^{-1}$ with inner Frank–Wolfe steps using $\nabla_\pi J_A(\pi) = 2 (M_\pi - X A^\top) Y^\top$ and exact quadratic step size.
- **Note on paired settings:** When paired anchors $(x_i, y_i)$ exist (such as `cond_bridge`), do **not** run unpaired `wIGW_bar`; borrow only its centered relational Gram-matrix term $\|\tilde{\hat{Y}}\tilde{\hat{Y}}^\top - \tilde{Y}\tilde{Y}^\top\|_F^2$ as a minibatch loss inside supervised training.

---

## Execution Protocol (Schema & Autoencoder Translation Loop)

1. **Run the Method Selection Gate.** If a shared embedding space or paired
   anchors already exist, exit early to embedding + kNN or
   `cross-model-conditioning-autoencoder`.
2. **Prepare source and target measures.** Encode schema nodes or documents
   (e.g., via frozen autoencoder latents); center and scale representations;
   verify finite second moments; assign empirical marginal weights
   $\mu, \nu$ (uniform unless frequency/importance weights apply).
3. **Solve ridge-regularized `wIGW_bar` via A–B min-max.** Alternate between
   the inner quadratic-cost WOT solve (parameterized by $(A, B)$) and projected
   outer updates on $(A, B)$. Monitor ridge stability and objective contraction
   across iterations.
4. **Recover the coupling and barycentric map.** Construct the full coupling
   $\pi$ via martingale gluing, then compute translated representations
   $m_\pi(x) = \mathbb{E}_\pi[Y \mid X = x]$ and, when needed for schema
   mapping, inspect the conditional support $\pi_x$ for one-to-many target
   cluster assignments.
5. **Optional amortization (autoencoder bridge).** Only after coupling gates
   pass, train a lightweight decoder or bridge $f_\theta(x) \approx m_\pi(x)$
   for out-of-sample translation on new source elements.
6. **Run Mandatory Verification Gates:**
   - **Marginal conservation:** $\|\pi \mathbf{1} - \mu\|_1 < \epsilon$ and $\|\pi^\top \mathbf{1} - \nu\|_1 < \epsilon$.
   - **Relational preservation:** Correlation between pairwise source relations $\langle x_i, x_j \rangle$ and translated target relations $\langle m_\pi(x_i), m_\pi(x_j) \rangle$, compared against a random-coupling negative control.
   - **Synthetic mean-preserving refinement control:** Verify $\mathrm{wIGW}_{\mathrm{bar}} \approx 0$ when $\nu$ is constructed as a mean-preserving spread of $\mu$ (while classical GW remains strictly positive).
   - **Hubness comparison:** When comparable coordinates exist, verify target coverage entropy / hubness improves over a greedy kNN baseline.

---

## Applicability Envelope

**Works well when:**
- Translating between unpaired, incomparable schemas or independently trained autoencoder latent manifolds.
- Correspondence is one-to-many or hierarchical (coarse ontology or prototype → fine schema instances, word → phrase/synset group, graph coarsening, single-cell RNA/ATAC prototype-to-cell transfer).
- Target spread around a conditional mean is a harmless refinement rather than an error.

**Fails or degrades when:**
- Paired anchors or a shared embedding space already exist (simpler kNN or `cross-model-conditioning-autoencoder` dominates on cost and accuracy).
- Heavy-tailed distributions violate the finite second-moment assumption.
- The ridge regularization parameter is below the quantitative stability condition, re-introducing non-convexity and stalling contraction.
- The task demands a strict one-to-one bijection where spreading mass across multiple target nodes is an error.
- **Dense $O(N \times M)$ / $O(N^2)$ scaling wall:** Explicit coupling matrices and Gram products are practical up to roughly `50–2,000` schema nodes/prototypes; cluster larger corpora into prototypes before solving.
- **Unbalanced / partial schemas (extra unmatched fields):** Strict marginal conservation ($\pi \mathbf{1} = \mu, \pi^\top \mathbf{1} = \nu$) forces unrelated nodes to absorb mass when schemas have unmatched columns; add dummy/sink mass or unbalanced OT penalties in partial-overlap regimes.

**Environment assumptions:**
- Numerical linear algebra and OT solver libraries (`numpy`, `scipy`, `torch`, or `POT`) operating on finite-sample empirical measures.
- Related skills (not superseded):
  - `cross-model-conditioning-autoencoder` — paired-prompt Perceiver bridge between frozen teacher and student encoders.
  - `schema-induction` — reverse-engineering an unknown schema from instance contrasts before alignment.
  - `bm25-autoencoder` — sparse dual-hash autoencoder retrieval within a single corpus.
