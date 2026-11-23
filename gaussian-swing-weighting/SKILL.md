---
name: gaussian-swing-weighting
description: Build a weighted score from multiple measured criteria by applying cross-validated Box-Cox transforms, z-scoring transformed values, and deriving weights from standard-deviation tradeoffs. Use for model or option rankings that balance criteria such as quality, speed, cost, or memory. Box-Cox targets approximate normality and does not guarantee Gaussian data.
metadata:
  short-description: Weight criteria by SD tradeoffs
---

# Gaussian swing weighting

Use this skill when a ranking combines several measured criteria and the decision maker can state how much change in one criterion is worth a standard-deviation change in another. The output is a transparent composite score with normalized criteria, fitted transforms, weights, contributions, and a sensitivity view.

## Workflow

1. Define each criterion, its measurement, its direction of preference, and the candidates that form the comparison set. Exclude invalid candidates before fitting transforms or calculating weights.
2. Inspect support and shape. Box-Cox requires positive values. If a criterion includes zero or negative values, use a documented, decision-appropriate positive shift or choose a transform that supports those values. Do not let a fitted shift vary unnoticed across cross-validation folds.
3. Select a Box-Cox lambda using cross-validation when the comparison has enough independent observations to support it. For Gaussianized ranking scores, use held-out Gaussian predictive log-likelihood on the transformed values, including the Box-Cox Jacobian when scoring on the original measurement scale. Fit all data-dependent steps inside each training fold. If the sample is too small, tied, or unstable, report that and use a simpler documented scale instead of presenting the fitted lambda as reliable.
4. Refit the selected lambda on the full eligible comparison set, transform each criterion, then calculate its mean and standard deviation. Convert each candidate's value to a z-score. Reverse the sign of a criterion when lower raw values are preferable.
5. Elicit tradeoffs in the same units as the transformed scores. Ask how many standard deviations of one criterion the decision maker would exchange for one standard deviation of another. For two criteria A and B, if one SD of A is worth r SDs of B, set `weight_A / weight_B = r`, then normalize the weights to sum to one.
6. Calculate each weighted contribution and sum them. Keep unrounded values for ranking, and round only for display.
7. Show the fitted lambda, any shift, z-scores, weights, contributions, and composite score. Recalculate over plausible nearby weights and report when the preferred candidate changes.

## Tradeoff example

If one standard deviation of quality is worth 1.5 standard deviations of speed:

```text
quality_weight / speed_weight = 1.5
quality_weight = 1.5 / (1 + 1.5) = 0.60
speed_weight = 1 / (1 + 1.5) = 0.40
score = 0.60 * quality_z + 0.40 * speed_z
```

This means a one-SD quality gain offsets a 1.5-SD speed loss, holding other criteria fixed. It does not mean quality is 1.5 times as important in every possible range or use case. Re-derive weights when the candidate set or relevant performance range changes materially.

## Interpretation and limits

- Box-Cox can make a distribution more nearly Gaussian. It cannot guarantee normality, especially with few candidates, ties, outliers, or multiple modes.
- The weight expresses preference over the observed criterion swing after scaling. It is not inferred from the distribution, variance, or fitted lambda.
- Z-scores depend on the comparison set. Adding or removing candidates can change the mean, standard deviation, and composite ranking. Preserve a fixed reference set when scores must be compared over time.
- Cross-validation over candidate options is meaningful only when those options reasonably represent repeated observations from a target population. With a small or hand-selected candidate set, label the selected lambda exploratory and include a sensitivity check.
- A Gaussian-shaped score is not required for a weighted sum. Use this method only when transformed SD units are useful for interpreting tradeoffs.
