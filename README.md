# Teaching Generalizable Cooperation in Multi-Agent Reinforcement Learning

An accessible introduction to generalizable cooperation in multi-agent reinforcement learning (MARL): whether agents that learn to work together keep cooperating when their partners, conventions or task change. NeurIPS 2026 Education Track.

Every idea is taught through one running example, **Clinic Dispatch**, in which two delivery vans (Agent A and Agent B) share the work of supplying local clinics in a small town, with the goal of serving as many patients as possible.

## Teaching materials

| Material | Where | Link |
| --- | --- | --- |
| Interactive tutorial website | [`index.html`](index.html) | https://rexsimiloluwah.github.io/marl-for-cooperative-environments/ |
| 3D Clinic Dispatch Lab | [`lab/index.html`](lab/index.html) | https://rexsimiloluwah.github.io/marl-for-cooperative-environments/lab/ |
| Clinic Dispatch environments (Python package) | [`cooperation-lab/`](cooperation-lab/) | https://github.com/rexsimiloluwah/marl-for-cooperative-environments/tree/main/cooperation-lab |
| Colab notebook practical | [`notebooks/cooperation_lab.ipynb`](notebooks/cooperation_lab.ipynb) | https://colab.research.google.com/github/rexsimiloluwah/marl-for-cooperative-environments/blob/main/notebooks/cooperation_lab.ipynb |
| Two-page summary (LaTeX source) | [`paper/`](paper/) | |

## The learning journey

1. **One agent** (Chapters 1 to 3). Single-agent reinforcement learning, cooperative MARL and the problems of cooperation.
2. **Coordinate** (Chapters 4 and 5). Self-play, cross-play, zero-shot coordination and Other-Play.
3. **Communicate** (Chapters 6 and 7). Learned communication protocols, and diagnosing and grounding conventions.
4. **Generalize** (Chapters 8 and 9). Fictitious Co-Play and partner diversity, and evaluating partner and task shift.

## Using the materials

- **Website and lab.** Open the links above, or serve the repository locally with `python -m http.server` and visit `http://localhost:8000/`.
- **Colab practical.** Click the Colab link. The notebook is self-contained, needs no installation beyond PettingZoo, and runs on a free CPU in about four minutes.
- **Environments package.**

  ```bash
  pip install "cooperation-lab @ git+https://github.com/rexsimiloluwah/marl-for-cooperative-environments.git#subdirectory=cooperation-lab"
  ```

## License

MIT. See [LICENSE](LICENSE).
