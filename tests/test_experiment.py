import dataclasses
import unittest
import numpy as np
from enterprise_growth_ai.simulation import simulate, Accounts, Observations
from enterprise_growth_ai.policy import fit, policies, rank_select, difference_in_means
from enterprise_growth_ai.validation import reconcile
from enterprise_growth_ai.experiment import run, run_world, evaluate_selection


class ExperimentTests(unittest.TestCase):
    def test_reproducible_but_independent_samples(self):
        a, t = simulate(100, 10)
        b, u = simulate(100, 10)
        c, _ = simulate(100, 11)
        np.testing.assert_array_equal(a.outcome, b.outcome)
        np.testing.assert_array_equal(t.effect, u.effect)
        self.assertFalse(np.array_equal(a.accounts.spend, c.accounts.spend))

    def test_truth_never_enters_observations_or_policy_interface(self):
        self.assertEqual({f.name for f in dataclasses.fields(Observations)},
                         {"accounts", "assignment", "outcome"})
        self.assertEqual({f.name for f in dataclasses.fields(Accounts)},
                         {"size", "friction", "spend"})
        obs, truth = simulate(100, 10)
        learned_before = fit(obs)
        truth.treated[:] = -999999
        np.testing.assert_array_equal(learned_before, fit(obs))

    def test_budget_rounding_and_zero_budget(self):
        obs, _ = simulate(100, 3)
        for budget in (0, 149, 150, 451, 999999):
            for mask in policies(obs.accounts, fit(obs), budget, 150, 4).values():
                self.assertLessEqual(mask.sum() * 150, budget)
                self.assertLessEqual(mask.sum(), len(obs.accounts))
        for mask in policies(obs.accounts, fit(obs), 0, 150, 4).values():
            self.assertEqual(mask.sum(), 0)

    def test_negative_predictions_abstain(self):
        obs, _ = simulate(100, 4)
        chosen = policies(obs.accounts, np.zeros(6), 1500, 150, 9)
        self.assertEqual(chosen["learned"].sum(), 0)
        self.assertEqual(chosen["random"].sum(), 10)

    def test_null_value_equals_negative_cost(self):
        obs, truth = simulate(100, 1, "null")
        np.testing.assert_array_equal(truth.effect, np.zeros(100))
        selected = rank_select(obs.accounts.spend, 20, 1)
        measured = evaluate_selection(selected, truth, 150)
        self.assertEqual(measured["net_value_per_account"], -30)
        self.assertEqual(rank_select(truth.effect - 150, 20, 1, True).sum(), 0)

    def test_oracle_dominates_in_each_scenario(self):
        for scenario in ("base", "null", "drift", "noncompliance"):
            result = run_world(0, scenario, 300, 200, 0.2, 150)
            for row in result["policies"].values():
                self.assertGreaterEqual(row["regret_per_account"], -1e-10)

    def test_observed_randomized_effect_with_known_balanced_outcomes(self):
        a = Accounts(np.zeros(8, dtype=int), np.zeros(8, dtype=int), np.ones(8))
        obs = Observations(a, np.array([0, 1] * 4), np.array([10, 30] * 4))
        effect, se = difference_in_means(obs)
        self.assertEqual(effect, 20)
        self.assertEqual(se, 0)
        np.testing.assert_array_equal(fit(obs), np.full(6, 20))

    def test_sql_reconciliation_and_invalid_assignment(self):
        obs, _ = simulate(200, 8)
        check = reconcile(obs)
        self.assertEqual(sum(check["arms"].values()), 200)
        obs.assignment[0] = 2
        with self.assertRaises(ValueError):
            reconcile(obs)

    def test_invalid_config_and_degenerate_experiment(self):
        with self.assertRaises(ValueError):
            run(worlds=1)
        obs, _ = simulate(100, 8)
        obs.assignment[:] = 0
        with self.assertRaises(ValueError):
            fit(obs)
        with self.assertRaises(ValueError):
            policies(obs.accounts, np.zeros(6), 1000, 0, 5)

    def test_report_reproducibility(self):
        first = run(2, 100, 100)
        self.assertEqual(first, run(2, 100, 100))
        self.assertTrue(first["synthetic_only"])


if __name__ == "__main__":
    unittest.main()
