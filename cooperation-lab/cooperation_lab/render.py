"""Two-dimensional drawings of the Clinic Dispatch environments."""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.offsetbox import AnnotationBbox, OffsetImage

from cooperation_lab import sprites

VAN_COLORS = {"agent_a": "#e8b84a", "agent_b": "#454b52"}
VAN_RGBA = {"agent_a": (232, 184, 74, 255), "agent_b": (69, 75, 82, 255)}
GROUND = "#f4f1ea"
RENDER_DPI = 200  # pixels per inch of every rendered picture
TREES = [
    (-0.4, 4.3),
    (0.6, 4.6),
    (5.2, 4.4),
    (8.6, 1.2),
    (6.6, -1.6),
    (-0.5, -1.4),
    (1.6, -2.0),
]
VAN_LABELS = {"agent_a": "A", "agent_b": "B"}
ROAD, STOP, CLINIC, DONE = "#b8b7c9", "#d9d8e4", "#d65a45", "#3d7d2a"
WATER = "#cfe3f3"


def figure_to_array(fig):
    """Render a matplotlib figure to an RGB array and close it."""
    fig.canvas.draw()
    image = np.asarray(fig.canvas.buffer_rgba())[..., :3].copy()
    plt.close(fig)
    return image


def place(ax, picture, x, y, zoom=0.5, z=3):
    """Put a sprite on the axes, centred on (x, y)."""
    box = AnnotationBbox(
        OffsetImage(picture, zoom=zoom * RENDER_DPI / 150 / sprites.DETAIL),
        (x, y),
        frameon=False,
        zorder=z,
    )
    ax.add_artist(box)


def draw_van(ax, x, y, agent, loaded=True, zoom=0.5):
    """A van sprite with its agent letter above it."""
    place(ax, sprites.van(VAN_RGBA[agent], loaded), x, y, zoom, z=5)
    ax.text(
        x,
        y + 0.42,
        VAN_LABELS[agent],
        ha="center",
        va="center",
        fontsize=7,
        fontweight="bold",
        zorder=6,
        color="white" if agent == "agent_b" else "#1d2024",
        bbox=dict(
            boxstyle="circle,pad=0.2", fc=VAN_COLORS[agent], ec="white", lw=0.8
        ),
    )


def render_town(env):
    """Draw the road network, the clinics and both vans."""
    from cooperation_lab.envs.town import NODES, POSITIONS, ROADS

    fig, ax = plt.subplots(figsize=(7.2, 4.0), dpi=RENDER_DPI)
    fig.patch.set_facecolor(GROUND)
    ax.set_facecolor(GROUND)
    for x, y in TREES:
        place(ax, sprites.tree(), x, y, zoom=0.55, z=1)
    for a, b in ROADS:
        (x1, y1), (x2, y2) = POSITIONS[a], POSITIONS[b]
        closed = env.flooded and {a, b} == {"stop_7", "hilltop"}
        ax.plot(
            [x1, x2],
            [y1, y2],
            color="#c0391f" if closed else ROAD,
            lw=2 if closed else 5,
            ls="--" if closed else "-",
            zorder=1,
        )
    for name, (x, y) in POSITIONS.items():
        i = NODES.index(name)
        if name in env.needs:
            open_ = env.clinic_open(i)
            served = i in env.served
            state = "served" if served else ("open" if open_ else "closed")
            place(ax, sprites.clinic(state), x, y + 0.15, zoom=0.62)
            note = (
                "served"
                if served
                else (f"{env.needs[name]} patients" if open_ else "closed")
            )
            ax.annotate(
                f"{name}\n{note}",
                (x, y),
                textcoords="offset points",
                xytext=(0, 22),
                ha="center",
                fontsize=7.5,
                zorder=8,
            )
        elif name == "depot":
            place(ax, sprites.depot(), x, y + 0.15, zoom=0.62)
            ax.annotate(
                "depot",
                (x, y),
                textcoords="offset points",
                xytext=(0, 22),
                ha="center",
                fontsize=7.5,
            )
        else:
            ax.scatter(x, y, s=60, color=STOP, zorder=2, edgecolor="white")
    offsets = {"agent_a": (-0.3, -0.45), "agent_b": (0.3, -0.45)}
    for agent in env.possible_agents:
        x, y = POSITIONS[NODES[env.pos[agent]]]
        dx, dy = offsets[agent]
        draw_van(ax, x + dx, y + dy, agent, env.loaded[agent])
    day = "flooded day" if env.flooded else "normal day"
    ax.set_title(
        f"Clinic Dispatch town, {day}   step {env.t}   "
        f"patients served {env.total_served:.0f}",
        fontsize=10,
    )
    ax.set_xlim(-0.8, 9.0)
    ax.set_ylim(-2.4, 5.7)
    ax.axis("off")
    return figure_to_array(fig)


def _river(ax, n_options, distinct, labels_far=None):
    ax.add_patch(
        plt.Rectangle(
            (-0.6, -0.45), n_options + 0.2, 0.9, color=WATER, zorder=0
        )
    )
    for k in range(n_options):
        color = "#e9c46a" if k == distinct else STOP
        for y in (0.75, -0.75):
            ax.scatter(k, y, s=220, color=color, zorder=2, edgecolor="white")
        name = "market" if k == distinct else str(k + 1)
        ax.text(k, 1.15, name, ha="center", fontsize=7.5)
        far = name if labels_far is None else labels_far[k]
        ax.text(k, -1.25, far, ha="center", fontsize=7.5)
    ax.text(-0.9, 0.75, "A's bank", ha="right", va="center", fontsize=8)
    ax.text(-0.9, -0.75, "B's bank", ha="right", va="center", fontsize=8)


def render_handover(env):
    """Draw the river, the meeting points and each driver's choice."""
    fig, ax = plt.subplots(figsize=(7.2, 2.8), dpi=RENDER_DPI)
    fig.patch.set_facecolor(GROUND)
    ax.set_facecolor(GROUND)
    _river(ax, env.n_options, env.distinct)
    if env.last_choices is None:
        title = "Both drivers choose a meeting point at the same time"
    else:
        a, b = env.last_choices
        draw_van(ax, a, 0.75, "agent_a", zoom=0.42)
        draw_van(ax, b, -0.75, "agent_b", loaded=a == b, zoom=0.42)
        if a == b:
            ax.annotate(
                "",
                xy=(b, -0.45),
                xytext=(a, 0.45),
                zorder=4,
                arrowprops=dict(arrowstyle="->", color=DONE, lw=2),
            )
        title = (
            f"A chose {env.option_name(a)}, B chose "
            f"{env.option_name(b)}   reward {env.last_reward:.0f}"
        )
    ax.set_title(title, fontsize=10)
    ax.set_xlim(-2.2, env.n_options)
    ax.set_ylim(-1.7, 1.8)
    ax.axis("off")
    return figure_to_array(fig)


def render_signaling(env):
    """Draw the ferry, the speaker's message and the listener's crossing."""
    fig, ax = plt.subplots(figsize=(6.4, 3.0), dpi=RENDER_DPI)
    fig.patch.set_facecolor(GROUND)
    ax.set_facecolor(GROUND)
    ax.add_patch(plt.Rectangle((-1, -0.45), 7, 0.9, color=WATER, zorder=0))
    crossings = {0: (1.0, "market junction"), 1: (4.5, "old pier")}
    for k, (x, name) in crossings.items():
        for y in (0.75, -0.75):
            ax.scatter(
                x,
                y,
                s=260,
                color="#e9c46a" if k == 0 else STOP,
                zorder=2,
                edgecolor="white",
            )
        ax.text(x, 1.45, name, ha="center", fontsize=8)
    broken = env.state == 1
    ax.text(
        1.0,
        0.0,
        "ferry broken" if broken else "ferry working",
        ha="center",
        va="center",
        fontsize=8,
        zorder=3,
        color="#c0391f" if broken else DONE,
        fontweight="bold",
    )
    x_a = crossings[env.state][0]
    draw_van(ax, x_a, 0.75, "agent_a", zoom=0.42)
    title = "The speaker sees the ferry"
    if env.message is not None:
        ax.text(
            x_a + 0.45,
            1.0,
            f"message {env.message}",
            fontsize=8,
            color="#2f64b8",
            bbox=dict(boxstyle="round", fc="white", ec="#2f64b8"),
        )
        title = "The speaker sends a message"
    if env.response is not None:
        x_b = crossings[env.response][0]
        draw_van(ax, x_b, -0.75, "agent_b", loaded=False, zoom=0.42)
        title = (
            f"The listener goes to {crossings[env.response][1]}   "
            f"reward {env.last_reward:.0f}"
        )
    else:
        draw_van(ax, 2.8, -1.2, "agent_b", loaded=False, zoom=0.42)
    ax.set_title(title, fontsize=10)
    ax.set_xlim(-1, 6)
    ax.set_ylim(-1.7, 1.8)
    ax.axis("off")
    return figure_to_array(fig)
