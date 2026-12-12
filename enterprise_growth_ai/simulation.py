"""Seeded synthetic worlds with truth separate from learner-visible observations."""
from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class Accounts:
    size: np.ndarray
    friction: np.ndarray
    spend: np.ndarray

    @property
    def cells(self):
        return self.size * 2 + self.friction

    def __len__(self):
        return len(self.spend)


@dataclass(frozen=True)
class Observations:
    accounts: Accounts
    assignment: np.ndarray
    outcome: np.ndarray


@dataclass(frozen=True)
class Truth:
    untreated: np.ndarray
    treated: np.ndarray

    @property
    def effect(self):
        return self.treated - self.untreated


def simulate(n: int, seed: int, scenario: str = "base"):
    if n < 20:
        raise ValueError("At least 20 accounts are required")
    if scenario not in {"base", "null", "drift", "noncompliance"}:
        raise ValueError("Unknown scenario")
    rng = np.random.default_rng(seed)
    size = rng.integers(0, 3, n)
    friction = rng.integers(0, 2, n)
    spend = rng.lognormal(6 + 0.6 * size, 0.35)
    untreated = 1.05 * spend + rng.normal(0, 300, n)
    effective_friction = 1 - friction if scenario == "drift" else friction
    effect = ((220 + 80 * size) * effective_friction
              - 80 * (1 - effective_friction) + rng.normal(0, 40, n))
    if scenario == "null":
        effect = np.zeros(n)
    if scenario == "noncompliance":
        effect = effect * rng.binomial(1, 0.6, n)
    assignment = rng.binomial(1, 0.5, n)
    accounts = Accounts(size, friction, spend)
    truth = Truth(untreated, untreated + effect)
    observed = Observations(accounts, assignment, untreated + assignment * effect)
    return observed, truth
