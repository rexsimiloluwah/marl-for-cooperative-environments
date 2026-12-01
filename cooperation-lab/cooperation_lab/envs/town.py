"""Clinic Dispatch: two delivery vans on a small road network."""

import functools

import numpy as np
from gymnasium import spaces
from pettingzoo import ParallelEnv

NODES = [
    "depot",
    "stop_1",
    "corner",
    "stop_2",
    "stop_3",
    "stop_4",
    "stop_5",
    "stop_6",
    "stop_7",
    "hilltop",
    "riverside",
]
IDX = {name: i for i, name in enumerate(NODES)}
ROADS = [
    ("depot", "stop_1"),
    ("stop_1", "corner"),
    ("depot", "stop_3"),
    ("stop_3", "stop_4"),
    ("stop_4", "stop_5"),
    ("stop_5", "stop_6"),
    ("stop_6", "stop_7"),
    ("stop_7", "hilltop"),
    ("stop_1", "stop_2"),
    ("stop_2", "stop_5"),
    ("stop_4", "riverside"),
]
FLOODED_ROAD = ("stop_7", "hilltop")
# which part of town each node is in: 0 depot, 1 corner side, 2 hill side,
# 3 riverside. Agents see their partner's side of town, not its exact node.
SIDE = {
    "depot": 0,
    "stop_1": 1,
    "corner": 1,
    "stop_2": 1,
    "stop_3": 2,
    "stop_4": 2,
    "stop_5": 2,
    "stop_6": 2,
    "stop_7": 2,
    "hilltop": 2,
    "riverside": 3,
}
STAY = 3


class TownEnv(ParallelEnv):
    """Two vans each carry one delivery from the depot to a clinic.

    Clinics have a number of patients waiting (``needs``). The first van to
    reach an open clinic while carrying supplies serves all of its
    patients, and the shared reward is the number of patients served.
    A van that delivers is done for the episode. A second van reaching a
    clinic that was already served gets nothing.

    On a flooded day, the road to the hilltop clinic is closed and the
    riverside clinic opens instead. On a normal day the riverside clinic
    is closed.

    Each agent observes ``(own node, partner's side of town, loaded,
    flooded)``, where the side is 0 at the depot, 1 on the corner side,
    2 on the hill side and 3 at the riverside clinic.
    Actions 0 to 2 move along one of the roads leaving the current node
    (in a fixed order) and action 3 stays in place. A move along a missing
    or closed road keeps the van where it is.
    """

    metadata = {"name": "town_v0", "render_modes": ["ansi", "rgb_array"]}

    def __init__(
        self,
        needs=None,
        flood_prob=0.0,
        max_steps=10,
        render_mode=None,
    ):
        self.needs = needs or {"hilltop": 10, "corner": 3, "riverside": 8}
        self.flood_prob = flood_prob
        self.max_steps = max_steps
        self.render_mode = render_mode
        self.possible_agents = ["agent_a", "agent_b"]
        self.neighbors = {i: [] for i in range(len(NODES))}
        for a, b in ROADS:
            self.neighbors[IDX[a]].append(IDX[b])
            self.neighbors[IDX[b]].append(IDX[a])
        for i in self.neighbors:
            self.neighbors[i].sort()
        self._rng = np.random.default_rng()
        self.flooded = False

    @functools.lru_cache(maxsize=None)
    def observation_space(self, agent):
        return spaces.MultiDiscrete([len(NODES), 4, 2, 2])

    @functools.lru_cache(maxsize=None)
    def action_space(self, agent):
        return spaces.Discrete(4)

    def clinic_open(self, node):
        name = NODES[node]
        if name == "hilltop":
            return not self.flooded
        if name == "riverside":
            return self.flooded
        return name == "corner"

    def road_open(self, a, b):
        pair = {NODES[a], NODES[b]}
        return not (self.flooded and pair == set(FLOODED_ROAD))

    def _observe(self, agent):
        other = "agent_b" if agent == "agent_a" else "agent_a"
        return np.array(
            [
                self.pos[agent],
                SIDE[NODES[self.pos[other]]],
                int(self.loaded[agent]),
                int(self.flooded),
            ],
            dtype=np.int64,
        )

    def reset(self, seed=None, options=None):
        if seed is not None:
            self._rng = np.random.default_rng(seed)
        options = options or {}
        self.agents = list(self.possible_agents)
        if "flooded" in options:
            self.flooded = bool(options["flooded"])
        else:
            self.flooded = bool(self._rng.random() < self.flood_prob)
        self.t = 0
        self.pos = {agent: IDX["depot"] for agent in self.agents}
        self.loaded = {agent: True for agent in self.agents}
        self.served = set()
        self.total_served = 0.0
        observations = {agent: self._observe(agent) for agent in self.agents}
        return observations, {agent: {} for agent in self.agents}

    def step(self, actions):
        self.t += 1
        for agent in self.agents:
            a = int(actions[agent])
            here = self.pos[agent]
            if a != STAY and a < len(self.neighbors[here]):
                there = self.neighbors[here][a]
                if self.road_open(here, there):
                    self.pos[agent] = there
        reward = 0.0
        order = list(self.agents)
        self._rng.shuffle(order)  # simultaneous arrivals are settled fairly
        for agent in order:
            node = self.pos[agent]
            if (
                self.loaded[agent]
                and self.clinic_open(node)
                and node not in self.served
            ):
                self.served.add(node)
                self.loaded[agent] = False
                reward += self.needs[NODES[node]]
        self.total_served += reward
        done = all(not v for v in self.loaded.values())
        truncated = self.t >= self.max_steps
        observations = {agent: self._observe(agent) for agent in self.agents}
        rewards = {agent: reward for agent in self.agents}
        terminations = {agent: done for agent in self.agents}
        truncations = {agent: truncated and not done for agent in self.agents}
        infos = {
            agent: {"served": sorted(NODES[s] for s in self.served)}
            for agent in self.agents
        }
        if done or truncated:
            self.agents = []
        return observations, rewards, terminations, truncations, infos

    def render(self):
        if self.render_mode == "rgb_array":
            from cooperation_lab.render import render_town

            return render_town(self)
        return (
            f"t={self.t} flooded={self.flooded} "
            f"positions={ {a: NODES[p] for a, p in self.pos.items()} }"
        )


POSITIONS = {
    "depot": (0.0, 1.6),
    "stop_1": (1.5, 2.8),
    "corner": (2.8, 3.6),
    "stop_2": (3.2, 1.6),
    "stop_3": (1.3, 0.4),
    "stop_4": (3.0, -0.1),
    "stop_5": (4.8, 0.9),
    "stop_6": (6.2, 1.9),
    "stop_7": (7.2, 3.0),
    "hilltop": (8.2, 4.2),
    "riverside": (3.6, -1.6),
}

ROUTES = {
    "hilltop": ["stop_3", "stop_4", "stop_5", "stop_6", "stop_7", "hilltop"],
    "corner": ["stop_1", "corner"],
    "riverside": ["stop_3", "stop_4", "riverside"],
}


def route_policy(target, label=None):
    """A scripted driver that always heads for one clinic."""
    from cooperation_lab.agents import FixedPolicy

    town = TownEnv()
    path = ["depot"] + ROUTES[target]

    def act(obs, rng):
        here = NODES[int(obs[0])]
        if here not in path or here == path[-1]:
            return STAY
        nxt = IDX[path[path.index(here) + 1]]
        neighbors = town.neighbors[IDX[here]]
        return neighbors.index(nxt) if nxt in neighbors else STAY

    return FixedPolicy(act, label or f"always {target}")


def env(**kwargs):
    return TownEnv(**kwargs)
