"""Run the frozen experiment and save honest simulation reports."""
import argparse
import csv
import json
from pathlib import Path
import platform
import numpy as np
from .simulation import simulate
from .policy import fit, policies, rank_select, difference_in_means
from .validation import reconcile


def summarize(values):
    values = np.asarray(values, dtype=float)
    mean = float(values.mean())
    half = float(1.96 * values.std(ddof=1) / np.sqrt(len(values)))
    return {"mean": mean, "mc95_low": mean - half, "mc95_high": mean + half}


def wilson(successes, total):
    z = 1.96
    p = successes / total
    scale = 1 + z * z / total
    center = (p + z * z / (2 * total)) / scale
    half = z * np.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / scale
    return [float(center - half), float(center + half)]


def evaluate_selection(selected, truth, cost):
    return {
        "selected": int(selected.sum()),
        "cost": float(selected.sum() * cost),
        "net_value_per_account": float(np.sum((truth.effect - cost)[selected]) / len(selected)),
    }


def run_world(index, scenario, train_n, eval_n, fraction, cost):
    train, _ = simulate(train_n, 1000 + index)
    observed, truth = simulate(eval_n, 100000 + index, scenario)
    reconcile(train)
    reconcile(observed)
    capacity = int(eval_n * fraction)
    selections = policies(observed.accounts, fit(train), capacity * cost, cost, 200000 + index)
    selections["oracle"] = rank_select(truth.effect - cost, capacity, 300000 + index, True)
    values = {name: evaluate_selection(mask, truth, cost) for name, mask in selections.items()}
    for value in values.values():
        value["regret_per_account"] = values["oracle"]["net_value_per_account"] - value["net_value_per_account"]
    estimate, se = difference_in_means(observed)
    true_effect = float(truth.effect.mean())
    return {"world": index, "policies": values, "itt": {
        "estimate": estimate, "truth": true_effect, "error": estimate - true_effect,
        "covered": abs(estimate - true_effect) <= 1.96 * se,
        "reject_zero": abs(estimate) > 1.96 * se,
    }}


def run(worlds=100, train_n=6000, eval_n=5000, fraction=0.2, cost=150.0):
    if worlds < 2 or train_n < 20 or eval_n < 20:
        raise ValueError("Need >=2 worlds and >=20 accounts in each sample")
    if not 0 <= fraction <= 1 or not np.isfinite(cost) or cost <= 0:
        raise ValueError("Invalid capacity fraction or cost")
    result = {"schema_version": 1, "synthetic_only": True, "config": {
        "worlds": worlds, "train_accounts": train_n, "evaluation_accounts": eval_n,
        "capacity_fraction": fraction, "cost_per_offer": cost,
        "train_seed_start": 1000, "evaluation_seed_start": 100000,
        "python": platform.python_version(), "numpy": np.__version__,
    }, "scenarios": {}}
    for scenario in ("base", "null", "drift", "noncompliance"):
        rows = [run_world(i, scenario, train_n, eval_n, fraction, cost) for i in range(worlds)]
        policy_results = {}
        for name in rows[0]["policies"]:
            policy_results[name] = {metric: summarize([r["policies"][name][metric] for r in rows])
                                    for metric in rows[0]["policies"][name]}
        paired = {baseline: summarize([
            r["policies"]["learned"]["net_value_per_account"] - r["policies"][baseline]["net_value_per_account"]
            for r in rows]) for baseline in ("no_support", "random", "highest_spend")}
        errors = [r["itt"]["error"] for r in rows]
        covered = sum(r["itt"]["covered"] for r in rows)
        rejects = sum(r["itt"]["reject_zero"] for r in rows)
        result["scenarios"][scenario] = {"policies": policy_results, "paired_learned_minus_baseline": paired,
            "itt": {"bias": float(np.mean(errors)), "rmse": float(np.sqrt(np.mean(np.square(errors)))),
                    "coverage": covered / worlds, "coverage_wilson95": wilson(covered, worlds),
                    "reject_zero_fraction": rejects / worlds, "reject_zero_wilson95": wilson(rejects, worlds)},
            "worlds": rows}
    return result


def report(result):
    c = result["config"]
    lines = ["# Synthetic adoption-support experiment", "",
             f"{c['worlds']} independent worlds per scenario; {c['train_accounts']:,} development and {c['evaluation_accounts']:,} evaluation accounts per world.",
             "All values are generated. These results do not estimate real business ROI.", "",
             "Dollar values below are incremental net contribution per eligible account, including unselected accounts. Intervals describe Monte Carlo uncertainty in the simulation mean.", ""]
    for scenario, data in result["scenarios"].items():
        lines += [f"## {scenario.title()}", "", "| Policy | Net value / account (95% MC interval) | Mean selected | Mean cost | Regret / account |", "|---|---:|---:|---:|---:|"]
        for name, row in data["policies"].items():
            v = row["net_value_per_account"]
            lines.append(f"| {name} | ${v['mean']:.2f} [{v['mc95_low']:.2f}, {v['mc95_high']:.2f}] | {row['selected']['mean']:.0f} | ${row['cost']['mean']:,.0f} | ${row['regret_per_account']['mean']:.2f} |")
        lines += ["", "Paired learned-policy differences (same worlds):"]
        for name, v in data["paired_learned_minus_baseline"].items():
            lines.append(f"- Versus {name}: ${v['mean']:.2f}/account [{v['mc95_low']:.2f}, {v['mc95_high']:.2f}].")
        itt = data["itt"]
        lines += ["", f"Randomized gross ITT: bias ${itt['bias']:.2f}; RMSE ${itt['rmse']:.2f}; 95% interval coverage {itt['coverage']:.1%}."]
        if scenario == "null":
            lo, hi = itt["reject_zero_wilson95"]
            lines += [f"Null rejection: {itt['reject_zero_fraction']:.1%}; Wilson 95% interval [{lo:.1%}, {hi:.1%}]."]
        lines += [""]
    lines += ["## Interpretation", "",
              "The learned policy assumes that historical randomized response patterns transfer to new accounts. The null and reversed-friction scenarios deliberately violate that assumption. Compare losses and the no-support option before recommending deployment. The oracle has information unavailable to a real decision-maker.", "",
              "This first release uses prespecified strata, an account-level snapshot, constant offer costs and synthetic outcomes. It excludes interference, delayed outcomes, observational confounding, calibrated business economics, an LLM and production integration. Test a policy prospectively before real use.", "",
              "Specification: docs/EVALUATION_PLAN.md. Full per-world results: results.json. Development observations and evaluator-only truth are exported separately in data/."]
    return "\n".join(lines) + "\n"


def write_examples(path, train_n, eval_n):
    path.mkdir(parents=True, exist_ok=True)
    train, _ = simulate(train_n, 1000)
    evaluation, truth = simulate(eval_n, 100000)
    with (path / "development_observed.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["account_id", "size", "friction", "pre_spend", "assignment", "outcome"])
        for i in range(train_n):
            w.writerow([f"dev-{i}", train.accounts.size[i], train.accounts.friction[i], train.accounts.spend[i], train.assignment[i], train.outcome[i]])
    with (path / "evaluation_features.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["account_id", "size", "friction", "pre_spend"])
        for i in range(eval_n):
            w.writerow([f"eval-{i}", evaluation.accounts.size[i], evaluation.accounts.friction[i], evaluation.accounts.spend[i]])
    with (path / "evaluator_only_truth.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["account_id", "untreated", "treated"])
        for i in range(eval_n):
            w.writerow([f"eval-{i}", truth.untreated[i], truth.treated[i]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worlds", type=int, default=100)
    parser.add_argument("--train-accounts", type=int, default=6000)
    parser.add_argument("--eval-accounts", type=int, default=5000)
    parser.add_argument("--output", type=Path, default=Path("outputs/latest"))
    args = parser.parse_args()
    result = run(args.worlds, args.train_accounts, args.eval_accounts)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "results.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    (args.output / "REPORT.md").write_text(report(result))
    write_examples(args.output / "data", args.train_accounts, args.eval_accounts)
    print(f"Wrote {args.output / 'REPORT.md'}")


if __name__ == "__main__":
    main()
