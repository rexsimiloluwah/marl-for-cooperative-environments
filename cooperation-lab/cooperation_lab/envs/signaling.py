"""A two-step signaling game: one agent sees, the other acts."""

import functools

import numpy as np
from gymnasium import spaces
from pettingzoo import ParallelEnv

NONE = 2  # observation code for "nothing to observe yet"


class SignalingEnv(ParallelEnv):
    """A speaker sees a hidden state and sends one message to a listener.

    Step 0: the speaker observes the hidden state (0 or 1) and chooses a
    message. The listener's action is ignored. Step 1: the listener
    observes the message and chooses a response. The speaker's action is
    ignored. The shared reward is ``state_rewards[state]`` if the response
    matches the state, and 0 otherwise. Nothing fixes what each message
    means, so a protocol has to be learned from reward.

    In the Clinic Dispatch story, the state is whether the market ferry is
    working, the message is a radio signal, and the response is the
    crossing the listener drives to: the market junction (worth 9 patients)
    or the old pier (worth 5).
    """

    metadata = {"name": "signaling_v0", "render_modes": ["rgb_array"]}

    def __init__(
        self,
        n_messages=2,
        state_rewards=(9.0, 5.0),
        p_state=0.5,
        render_mode=None,
    ):
        self.render_mode = render_mode
        self.n_messages = n_messages
        self.state_rewards = tuple(state_rewards)
        self.p_state = p_state
        self.possible_agents = ["speaker", "listener"]
        self._rng = np.random.default_rng()

    @functools.lru_cache(maxsize=None)
    def observation_space(self, agent):
        # codes: 0-1 hidden state, 2 nothing, 3+ (state, message) pairs
        return spaces.Discrete(3 + 2 * max(self.n_messages, 2))

    @functools.lru_cache(maxsize=None)
    def action_space(self, agent):
        if agent == "speaker":
            return spaces.Discrete(self.n_messages)
        return spaces.Discrete(2)

    def render(self):
        """Return an RGB image of the current state."""
        if self.render_mode == "rgb_array":
            from cooperation_lab.render import render_signaling

            return render_signaling(self)
        return None

    def reset(self, seed=None, options=None):
        if seed is not None:
            self._rng = np.random.default_rng(seed)
        self.agents = list(self.possible_agents)
        self.t = 0
        options = options or {}
        if "state" in options:
            self.state = int(options["state"])
        else:
            self.state = int(self._rng.random() < self.p_state)
        self.message = None
        self.response = None
        self.last_reward = 0.0
        observations = {"speaker": self.state, "listener": NONE}
        return observations, {agent: {} for agent in self.agents}

    def step(self, actions):
        if self.t == 0:
            self.message = int(actions["speaker"])
            self.t = 1
            # the speaker remembers what it saw and what it said
            remembered = 3 + self.state * self.n_messages + self.message
            observations = {"speaker": remembered, "listener": self.message}
            rewards = {agent: 0.0 for agent in self.agents}
            terminations = {agent: False for agent in self.agents}
        else:
            response = int(actions["listener"])
            self.response = response
            ok = response == self.state
            reward = self.state_rewards[self.state] if ok else 0.0
            self.last_reward = reward
            observations = {agent: NONE for agent in self.agents}
            rewards = {agent: reward for agent in self.agents}
            terminations = {agent: True for agent in self.agents}
        truncations = {agent: False for agent in self.agents}
        infos = {
            agent: {"state": self.state, "message": self.message}
            for agent in self.agents
        }
        if all(terminations.values()):
            self.agents = []
        return observations, rewards, terminations, truncations, infos


def env(**kwargs):
    return SignalingEnv(**kwargs)
