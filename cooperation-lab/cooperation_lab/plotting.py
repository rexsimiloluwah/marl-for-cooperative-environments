"""Plots for environments, cross-play matrices and scorecards."""

import matplotlib.pyplot as plt
import numpy as np

from cooperation_lab.evaluation import mean_ci
from cooperation_lab.envs.town import NODES, POSITIONS, ROADS, TownEnv

COLORS = {"clinic": "#d65a45", "depot": "#8f8ea6", "stop": "#c9c8d6"}


def draw_town(flooded=False, ax=None, title=None):
    """Draw the road network, with clinics, the depot and the closed road."""
    env = TownEnv()
    env.flooded = flooded
    ax = ax or plt.subplots(figsize=(6.5, 3.6))[1]
    for a, b in ROADS:
        (x1, y1), (x2, y2) = POSITIONS[a], POSITIONS[b]
        closed = flooded and {a, b} == {"stop_7", "hilltop"}
        ax.plot(
            [x1, x2],
            [y1, y2],
            color="#c0391f" if closed else "#b8b7c9",
            lw=2 if closed else 4,
            ls="--" if closed else "-",
            zorder=1,
        )
    for name, (x, y) in POSITIONS.items():
        i = NODES.index(name)
        is_clinic = name in env.needs
        open_ = is_clinic and env.clinic_open(i)
        color = (
            COLORS["depot"]
            if name == "depot"
            else (COLORS["clinic"] if open_ else COLORS["stop"])
        )
        ax.scatter(
            x,
            y,
            s=260 if is_clinic or name == "depot" else 90,
            color=color,
            zorder=2,
            edgecolor="white",
            linewidth=1.5,
        )
        label = name.replace("_", " ")
        if is_clinic:
            label += f"\n{env.needs[name]} patients" if open_ else "\nclosed"
        ax.annotate(
            label,
            (x, y),
            textcoords="offset points",
            xytext=(0, 12),
            ha="center",
            fontsize=8,
        )
    ax.set_title(
        title or ("Flooded day" if flooded else "Normal day"), fontsize=11
    )
    ax.axis("off")
    ax.set_ylim(-2.4, 5.2)
    return ax


def plot_cross_play(matrix, title, row_label="A", col_label="B", vmax=None):
    """Heatmap of a cross-play matrix with its two summary scores."""
    k = matrix.shape[0]
    self_play = float(np.mean(np.diag(matrix)))
    cross_play = float((matrix.sum() - np.trace(matrix)) / (k * (k - 1)))
    vmax = vmax or max(1.0, matrix.max())
    fig, ax = plt.subplots(figsize=(4.2, 3.7))
    ax.imshow(matrix, cmap="Greens", vmin=0, vmax=vmax)
    for i in range(k):
        for j in range(k):
            v = matrix[i, j]
            ax.text(
                j,
                i,
                f"{v:.0f}",
                ha="center",
                va="center",
                fontsize=10,
                color="white" if v > vmax / 2 else "#1d2024",
                fontweight="bold" if i == j else "normal",
            )
    ax.set_xticks(range(k), [f"{col_label} {j + 1}" for j in range(k)])
    ax.set_yticks(range(k), [f"{row_label} {i + 1}" for i in range(k)])
    ax.set_title(
        f"{title}\nself-play {self_play:.1f}   cross-play {cross_play:.1f}",
        fontsize=11,
    )
    plt.tight_layout()
    plt.show()


def plot_scorecard(results, columns, title):
    """Bar charts of mean ± 95% CI, one panel per column."""
    fig, axes = plt.subplots(1, len(columns), figsize=(3.5 * len(columns), 3))
    palette = ["#9aa3ad", "#e8b84a", "#3d7d2a", "#2f64b8"]
    for ax, col in zip(np.atleast_1d(axes), columns):
        stats = [mean_ci(v) for v in results[col]]
        ax.bar(
            range(len(stats)),
            [m for m, _ in stats],
            yerr=[h for _, h in stats],
            capsize=4,
            color=palette[: len(stats)],
        )
        ax.set_xticks(
            range(len(stats)), results.index, rotation=15, fontsize=8
        )
        ax.set_title(col, fontsize=10)
    fig.suptitle(title, fontweight="bold")
    plt.tight_layout()
    plt.show()


def plot_learning_curves(histories, labels, title, window=100, ax=None):
    """Moving average of the return per training episode."""
    show = ax is None
    ax = ax or plt.subplots(figsize=(6, 3.2))[1]
    for history, label in zip(histories, labels):
        x = np.asarray(history, dtype=float)
        w = min(window, len(x))
        smooth = np.convolve(x, np.ones(w) / w, mode="valid")
        ax.plot(np.arange(w, len(x) + 1), smooth, lw=1.6, label=label)
    ax.set_xlabel("training episode")
    ax.set_ylabel(f"return (moving average of {window})")
    ax.set_title(title, fontsize=11)
    ax.legend(fontsize=8, frameon=False)
    if show:
        plt.tight_layout()
        plt.show()
