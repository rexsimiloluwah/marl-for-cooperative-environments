"""Figure 1: the four-stage learning journey, drawn with simple robot icons."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import (
    Circle,
    Ellipse,
    FancyArrowPatch,
    FancyBboxPatch,
    Rectangle,
)

plt.rcParams["font.family"] = "Liberation Sans"
plt.rcParams["pdf.fonttype"] = 42

INK, INK_2 = "#1d2024", "#555b63"
LINE = 0.9

STAGES = [
    ("One agent", "#e4efe0", "#7fa877", "What is an agent\noptimizing?"),
    ("Coordinate", "#ece6f6", "#9a86c8",
     "Why do agents that are\nperfect together in training\nfail with others?"),
    ("Communicate", "#e2edf8", "#6f9cc9",
     "How do agents learn\nwhat their messages\nmean?"),
    ("Generalize", "#fbece0", "#d9965c",
     "How do agents work with\npartners and tasks\nthey have never met?"),
]


def robot(ax, x, y, color, s=1.0):
    """A friendly robot with a visor, centred at (x, y)."""
    dark = "#2b3138"

    # Antenna and ear bolts
    ax.plot([x, x], [y + 0.2 * s, y + 0.29 * s], color=dark, lw=1.0 * s,
            solid_capstyle="round", zorder=5)
    ax.add_patch(Circle((x, y + 0.305 * s), 0.03 * s, fc=color, ec=dark,
                        lw=0.7 * s, zorder=6))
    for dx in (-0.165, 0.165):
        ax.add_patch(FancyBboxPatch(
            (x + dx * s - 0.022 * s, y + 0.08 * s), 0.044 * s, 0.07 * s,
            boxstyle=f"round,pad=0,rounding_size={0.015 * s}",
            fc=color, ec=dark, lw=0.7 * s, zorder=4,
        ))

    # Head and dark visor with glowing eyes
    ax.add_patch(FancyBboxPatch(
        (x - 0.15 * s, y + 0.02 * s), 0.3 * s, 0.19 * s,
        boxstyle=f"round,pad=0,rounding_size={0.07 * s}",
        fc="#f7f8fa", ec=dark, lw=1.0 * s, zorder=5,
    ))
    ax.add_patch(FancyBboxPatch(
        (x - 0.11 * s, y + 0.055 * s), 0.22 * s, 0.115 * s,
        boxstyle=f"round,pad=0,rounding_size={0.05 * s}",
        fc=dark, ec="none", zorder=6,
    ))
    for dx in (-0.048, 0.048):
        ax.add_patch(Ellipse((x + dx * s, y + 0.113 * s), 0.04 * s,
                             0.05 * s, fc=color, ec="none", zorder=7))
        ax.add_patch(Circle((x + dx * s + 0.008 * s, y + 0.124 * s),
                            0.007 * s, fc="white", ec="none", zorder=8))

    # Body with a chest light, and arms
    ax.add_patch(FancyBboxPatch(
        (x - 0.115 * s, y - 0.17 * s), 0.23 * s, 0.17 * s,
        boxstyle=f"round,pad=0,rounding_size={0.06 * s}",
        fc=color, ec=dark, lw=1.0 * s, zorder=5,
    ))
    ax.add_patch(Circle((x, y - 0.085 * s), 0.028 * s, fc="#fdf6d8",
                        ec=dark, lw=0.6 * s, zorder=6))
    for side in (-1, 1):
        ax.plot([x + side * 0.115 * s, x + side * 0.16 * s],
                [y - 0.06 * s, y - 0.12 * s], color=dark, lw=1.1 * s,
                solid_capstyle="round", zorder=4)


def world(ax, x, y, r, fill="#bcdcf2"):
    """A small globe for the environment, with continents and a highlight."""
    from matplotlib.patches import Polygon

    ax.add_patch(Circle((x, y), r, fc=fill, ec="#2b3138", lw=1.0,
                        zorder=4))
    land = "#8fc38d"
    shapes = [
        [(-0.55, 0.45), (-0.2, 0.62), (0.05, 0.42), (-0.1, 0.15),
         (-0.45, 0.1), (-0.65, 0.25)],
        [(0.15, -0.05), (0.5, 0.05), (0.62, -0.3), (0.35, -0.6),
         (0.12, -0.42)],
        [(-0.45, -0.25), (-0.2, -0.3), (-0.25, -0.6), (-0.5, -0.5)],
    ]
    for shape in shapes:
        ax.add_patch(Polygon(
            [(x + px * r, y + py * r) for px, py in shape], closed=True,
            fc=land, ec="none", zorder=5, joinstyle="round",
        ))
    ax.add_patch(Ellipse((x, y), 2 * r * 0.5, 2 * r, fc="none",
                         ec="#2b3138", lw=0.45, alpha=0.5, zorder=6))
    ax.plot([x - r, x + r], [y, y], color="#2b3138", lw=0.45, alpha=0.5,
            zorder=6)
    ax.add_patch(Ellipse((x - 0.42 * r, y + 0.5 * r), 0.35 * r, 0.18 * r,
                         angle=35, fc="white", ec="none", alpha=0.7,
                         zorder=7))


def arrow(ax, start, end, color=INK_2, rad=0.0, style="-|>", ls="-"):
    ax.add_patch(FancyArrowPatch(
        start, end, arrowstyle=style, mutation_scale=7, color=color,
        lw=0.9, linestyle=ls, connectionstyle=f"arc3,rad={rad}", zorder=4,
    ))


def scene_one_agent(ax, cx, cy):
    robot(ax, cx - 0.42, cy - 0.02, "#7fb3e0")
    world(ax, cx + 0.42, cy + 0.02, 0.2)
    arrow(ax, (cx - 0.22, cy + 0.14), (cx + 0.2, cy + 0.14), rad=-0.35)
    arrow(ax, (cx + 0.2, cy - 0.1), (cx - 0.22, cy - 0.1), rad=-0.35)
    ax.text(cx, cy + 0.36, "action", ha="center", fontsize=5.2, color=INK_2)
    ax.text(cx, cy - 0.37, "reward", ha="center", fontsize=5.2, color=INK_2)


def scene_coordinate(ax, cx, cy):
    robot(ax, cx - 0.5, cy - 0.02, "#7fb3e0")
    robot(ax, cx + 0.5, cy - 0.02, "#8cc58a")
    ax.scatter([cx], [cy + 0.02], marker="*", s=150, color="#e9b949",
               edgecolor=INK, linewidth=0.6, zorder=6)
    arrow(ax, (cx - 0.34, cy + 0.12), (cx - 0.1, cy + 0.04), rad=-0.3,
          ls=(0, (2, 1.5)))
    arrow(ax, (cx + 0.34, cy + 0.12), (cx + 0.1, cy + 0.04), rad=0.3,
          ls=(0, (2, 1.5)))


def diamond(ax, x, y, r, color):
    """A small symbol standing for a message."""
    from matplotlib.patches import Polygon

    ax.add_patch(Polygon(
        [(x, y + r), (x + r * 0.8, y), (x, y - r), (x - r * 0.8, y)],
        closed=True, fc=color, ec="#2b3138", lw=0.6, zorder=8,
    ))


def scene_communicate(ax, cx, cy):
    from matplotlib.patches import Polygon

    dark = "#2b3138"
    sx, lx, ry = cx - 0.48, cx + 0.48, cy - 0.17
    robot(ax, sx, ry, "#7fb3e0")
    robot(ax, lx, ry, "#8cc58a")

    # The speaker says a symbol
    bx, by = sx + 0.17, cy + 0.36
    ax.add_patch(FancyBboxPatch(
        (bx - 0.14, by - 0.095), 0.28, 0.19,
        boxstyle="round,pad=0.02,rounding_size=0.08",
        fc="white", ec=dark, lw=0.9, zorder=6,
    ))
    ax.add_patch(Polygon(
        [(bx - 0.07, by - 0.11), (bx + 0.01, by - 0.11),
         (bx - 0.05, by - 0.22)],
        closed=True, fc="white", ec=dark, lw=0.9, zorder=5,
    ))
    ax.add_patch(Rectangle((bx - 0.065, by - 0.12), 0.07, 0.02,
                           fc="white", ec="none", zorder=7))
    diamond(ax, bx, by, 0.06, "#2f64b8")

    # The listener hears it and wonders what it means
    tx, ty = lx - 0.17, cy + 0.36
    ax.add_patch(FancyBboxPatch(
        (tx - 0.21, ty - 0.095), 0.42, 0.19,
        boxstyle="round,pad=0.02,rounding_size=0.1",
        fc="white", ec=dark, lw=0.9, zorder=6,
    ))
    for dx, dy, r in [(0.04, -0.16, 0.024), (0.08, -0.21, 0.015)]:
        ax.add_patch(Circle((tx + dx, ty + dy), r, fc="white", ec=dark,
                            lw=0.7, zorder=6))
    diamond(ax, tx - 0.12, ty, 0.055, "#2f64b8")
    ax.text(tx + 0.01, ty - 0.005, "=", ha="center", va="center",
            fontsize=6.5, fontweight="bold", color=dark, zorder=8)
    ax.text(tx + 0.12, ty - 0.005, "?", ha="center", va="center",
            fontsize=7, fontweight="bold", color="#c0391f", zorder=8)

    # The message travels from speaker to listener
    arrow(ax, (sx + 0.22, ry - 0.02), (lx - 0.22, ry - 0.02),
          ls=(0, (2, 1.5)))


def scene_generalize(ax, cx, cy):
    robot(ax, cx - 0.55, cy - 0.04, "#7fb3e0")

    # New partners
    robot(ax, cx + 0.08, cy + 0.17, "#e3a0b5", s=0.6)
    robot(ax, cx + 0.08, cy - 0.25, "#c9b3e6", s=0.6)

    # A changed world
    world(ax, cx + 0.6, cy - 0.04, 0.15, fill="#f3e3cf")
    ax.text(cx + 0.6, cy + 0.22, "?", ha="center", va="center",
            fontsize=8, fontweight="bold", color="#c0391f", zorder=6)

    arrow(ax, (cx - 0.36, cy + 0.04), (cx - 0.06, cy + 0.17))
    arrow(ax, (cx - 0.36, cy - 0.1), (cx - 0.06, cy - 0.22))


SCENES = [scene_one_agent, scene_coordinate, scene_communicate,
          scene_generalize]


def main():
    fig = plt.figure(figsize=(5.5, 1.62))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 8.92)
    ax.set_ylim(0, 2.92)
    ax.set_aspect("equal")
    ax.axis("off")

    width, gap = 1.95, 0.33
    for i, (title, fill, accent, question) in enumerate(STAGES):
        x0 = 0.05 + i * (width + gap)
        cx = x0 + width / 2

        # Card, number badge and title
        ax.add_patch(FancyBboxPatch(
            (x0, 0.05), width, 2.8,
            boxstyle="round,pad=0,rounding_size=0.16",
            fc=fill, ec=accent, lw=0.8, zorder=1,
        ))
        ax.add_patch(Circle((cx, 2.6), 0.14, fc=accent, ec="none",
                            zorder=3))
        ax.text(cx, 2.6, str(i + 1), ha="center", va="center", fontsize=7.5,
                color="white", fontweight="bold", zorder=4)
        ax.text(cx, 2.3, title, ha="center", va="center", fontsize=8.2,
                fontweight="bold", color=INK)

        # Icon scene and the stage's question
        SCENES[i](ax, cx, 1.55)
        ax.text(cx, 0.55, question, ha="center", va="center", fontsize=6.3,
                color=INK, linespacing=1.25)

        # Arrow to the next stage
        if i < len(STAGES) - 1:
            ax.add_patch(FancyArrowPatch(
                (x0 + width + 0.04, 1.5), (x0 + width + gap - 0.04, 1.5),
                arrowstyle="-|>", mutation_scale=8, color="#8b7fb8", lw=1.2,
                zorder=2,
            ))

    fig.savefig("/home/claude/paper/journey.pdf")
    fig.savefig("/home/claude/paper/journey.png", dpi=300)


if __name__ == "__main__":
    main()
