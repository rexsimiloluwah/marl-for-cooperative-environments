"""A one-step pure coordination game with interchangeable options."""

import functools

import numpy as np
from gymnasium import spaces
from pettingzoo import ParallelEnv


class HandoverEnv(ParallelEnv):
    """Two agents pick a meeting point at the same time, without talking.

    There are ``n_symmetric`` interchangeable meeting points that all pay
    ``symmetric_reward`` when both agents pick the same one, plus one
    distinct meeting point that pays ``distinct_reward``. Picking different
    meeting points pays nothing.

    In the Clinic Dispatch story, the meeting points are handover stops
    along a river: nine identical riverbank stops and one market junction.
    """

    metadata = {"name": "handover_v0", "render_modes": ["human", "rgb_array"]}

    def __init__(
        self,
        n_symmetric=9,
        symmetric_reward=10.0,
        distinct_reward=9.0,
        render_mode=None,
    ):
        self.n_symmetric = n_symmetric
        self.n_options = n_symmetric + 1
        self.distinct = n_symmetric  # index of the distinct option
        self.symmetric_reward = symmetric_reward
        self.distinct_reward = distinct_reward
        self.render_mode = render_mode
        self.possible_agents = ["agent_a", "agent_b"]

    @functools.lru_cache(maxsize=None)
    def observation_space(self, agent):
        return spaces.Discrete(1)

    @functools.lru_cache(maxsize=None)
    def action_space(self, agent):
        return spaces.Discrete(self.n_options)

    def payoff(self, a, b):
        """Shared reward when the agents choose options ``a`` and ``b``."""
        if a != b:
            return 0.0
        if a == self.distinct:
            return self.distinct_reward
        return self.symmetric_reward

    def sample_relabeling(self, rng):
        """A random reordering of the interchangeable options.

        The distinct option always keeps its place, because no relabeling
        can swap it with an interchangeable one.
        """
        perm = np.arange(self.n_options)
        perm[: self.n_symmetric] = rng.permutation(self.n_symmetric)
        return perm

    def option_name(self, k):
        return "distinct" if k == self.distinct else f"option {k + 1}"

    def render(self):
        """Return an RGB image of the current state."""
        if self.render_mode == "rgb_array":
            from cooperation_lab.render import render_handover

            return render_handover(self)
        return None

    def reset(self, seed=None, options=None):
        self.agents = list(self.possible_agents)
        self.last_choices = None
        self.last_reward = 0.0
        observations = {agent: 0 for agent in self.agents}
        infos = {agent: {} for agent in self.agents}
        return observations, infos

    def step(self, actions):
        reward = self.payoff(actions["agent_a"], actions["agent_b"])
        self.last_choices = (int(actions["agent_a"]), int(actions["agent_b"]))
        self.last_reward = reward
        rewards = {agent: reward for agent in self.agents}
        observations = {agent: 0 for agent in self.agents}
        terminations = {agent: True for agent in self.agents}
        truncations = {agent: False for agent in self.agents}
        infos = {agent: {"choices": dict(actions)} for agent in self.agents}
        if self.render_mode == "human":
            print(f"choices {actions}, reward {reward}")
        self.agents = []
        return observations, rewards, terminations, truncations, infos


def env(**kwargs):
    return HandoverEnv(**kwargs)
