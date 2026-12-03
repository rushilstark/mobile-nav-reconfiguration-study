#!/usr/bin/env python3
"""
Generates two clean dark-mode PNG diagrams (Instagram Layout Swap & 3-Phase Protocol)
matching the user's black + lime-green presentation template.
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Helvetica"]


def draw_box(ax, x, y, w, h, fc="#1c1c1c", ec="#333333", lw=1.2, r=0.35):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=fc, edgecolor=ec, linewidth=lw
    )
    ax.add_patch(patch)


def make_swap_diagram():
    fig, ax = plt.subplots(figsize=(7.8, 4.3), facecolor="#000000")
    ax.set_facecolor("#000000")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis("off")

    # Layout A card
    draw_box(ax, 0.2, 3.05, 9.6, 2.35, fc="#141414", ec="#2e2e2e", lw=1.2, r=0.28)
    ax.text(0.55, 5.02, "BEFORE: Classic Layout A (Muscle Memory Built Here)", color="#d2f980", fontsize=11.5, fontweight="bold")
    ax.text(0.55, 4.62, "Search & Activity sit in the bottom bar — users tap them on autopilot.", color="#b5b5b5", fontsize=9.8)

    slots_a = [
        ("1. Home", "#1f1f1f", "#3a3a3a", "#e5e5e5"),
        ("2. Search", "#182810", "#d2f980", "#d2f980"),
        ("3. Create", "#1f1f1f", "#3a3a3a", "#e5e5e5"),
        ("4. Activity", "#182810", "#d2f980", "#d2f980"),
        ("5. Profile", "#1f1f1f", "#3a3a3a", "#e5e5e5"),
    ]
    for i, (lbl, fc, ec, tc) in enumerate(slots_a):
        bx = 0.55 + i * 1.82
        draw_box(ax, bx, 3.32, 1.66, 0.98, fc=fc, ec=ec, lw=1.6, r=0.18)
        ax.text(bx + 0.83, 3.81, lbl, color=tc, fontsize=10, fontweight="bold", ha="center", va="center")

    # Downward Swap Arrow
    ax.annotate("", xy=(5.0, 2.52), xytext=(5.0, 2.98),
                arrowprops=dict(arrowstyle="->", color="#ff5c5c", lw=2.5))
    ax.text(5.25, 2.75, "Unannounced App Update (Trial 31)", color="#ff5c5c", fontsize=10, fontweight="bold", va="center")

    # Layout B card
    draw_box(ax, 0.2, 0.15, 9.6, 2.35, fc="#141414", ec="#4b2020", lw=1.4, r=0.28)
    ax.text(0.55, 2.12, "AFTER: Reels & Shop Swap (Search & Activity Pushed to Top)", color="#ff5c5c", fontsize=11.5, fontweight="bold")
    ax.text(0.55, 1.72, "Users aiming for Search or Activity instinctively tap Reels / Shop instead.", color="#b5b5b5", fontsize=9.8)

    slots_b = [
        ("1. Home", "#1f1f1f", "#3a3a3a", "#e5e5e5"),
        ("2. Reels  ⚡", "#2d1414", "#ff5c5c", "#ff8a8a"),
        ("3. Create", "#1f1f1f", "#3a3a3a", "#e5e5e5"),
        ("4. Shop  ⚡", "#2d1414", "#ff5c5c", "#ff8a8a"),
        ("5. Profile", "#1f1f1f", "#3a3a3a", "#e5e5e5"),
    ]
    for i, (lbl, fc, ec, tc) in enumerate(slots_b):
        bx = 0.55 + i * 1.82
        draw_box(ax, bx, 0.42, 1.66, 0.98, fc=fc, ec=ec, lw=1.6, r=0.18)
        ax.text(bx + 0.83, 0.91, lbl, color=tc, fontsize=10, fontweight="bold", ha="center", va="center")

    fig.savefig("slides/dark_charts/diagram_swap.png", dpi=260, bbox_inches="tight", facecolor="#000000")
    plt.close(fig)


def make_protocol_diagram():
    fig, ax = plt.subplots(figsize=(9.2, 3.6), facecolor="#000000")
    ax.set_facecolor("#000000")
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 4.4)
    ax.axis("off")

    steps = [
        (0.2, "#d2f980", "1. Build Habit", "Trials 1 – 30",
         "Tap targets on Classic\nLayout A.\n\nSets baseline speed &\nFitts's Law fit."),
        (4.3, "#ff5c5c", "2. Sudden Swap", "Trials 31 – 38",
         "Bar switches to Layout B\nwithout warning.\n\nCatches muscle-memory\nhabit slips live."),
        (8.4, "#5ce1e6", "3. Adaptation", "Trials 39 – 60",
         "Keep tapping under the\nnew layout.\n\nMeasures unlearning rate\n& top-bar slowdown."),
    ]

    for idx, (x, col, title, sub, body) in enumerate(steps):
        draw_box(ax, x, 0.3, 3.4, 3.8, fc="#161616", ec=col, lw=1.6, r=0.28)
        draw_box(ax, x + 0.25, 3.25, 1.8, 0.52, fc=col, ec=col, lw=1.0, r=0.18)
        ax.text(x + 1.15, 3.51, sub, color="#000000", fontsize=10, fontweight="bold", ha="center", va="center")
        ax.text(x + 0.28, 2.75, title, color="#ffffff", fontsize=13, fontweight="bold")
        ax.text(x + 0.28, 2.35, body, color="#c4c4c4", fontsize=10.2, va="top", linespacing=1.4)

        if idx < 2:
            ax.annotate("", xy=(x + 4.02, 2.2), xytext=(x + 3.48, 2.2),
                        arrowprops=dict(arrowstyle="->", color="#d2f980", lw=2.4))

    fig.savefig("slides/dark_charts/diagram_protocol.png", dpi=260, bbox_inches="tight", facecolor="#000000")
    plt.close(fig)


if __name__ == "__main__":
    os.makedirs("slides/dark_charts", exist_ok=True)
    make_swap_diagram()
    make_protocol_diagram()
    print("Generated swap and protocol diagrams.")
