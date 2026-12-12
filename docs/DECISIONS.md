# Design decisions

## A small policy experiment before a platform

The first question is whether response-aware allocation improves decisions under a budget. An API, LLM or dashboard would add interfaces without resolving that question. This release isolates the decision and evaluation; it does not claim the broader planned platform is complete.

## Prespecified strata instead of a complex learner

Six observable cells make effect estimates and failure cases inspectable. Fixed shrinkage reduces noisy cell estimates; it is not tuned on the evaluation worlds. The simulator aligns with this representation in the base case, which advantages the learner. Reversed-friction, null and noncompliance cases expose some limits, but do not exhaust realistic misspecification.

## Intent to treat and cost per offer

The action is an offer, not guaranteed uptake. In the noncompliance scenario, effects occur only for a random subset, while every selected account incurs offer cost. Estimating treatment-on-treated would require a different estimand and assumptions.

## Separate truth, independent evaluation accounts

Potential outcomes are a simulation privilege used only by the evaluator. The learner sees one randomized outcome per development account and only baseline features for evaluation accounts. Selection does not receive observed evaluation outcomes. This is explicit API separation, not a security sandbox; future changes still require review.

## SQLite instead of a data warehouse

An in-memory SQL join validates account grain, experimental assignment and totals without infrastructure. This is deliberately modest: it is not a production warehouse, streaming pipeline or temporal-leakage benchmark.

## What uncertainty means

Monte Carlo intervals describe the mean over the declared synthetic process. They do not quantify model uncertainty in a real market, individual treatment effects or outcomes from a future business launch. Paired differences compare policies within identical generated worlds. Randomized ITT coverage and null rejection are reported separately.

## Next validation

Before increasing complexity, explain the loss under drift, specify a monitored randomized rollout, and decide when a no-support policy is preferable. Then consider unequal costs, latent confounding, outcome delays and interference. Preserve the original benchmark when extending the simulator; do not replace unfavorable results with favorable seeds.
