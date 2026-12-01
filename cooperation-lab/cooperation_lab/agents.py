"""Tabular learners and frozen policies."""

import copy

import numpy as np


def obs_key(obs):
    """Turn an observation into a hashable table key."""
    if isinstance(obs, np.ndarray):
        return tuple(int(x) for x in obs)
    return int(obs)


def epsilon_schedule(step, total, start=1.0, end=0.05, decay_fraction=0.8):
    """Linearly decay exploration from ``start`` to ``end``."""
    frac = step / max(1, decay_fraction * total)
    return max(end, start - (start - end) * frac)


class TabularQ:
    """A table of action values, filled in lazily as states are visited."""

    def __init__(self, n_actions):
        self.n_actions = n_actions
        self.table = {}

    def values(self, obs):
        key = obs_key(obs)
        if key not in self.table:
            self.table[key] = np.zeros(self.n_actions)
        return self.table[key]

    def act(self, obs, eps, rng):
        """Epsilon-greedy action, breaking ties at random."""
        q = self.values(obs)
        if rng.random() < eps:
            return int(rng.integers(self.n_actions))
        best = np.flatnonzero(q == q.max())
        return int(rng.choice(best))

    def greedy(self, obs, rng=None):
        rng = rng or np.random.default_rng(0)
        return self.act(obs, 0.0, rng)

    def update(self, obs, action, target, alpha):
        q = self.values(obs)
        q[action] += alpha * (target - q[action])

    def freeze(self, eps=0.0, label=""):
        """A copy that no longer learns and acts with fixed exploration."""
        return FrozenPolicy(copy.deepcopy(self), eps, label)


class FrozenPolicy:
    """A saved policy, used as a fixed partner."""

    def __init__(self, learner, eps=0.0, label=""):
        self.learner = learner
        self.eps = eps
        self.label = label

    def act(self, obs, rng):
        return self.learner.act(obs, self.eps, rng)


class FixedPolicy:
    """A hand-written policy: ``fn(obs, rng) -> action``."""

    def __init__(self, fn, label=""):
        self.fn = fn
        self.label = label

    def act(self, obs, rng):
        return self.fn(obs, rng)
