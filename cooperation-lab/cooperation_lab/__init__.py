"""Cooperation Lab: learn generalizable cooperation in multi-agent RL.

PettingZoo environments set in the Clinic Dispatch world, simple tabular
learners, and tools to measure coordination, communication and
generalization.
"""

from cooperation_lab.agents import (
    FixedPolicy,
    FrozenPolicy,
    TabularQ,
    epsilon_schedule,
)
from cooperation_lab.envs import HandoverEnv, SignalingEnv, TownEnv
from cooperation_lab.evaluation import (
    cross_play_matrix,
    evaluate,
    format_ci,
    generalization_gaps,
    mean_ci,
    mutual_information,
    relabeling_test,
)
from cooperation_lab.training import (
    q_learning_episode,
    train_best_response,
    train_independent,
    train_other_play,
)

__version__ = "0.1.0"
