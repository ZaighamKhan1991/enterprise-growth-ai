# Enterprise Growth AI

A reproducible synthetic experiment for deciding which enterprise accounts should receive adoption support under a fixed budget.

This first release compares a simple learned treatment-effect policy with random targeting, highest-spend targeting and no intervention. An oracle provides an unattainable upper bound. The experiment reports incremental net value, uncertainty, allocation cost and failures under distribution shift.

## Run

Python 3.11+ is required. No API key, cloud service or employer data is used.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m unittest discover -s tests -v
python -m enterprise_growth_ai.experiment
```

The full run evaluates 100 independent worlds in each of four scenarios. Read `outputs/latest/REPORT.md`; `results.json` retains every world's measurements. `data/` contains one example development dataset, separate evaluation features and evaluator-only potential outcomes.

For a quick execution check, use `--worlds 3 --train-accounts 200 --eval-accounts 200`. A smoke run is not the published benchmark. To reproduce the committed report, use the default configuration and the recorded NumPy version.

## Architecture

```mermaid
flowchart LR
  A[Seeded synthetic development experiment] --> B[Observed features and randomized outcomes]
  B --> C[SQLite reconciliation]
  C --> D[Six-stratum effect estimator]
  D --> E[Budget-constrained policy]
  F[Independent evaluation features] --> E
  E --> G[Evaluator]
  T[Evaluator-only potential outcomes] --> G
  G --> H[Per-world JSON and decision report]
```

`simulation.py` creates learner-visible observations and separate truth objects. `policy.py` accepts only observations or pre-intervention features. `validation.py` reconciles assignments, joins and totals with SQL. `experiment.py` alone uses truth for policy value and regret.

## What this demonstrates

- Distinguishing propensity to spend from incremental response to intervention.
- Defining an account-level randomized estimand and a cost-aware decision.
- Preventing evaluation truth from entering training or selection.
- Comparing policies on independent samples with paired Monte Carlo intervals.
- Reporting failures when historical response patterns stop transferring.

Read the [frozen evaluation specification](docs/EVALUATION_PLAN.md), [executed results](docs/RESULTS.md) and [design decisions](docs/DECISIONS.md). This is an early experimental release, not a production platform or real-business ROI study. It has no LLM, dashboard or forecasting model. Those features must earn their complexity through a concrete use case.

## Development and authorship

This independent portfolio implementation was developed with Codex assistance. Source, tests and results are available for review; generated code is not evidence that the repository owner independently implemented every line. The intended next milestone is an owner-led technical walkthrough and a prospective policy-validation design.

The code has no general open-source license selected yet. All generated observations are fictional. No private career documents or employer data are included.
