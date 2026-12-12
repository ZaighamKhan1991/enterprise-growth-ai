"""Learner accepts observed outcomes and pre-intervention features only."""
import numpy as np
from .simulation import Accounts, Observations


def difference_in_means(observed: Observations):
    treated = observed.outcome[observed.assignment == 1]
    control = observed.outcome[observed.assignment == 0]
    if min(len(treated), len(control)) < 2:
        raise ValueError("Each experiment arm needs at least two observations")
    estimate = float(treated.mean() - control.mean())
    se = float(np.sqrt(treated.var(ddof=1) / len(treated)
                       + control.var(ddof=1) / len(control)))
    return estimate, se


def fit(observed: Observations, shrinkage: float = 50.0):
    if shrinkage < 0:
        raise ValueError("Shrinkage must be nonnegative")
    global_effect, _ = difference_in_means(observed)
    effects = np.full(6, global_effect)
    for cell in range(6):
        mask = observed.accounts.cells == cell
        treated = observed.outcome[mask & (observed.assignment == 1)]
        control = observed.outcome[mask & (observed.assignment == 0)]
        if min(len(treated), len(control)) >= 2:
            n = int(mask.sum())
            weight = n / (n + shrinkage)
            effects[cell] = weight * (treated.mean() - control.mean()) + (1 - weight) * global_effect
    return effects


def rank_select(scores, capacity: int, seed: int, positive_only: bool = False):
    scores = np.asarray(scores, dtype=float)
    if not np.isfinite(scores).all() or not 0 <= capacity <= len(scores):
        raise ValueError("Finite scores and valid capacity are required")
    # Independent random tie-breaking avoids row-order preferences.
    order = np.random.default_rng(seed).permutation(len(scores))
    order = order[np.argsort(-scores[order], kind="stable")]
    if positive_only:
        order = order[scores[order] > 0]
    selected = np.zeros(len(scores), dtype=bool)
    selected[order[:capacity]] = True
    return selected


def policies(accounts: Accounts, fitted_effects, budget: float, cost: float, seed: int):
    if not np.isfinite(cost) or cost <= 0 or not np.isfinite(budget) or budget < 0:
        raise ValueError("Budget must be finite/nonnegative and cost finite/positive")
    capacity = min(len(accounts), int(budget // cost))
    rng = np.random.default_rng(seed)
    return {
        "no_support": np.zeros(len(accounts), dtype=bool),
        "random": rank_select(rng.random(len(accounts)), capacity, seed),
        "highest_spend": rank_select(accounts.spend, capacity, seed),
        "learned": rank_select(fitted_effects[accounts.cells] - cost, capacity, seed, True),
    }
