# Cooperation Lab

PettingZoo environments and simple, readable tools for learning how cooperative
agents coordinate, communicate and generalize to new partners and new tasks.

All environments are set in **Clinic Dispatch**, a small world in which delivery
vans bring medical supplies from a depot to clinics.

| Environment | What it tests | Agents |
| --- | --- | --- |
| `HandoverEnv` | Coordination: a one-step game with nine interchangeable meeting points and one distinct one | `agent_a`, `agent_b` |
| `SignalingEnv` | Communication: a speaker sees a hidden state and sends one message to a listener | `speaker`, `listener` |
| `TownEnv` | Generalization: two vans on a road network, with an optional flooded day that changes the task | `agent_a`, `agent_b` |

## Install

```bash
pip install "cooperation-lab @ git+https://github.com/rexsimiloluwah/marl-for-cooperative-environments.git#subdirectory=cooperation-lab"
```

## Quick start

```python
from cooperation_lab import TownEnv, train_independent, evaluate

learners, _ = train_independent(TownEnv, episodes=12000, seed=0)
print(evaluate(TownEnv, learners))   # patients served per episode
```

Every environment can draw itself in 2D: create it with `render_mode="rgb_array"` and `render()` returns a picture of the current state.

Every environment follows the PettingZoo `ParallelEnv` API and passes
`pettingzoo.test.parallel_api_test`. Run the tests with `pytest`.

The hands-on Colab practical, `notebooks/cooperation_lab.ipynb` at the root of this repository, walks through the full workflow:
self-play and cross-play, Other-Play, learned communication and the relabeling
test, Fictitious Co-Play, and a three-part generalization scorecard with
confidence intervals.
