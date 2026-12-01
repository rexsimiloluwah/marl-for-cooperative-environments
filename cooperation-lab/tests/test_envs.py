from pettingzoo.test import parallel_api_test

from cooperation_lab import HandoverEnv, SignalingEnv, TownEnv


def test_handover_api():
    parallel_api_test(HandoverEnv(), num_cycles=50)


def test_signaling_api():
    parallel_api_test(SignalingEnv(), num_cycles=50)


def test_town_api():
    parallel_api_test(TownEnv(), num_cycles=50)
    parallel_api_test(TownEnv(flood_prob=0.5), num_cycles=50)
