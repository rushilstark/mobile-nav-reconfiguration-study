#!/usr/bin/env python3
"""
Generates dark-mode (black + lime-green) PNG charts tailored specifically
to blend seamlessly into the user's dark Canva/Slides presentation template.
"""

import os
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
    "figure.facecolor": "#000000",
    "axes.facecolor": "#141414",
    "axes.edgecolor": "#333333",
    "axes.labelcolor": "#e5e5e5",
    "xtick.color": "#a3a3a3",
    "ytick.color": "#a3a3a3",
    "text.color": "#ffffff",
    "grid.color": "#262626",
    "grid.linestyle": "--",
    "grid.linewidth": 0.8,
})

LIME = "#d2f980"
RED = "#ff5c5c"
CYAN = "#5ce1e6"
AMBER = "#fbbf24"


def main():
    os.makedirs("slides/dark_charts", exist_ok=True)
    with open("data/study_dataset_n24.json", "r") as f:
        trials = json.load(f)
    with open("data/analysis_results.json", "r") as f:
        res = json.load(f)

    # 1. Adaptation Curve + Habit Slips
    trial_nums = np.arange(1, 61)
    mean_mts, sd_mts, slip_pcts = [], [], []
    for t_num in trial_nums:
        sub = [t for t in trials if t["trial_number"] == t_num]
        corr = [t["movement_time"] for t in sub if t["outcome"] == "CORRECT"]
        use = corr if corr else [t["movement_time"] for t in sub]
        mean_mts.append(np.mean(use))
        sd_mts.append(np.std(use, ddof=1) if len(use) > 1 else 0)
        slips = [t for t in sub if t["outcome"] == "HABITUATION_SLIP"]
        slip_pcts.append((len(slips) / len(sub)) * 100.0)

    mean_mts = np.array(mean_mts)
    sd_mts = np.array(sd_mts)
    slip_pcts = np.array(slip_pcts)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.2, 5.2), sharex=True, gridspec_kw={"height_ratios": [2.1, 1.0], "hspace": 0.14})
    for ax in (ax1, ax2):
        ax.axvline(30.5, color=RED, linestyle="--", linewidth=1.8, zorder=3)
        ax.grid(True, axis="y", zorder=0)

    ax1.fill_between(trial_nums, mean_mts - sd_mts, mean_mts + sd_mts, color=LIME, alpha=0.14)
    ax1.plot(trial_nums, mean_mts, color=LIME, linewidth=2.3, marker="o", markersize=3.5, markerfacecolor="#000000", label="Mean Tap Time (ms)")
    ax1.text(14, 1340, "Baseline (Layout A)", color="#a3a3a3", fontsize=9.5, fontweight="bold", ha="center")
    ax1.text(34.5, 1340, "Swap", color=RED, fontsize=9.5, fontweight="bold", ha="center")
    ax1.text(49.5, 1340, "Adapted (Layout B)", color=CYAN, fontsize=9.5, fontweight="bold", ha="center")
    ax1.annotate("Swap at Trial 31\n1024 ms (+132%)", xy=(31, mean_mts[30]), xytext=(46, 1140),
                 arrowprops=dict(arrowstyle="->", color=RED, lw=1.4), fontsize=9, fontweight="bold", color=RED, ha="center")
    ax1.set_ylim(180, 1420)
    ax1.set_ylabel("Tap Time (ms)", fontsize=10, fontweight="bold")
    ax1.set_title("Tap Time & Habit Slips Before vs. After Swap (N = 24)", fontsize=11.5, fontweight="bold", pad=10)

    bar_colors = ["#525252" if t <= 30 else (RED if t <= 38 else AMBER) for t in trial_nums]
    ax2.bar(trial_nums, slip_pcts, width=0.72, color=bar_colors, zorder=2)
    ax2.set_ylim(0, 105)
    ax2.set_xlim(0.5, 60.5)
    ax2.set_ylabel("Habit Slips (%)", fontsize=10, fontweight="bold", color=RED)
    ax2.set_xlabel("Trial Number", fontsize=10, fontweight="bold")
    ax2.text(40, 74, "87.5% tapped the old slot on Trial 31", color=RED, fontsize=9, fontweight="bold")

    fig.savefig("slides/dark_charts/chart1_adaptation.png", dpi=260, bbox_inches="tight", facecolor="#000000")
    plt.close(fig)

    # 2. Fitts's Law Collapse
    fig, ax = plt.subplots(figsize=(7.6, 4.6))
    rng = np.random.default_rng(42)
    base = [t for t in trials if t["phase"] == "baseline" and t["outcome"] == "CORRECT"]
    reconfig = [t for t in trials if t["phase"] == "reconfiguration" and t["outcome"] == "CORRECT"]
    adapted = [t for t in trials if t["trial_number"] >= 45 and t["outcome"] == "CORRECT"]

    fb = res["fitts_law_models"]["baseline"]
    fa = res["fitts_law_models"]["adapted"]
    fr = res["fitts_law_models"]["reconfiguration"]

    for sub, col, mk, lbl, mod, ls in [
        (base, LIME, "o", f"Baseline (R²={fb['r2']:.2f}, TP={fb['throughput']} bps)", fb, "-"),
        (adapted, CYAN, "s", f"Adapted (R²={fa['r2']:.2f}, TP={fa['throughput']} bps)", fa, "--"),
    ]:
        ids = np.array([t["index_of_difficulty"] for t in sub])
        mts = np.array([t["movement_time"] for t in sub])
        ax.scatter(ids + rng.normal(0, 0.02, len(ids)), mts, color=col, alpha=0.32, s=20, marker=mk)
        xl = np.linspace(ids.min() - 0.1, ids.max() + 0.1, 40)
        ax.plot(xl, mod["a"] + mod["b"] * xl, color=col, linestyle=ls, linewidth=2.6, label=lbl)

    r_ids = np.array([t["index_of_difficulty"] for t in reconfig])
    r_mts = np.array([t["movement_time"] for t in reconfig])
    ax.scatter(r_ids + rng.normal(0, 0.025, len(r_ids)), r_mts, color=RED, alpha=0.5, s=26, marker="^",
               label=f"Right After Swap (Fitts Collapse: R²={fr['r2']:.2f})")
    ax.axhline(np.mean(r_mts), color=RED, linestyle=":", linewidth=1.6)
    ax.set_xlim(1.3, 4.0)
    ax.set_ylim(180, 1420)
    ax.grid(True, zorder=0)
    ax.set_xlabel("Task Difficulty — Fitts ID (bits)", fontsize=10, fontweight="bold")
    ax.set_ylabel("Tap Time (ms)", fontsize=10, fontweight="bold")
    ax.set_title("Fitts's Law Fit: Ballistic Pointing Breaks Down at Swap", fontsize=11.5, fontweight="bold", pad=10)
    ax.legend(loc="upper left", facecolor="#141414", edgecolor="#333333", fontsize=8.8)

    fig.savefig("slides/dark_charts/chart2_fitts.png", dpi=260, bbox_inches="tight", facecolor="#000000")
    plt.close(fig)

    # 3. Thumb Reach Zones + Unlearning Decay
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.8, 4.2))
    zones = ["comfort", "reach", "stretch"]
    z_labels = ["Comfort\n(Near Thumb)", "Reach\n(Far Bottom)", "Stretch\n(Top Bar)"]
    z_cols = [LIME, AMBER, RED]
    z_means = [res["ergonomic_reach_zones"][z]["mean_mt"] for z in zones]
    z_sds = [res["ergonomic_reach_zones"][z]["sd_mt"] for z in zones]

    bars = ax1.bar(z_labels, z_means, yerr=z_sds, capsize=4, color=z_cols, width=0.52, edgecolor="#000000", error_kw=dict(ecolor="#ffffff", lw=1.2))
    ax1.grid(True, axis="y", zorder=0)
    ax1.set_ylim(0, 1180)
    ax1.set_ylabel("Tap Time (ms ± SD)", fontsize=9.5, fontweight="bold")
    ax1.set_title("Cost by Thumb Zone\n(ANOVA p < 0.001)", fontsize=10.5, fontweight="bold")
    for b, m, s in zip(bars, z_means, z_sds):
        ax1.text(b.get_x() + b.get_width() / 2, m + s + 25, f"{m:.0f} ms", ha="center", va="bottom", fontsize=9, fontweight="bold", color="#ffffff")

    # Right subplot: Exponential unlearning curve
    disp = []
    for t_num in range(31, 61):
        sub = [t for t in trials if t["trial_number"] == t_num and t["target_id"] in ("search", "activity")]
        if sub:
            slips = [t for t in sub if t["outcome"] == "HABITUATION_SLIP"]
            disp.append((t_num - 30, (len(slips) / len(sub)) * 100.0))
    xt = np.array([d[0] for d in disp])
    ys = np.array([d[1] for d in disp])

    ak = res["adaptation_kinetics"]
    xs = np.linspace(1, 30, 120)
    yf = ak["fitted_e_inf"] + (ak["fitted_e0"] - ak["fitted_e_inf"]) * np.exp(-ak["estimated_decay_constant"] * (xs - 1))

    ax2.scatter(xt, ys, color=RED, s=42, zorder=4, label="Actual Slip %")
    ax2.plot(xs, yf, color=CYAN, linewidth=2.3, zorder=3, label="Decay Fit")
    ax2.axvline(1 + ak["half_life_trials"], color=LIME, linestyle="--", linewidth=1.5)
    ax2.text(1 + ak["half_life_trials"] + 0.8, 62, f"Half-life:\n{ak['half_life_trials']} trials", color=LIME, fontsize=9, fontweight="bold")
    ax2.axvline(1 + ak["trials_to_95pct_recovery"], color=AMBER, linestyle=":", linewidth=1.4)
    ax2.text(1 + ak["trials_to_95pct_recovery"] + 0.7, 32, f"95% adapted:\n~{ak['trials_to_95pct_recovery']} trials", color=AMBER, fontsize=8.5, fontweight="bold")
    ax2.set_ylim(-4, 102)
    ax2.set_xlim(0.2, 30.8)
    ax2.grid(True, zorder=0)
    ax2.set_xlabel("Trials After Swap", fontsize=9.5, fontweight="bold")
    ax2.set_ylabel("Habit Slips (%)", fontsize=9.5, fontweight="bold")
    ax2.set_title("How Fast Users Unlearn the Habit", fontsize=10.5, fontweight="bold")
    ax2.legend(loc="upper right", facecolor="#141414", edgecolor="#333333", fontsize=8.5)

    plt.tight_layout()
    fig.savefig("slides/dark_charts/chart3_zones_and_decay.png", dpi=260, bbox_inches="tight", facecolor="#000000")
    plt.close(fig)
    print("Generated dark-mode template charts in slides/dark_charts/.")


if __name__ == "__main__":
    main()
