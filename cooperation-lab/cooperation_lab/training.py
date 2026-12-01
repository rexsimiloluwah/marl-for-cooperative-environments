"""Training loops for independent learners, Other-Play and best responses."""

import numpy as np

from cooperation_lab.agents import TabularQ, epsilon_schedule


def q_learning_episode(
    env,
    learners,
    rng,
    eps=0.0,
    alpha=0.1,
    gamma=0.95,
    fixed=None,
    learn=True,
    reset_options=None,
):
    """Play one episode of a parallel environment.

    ``learners`` maps agent names to ``TabularQ`` tables that act and learn.
    ``fixed`` maps agent names to frozen policies that only act.
    Returns the episode's total shared reward.
    """
    fixed = fixed or {}
    seed = int(rng.integers(2**31))
    obs, _ = env.reset(seed=seed, options=reset_options)
    total = 0.0
    while env.agents:
        actions = {}
        for agent in env.agents:
            if agent in learners:
                actions[agent] = learners[agent].act(obs[agent], eps, rng)
            else:
                actions[agent] = fixed[agent].act(obs[agent], rng)
        nxt, rewards, terms, truncs, _ = env.step(actions)
        if learn:
            for agent, table in learners.items():
                target = rewards[agent]
                if not (terms[agent] or truncs[agent]):
                    target += gamma * table.values(nxt[agent]).max()
                table.update(obs[agent], actions[agent], target, alpha)
        total += next(iter(rewards.values()))
        obs = nxt
    return total


def train_independent(
    make_env,
    episodes,
    seed,
    alpha=0.1,
    gamma=0.95,
    checkpoints=(),
    history=None,
):
    """Self-play with independent learners, one table per agent.

    ``checkpoints`` is a list of fractions of training at which to save
    frozen snapshots of every agent. If ``history`` is a list, the return
    of every training episode is appended to it. Returns
    ``(learners, snapshots)``.
    """
    env = make_env()
    rng = np.random.default_rng(seed)
    learners = {
        agent: TabularQ(env.action_space(agent).n)
        for agent in env.possible_agents
    }
    marks = {max(1, int(f * episodes)): f for f in checkpoints}
    snapshots = []
    for t in range(1, episodes + 1):
        eps = epsilon_schedule(t, episodes)
        ret = q_learning_episode(env, learners, rng, eps, alpha, gamma)
        if history is not None:
            history.append(ret)
        if t in marks:
            snapshots.append(
                {
                    agent: table.freeze(eps, f"seed {seed}, {marks[t]:.0%}")
                    for agent, table in learners.items()
                }
            )
    return learners, snapshots


def train_other_play(
    make_env,
    sample_relabeling,
    episodes,
    seed,
    alpha=0.1,
    history=None,
):
    """Other-Play in a one-step symmetric game.

    Both agents share one table. Each episode, the partner's choice is
    passed through a random relabeling of the interchangeable actions, so
    only choices that survive every relabeling earn reward reliably.
    """
    env = make_env()
    rng = np.random.default_rng(seed)
    table = TabularQ(env.action_space(env.possible_agents[0]).n)
    for t in range(episodes):
        eps = epsilon_schedule(t, episodes)
        obs, _ = env.reset()
        a = table.act(obs["agent_a"], eps, rng)
        b = table.act(obs["agent_b"], eps, rng)
        perm = sample_relabeling(rng)
        _, rewards, *_ = env.step({"agent_a": a, "agent_b": int(perm[b])})
        r = rewards["agent_a"]
        if history is not None:
            history.append(r)
        table.update(obs["agent_a"], a, r, alpha)
        table.update(obs["agent_b"], b, r, alpha)
    return {"agent_a": table, "agent_b": table}


def train_best_response(
    make_env,
    partners,
    episodes,
    seed,
    learner="agent_a",
    alpha=0.1,
    gamma=0.95,
    history=None,
):
    """Train one agent against partners drawn at random each episode.

    With a population of partners this is the second stage of Fictitious
    Co-Play. With a single partner it is ordinary training with one
    teammate.
    """
    env = make_env()
    rng = np.random.default_rng(seed)
    other = [a for a in env.possible_agents if a != learner][0]
    table = TabularQ(env.action_space(learner).n)
    for t in range(episodes):
        eps = epsilon_schedule(t, episodes)
        partner = partners[rng.integers(len(partners))]
        ret = q_learning_episode(
            env,
            {learner: table},
            rng,
            eps,
            alpha,
            gamma,
            fixed={other: partner},
        )
        if history is not None:
            history.append(ret)
    return table
