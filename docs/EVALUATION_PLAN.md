# Evaluation specification v0.1

Fixed before the first benchmark run on December 12, 2026. This is a small decision-science experiment, not the eventual enterprise platform.

## Decision

A hypothetical AI subscription provider can offer adoption support to at most 20% of accounts. Each offer costs $150. Select accounts to maximize incremental 90-day contribution margin after that cost. All currency values and behavioral relationships are invented; none are calibrated to a real business.

## Data-generating process

Each independent world has 6,000 development accounts and 5,000 evaluation accounts by default. Accounts have a size band (0–2), an adoption-friction flag and pre-intervention spend. Monthly spend is lognormal with log mean 6 + 0.6 × size and standard deviation 0.35. Friction is Bernoulli(0.5). Untreated 90-day contribution margin is 1.05 × spend + Normal(0, 300).

Base gross treatment effect is (220 + 80 × size) × friction − 80 × (1 − friction) + Normal(0, 40). Negative effects and negative net values are possible. Development always uses the base process. Evaluation scenarios are base, null (effect zero), drift (reverse the friction relationship) and noncompliance (base effect multiplied by independent Bernoulli(0.6) uptake). Cost is per offer even when no uptake occurs. Null is a policy failure/false-positive check; drift is an explicit distribution-shift stress test.

Support assignment is Bernoulli(0.5), independent of all features and potential outcomes. The observed outcome is Y(0) + assignment × effect. No interference, repeated-account observations, temporal covariates or censoring are modeled. New account samples and random streams separate development from evaluation. This is an account-level snapshot, not a time-series deployment simulation.

## Learning and baselines

Use six prespecified size × friction strata. Estimate treated-minus-control gross outcome differences within each stratum, shrunk toward the global difference using fixed weight n_cell / (n_cell + 50). No hyperparameter selection. Rank evaluation accounts by predicted gross effect minus cost, filling up to the budget only where predicted net effect is positive. Break ties with a seeded random stream independent of outcomes.

Comparators: no support; random allocation; highest pre-intervention spend; an oracle choosing positive true net effects (an unattainable upper bound). Random and highest-spend spend their full capacity; learned and oracle policies may spend less. Report actual cost and selection count; compare at the same maximum budget, not falsely at equal realized cost.

## Evaluation and uncertainty

Run 100 independent worlds (development seeds 1000–1099, evaluation seeds 100000–100099) per scenario without selecting favorable seeds. Ground-truth incremental net value is sum of selected [Y(1) − Y(0) − cost]. Truth is held in evaluator-only objects, never passed to fit or selection. Report value per eligible account, cost, selection count, regret against the oracle, and paired learned-minus-baseline differences across worlds. A normal 95% Monte Carlo interval is mean ± 1.96 × between-world standard deviation / sqrt(worlds); it quantifies simulation variation, not uncertainty about a real business.

Also estimate the randomized gross intent-to-treat effect with difference in means and a Neyman standard error. Report bias, RMSE and interval coverage against each world's finite-sample average effect. Under null, report the rejection fraction and a Wilson binomial interval. There is no arbitrary pass/fail threshold on simulated significance or a promise that the learned policy wins.

## Acceptance

One command runs the experiment, writes machine-readable results, example synthetic inputs and a human-readable report. Tests cover the budget/cost identities, null truth, oracle bound, reproducibility, separate truth interface, observed-only training and SQL assignment/data reconciliation. Record unfavorable stress-test outcomes and limitations. No LLM, dashboard, causal identification from observational data, external API or production claim is part of this release.
