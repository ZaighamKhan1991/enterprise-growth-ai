# Synthetic adoption-support experiment

100 independent worlds per scenario; 6,000 development and 5,000 evaluation accounts per world.
All values are generated. These results do not estimate real business ROI.

Dollar values below are incremental net contribution per eligible account, including unselected accounts. Intervals describe Monte Carlo uncertainty in the simulation mean.

## Base

| Policy | Net value / account (95% MC interval) | Mean selected | Mean cost | Regret / account |
|---|---:|---:|---:|---:|
| no_support | $0.00 [0.00, 0.00] | 0 | $0 | $45.49 |
| random | $-8.08 [-8.35, -7.81] | 1000 | $150,000 | $53.57 |
| highest_spend | $-0.93 [-1.21, -0.65] | 1000 | $150,000 | $46.42 |
| learned | $42.66 [42.13, 43.19] | 1000 | $150,000 | $2.83 |
| oracle | $45.49 [45.41, 45.57] | 1000 | $150,000 | $0.00 |

Paired learned-policy differences (same worlds):
- Versus no_support: $42.66/account [42.13, 43.19].
- Versus random: $50.75/account [50.17, 51.32].
- Versus highest_spend: $43.59/account [43.01, 44.18].

Randomized gross ITT: bias $-1.48; RMSE $21.14; 95% interval coverage 93.0%.

## Null

| Policy | Net value / account (95% MC interval) | Mean selected | Mean cost | Regret / account |
|---|---:|---:|---:|---:|
| no_support | $0.00 [0.00, 0.00] | 0 | $0 | $0.00 |
| random | $-30.00 [-30.00, -30.00] | 1000 | $150,000 | $30.00 |
| highest_spend | $-30.00 [-30.00, -30.00] | 1000 | $150,000 | $30.00 |
| learned | $-30.00 [-30.00, -30.00] | 1000 | $150,000 | $30.00 |
| oracle | $0.00 [0.00, 0.00] | 0 | $0 | $0.00 |

Paired learned-policy differences (same worlds):
- Versus no_support: $-30.00/account [-30.00, -30.00].
- Versus random: $0.00/account [0.00, 0.00].
- Versus highest_spend: $0.00/account [0.00, 0.00].

Randomized gross ITT: bias $-1.28; RMSE $20.16; 95% interval coverage 93.0%.
Null rejection: 7.0%; Wilson 95% interval [3.4%, 13.7%].

## Drift

| Policy | Net value / account (95% MC interval) | Mean selected | Mean cost | Regret / account |
|---|---:|---:|---:|---:|
| no_support | $0.00 [0.00, 0.00] | 0 | $0 | $45.50 |
| random | $-7.87 [-8.14, -7.59] | 1000 | $150,000 | $53.37 |
| highest_spend | $-0.54 [-0.81, -0.26] | 1000 | $150,000 | $46.04 |
| learned | $-45.95 [-46.01, -45.90] | 1000 | $150,000 | $91.45 |
| oracle | $45.50 [45.43, 45.57] | 1000 | $150,000 | $0.00 |

Paired learned-policy differences (same worlds):
- Versus no_support: $-45.95/account [-46.01, -45.90].
- Versus random: $-38.09/account [-38.37, -37.81].
- Versus highest_spend: $-45.42/account [-45.70, -45.14].

Randomized gross ITT: bias $-1.09; RMSE $20.37; 95% interval coverage 93.0%.

## Noncompliance

| Policy | Net value / account (95% MC interval) | Mean selected | Mean cost | Regret / account |
|---|---:|---:|---:|---:|
| no_support | $0.00 [0.00, 0.00] | 0 | $0 | $38.59 |
| random | $-16.77 [-16.99, -16.55] | 1000 | $150,000 | $55.36 |
| highest_spend | $-12.53 [-12.74, -12.32] | 1000 | $150,000 | $51.12 |
| learned | $13.62 [13.25, 13.99] | 1000 | $150,000 | $24.97 |
| oracle | $38.59 [38.48, 38.70] | 1000 | $150,000 | $0.00 |

Paired learned-policy differences (same worlds):
- Versus no_support: $13.62/account [13.25, 13.99].
- Versus random: $30.39/account [29.95, 30.83].
- Versus highest_spend: $26.15/account [25.77, 26.53].

Randomized gross ITT: bias $2.20; RMSE $15.38; 95% interval coverage 97.0%.

## Interpretation

The learned policy assumes that historical randomized response patterns transfer to new accounts. The null and reversed-friction scenarios deliberately violate that assumption. Compare losses and the no-support option before recommending deployment. The oracle has information unavailable to a real decision-maker.

This first release uses prespecified strata, an account-level snapshot, constant offer costs and synthetic outcomes. It excludes interference, delayed outcomes, observational confounding, calibrated business economics, an LLM and production integration. Test a policy prospectively before real use.

Specification: [EVALUATION_PLAN.md](EVALUATION_PLAN.md). Full per-world results: [benchmark-results.json](benchmark-results.json). Regenerate example observations and evaluator-only truth with the default command; they are written separately under outputs/latest/data/.

Executed December 12, 2026 with Python 3.12.16 and NumPy 2.3.5. Ten unit/integration tests passed. Docker configuration is supplied but was not executed because Docker is unavailable in this environment.
