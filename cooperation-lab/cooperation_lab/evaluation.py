"""Cross-play, relabeling tests, information and generalization gaps."""

import numpy as np

from cooperation_lab.agents import FrozenPolicy, TabularQ
from cooperation_lab.training import q_learning_episode

T95 = {
    2: 12.71,
    3: 4.30,
    4: 3.18,
    5: 2.78,
    6: 2.57,
    7: 2.45,
    8: 2.36,
    9: 2.31,
    10: 2.26,
}


def mean_ci(values):
    """Mean and half-width of a 95% confidence interval (Student t)."""
    x = np.asarray(values, dtype=float)
    if len(x) < 2:
        return float(x.mean()), 0.0
    t = T95.get(len(x), 1.96)
    return float(x.mean()), float(t * x.std(ddof=1) / np.sqrt(len(x)))


def format_ci(values, digits=1):
    m, h = mean_ci(values)
    return f"{m:.{digits}f} ± {h:.{digits}f}"


def as_policy(p):
    """Wrap a learning table as a greedy frozen policy, if needed."""
    return FrozenPolicy(p, 0.0) if isinstance(p, TabularQ) else p


def evaluate(make_env, policies, episodes=200, seed=0, reset_options=None):
    """Average return of frozen or greedy policies, without learning."""
    env = make_env()
    rng = np.random.default_rng(seed)
    fixed = {agent: as_policy(p) for agent, p in policies.items()}
    total = 0.0
    for _ in range(episodes):
        total += q_learning_episode(
            env,
            {},
            rng,
            fixed=fixed,
            learn=False,
            reset_options=reset_options,
        )
    return total / episodes


def cross_play_matrix(make_env, runs, episodes=20, seed=0):
    """Pair agent_a from run i with agent_b from run j for every i, j.

    Returns the matrix, the average self-play score (diagonal) and the
    cross-play score (off-diagonal average).
    """
    k = len(runs)
    m = np.zeros((k, k))
    for i in range(k):
        for j in range(k):
            m[i, j] = evaluate(
                make_env,
                {"agent_a": runs[i]["agent_a"], "agent_b": runs[j]["agent_b"]},
                episodes,
                seed,
            )
    self_play = float(np.mean(np.diag(m)))
    cross_play = float((m.sum() - np.trace(m)) / (k * (k - 1)))
    return m, self_play, cross_play


class RelabeledSpeaker:
    """Pass a speaker's messages through a one-to-one relabeling."""

    def __init__(self, speaker, mapping, label=""):
        self.speaker = as_policy(speaker)
        self.mapping = mapping
        self.label = label

    def act(self, obs, rng):
        return int(self.mapping[self.speaker.act(obs, rng)])


def relabeling_test(
    make_env, speaker, listener, own_speaker, mappings, episodes=4000
):
    """Split a mixed pair's drop into an information gap and a language gap.

    ``own_speaker`` is the listener's training partner. ``mappings`` lists
    every one-to-one relabeling of the message vocabulary to try.
    """

    def value(s):
        return evaluate(
            make_env, {"speaker": s, "listener": listener}, episodes
        )

    j_train = value(own_speaker)
    j_mixed = value(speaker)
    j_relabel = max(value(RelabeledSpeaker(speaker, m)) for m in mappings)
    return {
        "J_train": j_train,
        "J_mixed": j_mixed,
        "J_relabel": j_relabel,
        "information gap": j_train - j_relabel,
        "language gap": j_relabel - j_mixed,
    }


def mutual_information(xs, ys):
    """Mutual information, in bits, between two lists of discrete values."""
    xs, ys = np.asarray(xs), np.asarray(ys)
    joint = np.zeros((xs.max() + 1, ys.max() + 1))
    for x, y in zip(xs, ys):
        joint[x, y] += 1
    joint /= joint.sum()
    px = joint.sum(1, keepdims=True)
    py = joint.sum(0, keepdims=True)
    nz = joint > 0
    return float((joint[nz] * np.log2(joint[nz] / (px @ py)[nz])).sum())


def generalization_gaps(
    make_env,
    learner,
    train_partners,
    test_partners,
    train_options,
    test_options,
    learner_name="agent_a",
    episodes=300,
    seed=0,
):
    """Training score, partner gap and task gap for one trained agent."""
    other = "agent_b" if learner_name == "agent_a" else "agent_a"

    def score(partners, options):
        values = [
            evaluate(
                make_env,
                {learner_name: learner, other: p},
                episodes // len(partners) + 1,
                seed,
                options,
            )
            for p in partners
        ]
        return float(np.mean(values))

    j = score(train_partners, train_options)
    return {
        "training score": j,
        "partner gap": j - score(test_partners, train_options),
        "task gap": j - score(train_partners, test_options),
    }
