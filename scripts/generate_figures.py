#!/usr/bin/env python3
"""
Publication-Quality Figure Generator (300 DPI PNG + Vector SVG)
Uses Matplotlib to render ACM/IEEE-grade figures directly from empirical study data.
"""

import os
import json
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
from scipy.optimize import curve_fit

# Clean academic styling
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
    "axes.edgecolor": "#cbd5e1",
    "axes.linewidth": 0.9,
    "grid.color": "#e2e8f0",
    "grid.linestyle": "--",
    "grid.linewidth": 0.7,
    "figure.facecolor": "#ffffff",
    "axes.facecolor": "#ffffff",
})


def load_data():
    with open("data/study_dataset_n24.json", "r") as f:
        trials = json.load(f)
    with open("data/analysis_results.json", "r") as f:
        results = json.load(f)
    return trials, results


def fig1_adaptation_curve(trials, results, out_dir):
    trial_nums = np.arange(1, 61)
    mean_mts, sd_mts, slip_pcts = [], [], []

    for t_num in trial_nums:
        subset = [t for t in trials if t["trial_number"] == t_num]
        corr_mts = [t["movement_time"] for t in subset if t["outcome"] == "CORRECT"]
        all_mts = [t["movement_time"] for t in subset]
        use_mts = corr_mts if corr_mts else all_mts
        mean_mts.append(np.mean(use_mts))
        sd_mts.append(np.std(use_mts, ddof=1) if len(use_mts) > 1 else 0)
        slips = [t for t in subset if t["outcome"] == "HABITUATION_SLIP"]
        slip_pcts.append((len(slips) / len(subset)) * 100.0)

    mean_mts = np.array(mean_mts)
    sd_mts = np.array(sd_mts)
    slip_pcts = np.array(slip_pcts)

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(9.5, 6.0), sharex=True,
        gridspec_kw={"height_ratios": [2.25, 1.0], "hspace": 0.14}
    )

    # Shaded phase backgrounds
    for ax in (ax1, ax2):
        ax.axvspan(0.5, 30.5, color="#eff6ff", alpha=0.65, zorder=0)
        ax.axvspan(30.5, 38.5, color="#fef2f2", alpha=0.80, zorder=0)
        ax.axvspan(38.5, 60.5, color="#ecfdf5", alpha=0.65, zorder=0)
        ax.axvline(30.5, color="#dc2626", linestyle="--", linewidth=1.8, zorder=3)
        ax.grid(True, axis="y", zorder=1)

    # Top panel: Movement Time +/- SD
    ax1.fill_between(
        trial_nums, mean_mts - sd_mts, mean_mts + sd_mts,
        color="#2563eb", alpha=0.16, label="± 1 SD Band", zorder=2
    )
    ax1.plot(
        trial_nums, mean_mts, color="#1d4ed8", linewidth=2.2,
        marker="o", markersize=3.8, markerfacecolor="#ffffff", markeredgewidth=1.4,
        label="Mean Movement Time (MT)", zorder=4
    )

    # Phase headers
    ax1.text(14.0, 1415, "Phase 1: Baseline Habituation\n(Classic Layout A)", ha="center", va="top", fontsize=9.5, fontweight="bold", color="#1e40af")
    ax1.text(34.5, 1415, "Phase 2:\nSwap", ha="center", va="top", fontsize=9.0, fontweight="bold", color="#b91c1c")
    ax1.text(49.5, 1415, "Phase 3: Motor Adaptation\n(Reels Layout B)", ha="center", va="top", fontsize=9.5, fontweight="bold", color="#047857")

    # Callout annotations
    ax1.annotate(
        "Swap Event\n(Trial 31)", xy=(30.5, 1080), xytext=(22.0, 1030),
        arrowprops=dict(arrowstyle="->", color="#dc2626", lw=1.3),
        fontsize=8.5, fontweight="bold", color="#b91c1c", ha="center",
        bbox=dict(boxstyle="round,pad=0.2", fc="#ffffff", ec="#fca5a5", lw=0.8)
    )
    ax1.annotate(
        f"Baseline: {results['descriptive']['baseline']['mean_mt']} ms",
        xy=(15, 442), xytext=(15, 215),
        arrowprops=dict(arrowstyle="->", color="#1d4ed8", lw=1.1),
        fontsize=8.5, fontweight="bold", color="#1e3a8a", ha="center",
        bbox=dict(boxstyle="round,pad=0.25", fc="#ffffff", ec="#93c5fd", lw=0.8)
    )
    ax1.annotate(
        f"Reconfig Mean: {results['descriptive']['immediate_reconfiguration']['mean_mt']} ms (+132%)",
        xy=(33.5, mean_mts[33]), xytext=(49.5, 1185),
        arrowprops=dict(arrowstyle="->", color="#dc2626", lw=1.1),
        fontsize=8.5, fontweight="bold", color="#991b1b", ha="center",
        bbox=dict(boxstyle="round,pad=0.25", fc="#ffffff", ec="#fca5a5", lw=0.8)
    )

    ax1.set_ylim(150, 1470)
    ax1.set_ylabel("Movement Time (ms)", fontsize=10.5, fontweight="bold", color="#0f172a")
    ax1.set_title("Trial-by-Trial Motor Performance Across Interface Reconfiguration (N = 24)", fontsize=12, fontweight="bold", pad=12, color="#0f172a")
    ax1.legend(loc="upper left", bbox_to_anchor=(0.01, 0.80), frameon=True, facecolor="#ffffff", edgecolor="#cbd5e1", fontsize=8.5)

    # Bottom panel: Habituation Slip %
    bar_colors = ["#94a3b8" if t <= 30 else ("#ef4444" if t <= 38 else "#f97316") for t in trial_nums]
    ax2.bar(trial_nums, slip_pcts, width=0.72, color=bar_colors, alpha=0.88, zorder=3)
    ax2.set_ylim(0, 108)
    ax2.set_xlim(0.5, 60.5)
    ax2.set_ylabel("Habit Slips (%)", fontsize=10, fontweight="bold", color="#991b1b")
    ax2.set_xlabel("Trial Number (Chronological Sequence)", fontsize=10.5, fontweight="bold", color="#0f172a")
    ax2.annotate(
        f"Peak Slip Rate: {results['adaptation_kinetics']['peak_slip_pct']}% (Trial 31)",
        xy=(31, slip_pcts[30]), xytext=(42.5, 76),
        arrowprops=dict(arrowstyle="->", color="#b91c1c", lw=1.1),
        fontsize=8.5, fontweight="bold", color="#991b1b",
        bbox=dict(boxstyle="round,pad=0.2", fc="#ffffff", ec="#fca5a5", lw=0.8)
    )

    for ext in ("png", "svg"):
        fig.savefig(os.path.join(out_dir, f"fig1_adaptation_curve.{ext}"), dpi=300, bbox_inches="tight")
    plt.close(fig)


def fig2_fitts_regression(trials, results, out_dir):
    fig, ax = plt.subplots(figsize=(8.4, 5.0))

    base = [t for t in trials if t["phase"] == "baseline" and t["outcome"] == "CORRECT"]
    reconfig = [t for t in trials if t["phase"] == "reconfiguration" and t["outcome"] == "CORRECT"]
    adapted = [t for t in trials if t["trial_number"] >= 45 and t["outcome"] == "CORRECT"]

    # Jitter ID slightly for visual legibility without altering regression lines
    rng = np.random.default_rng(42)

    def plot_group(subset, color, marker, label, model_info, ls="-"):
        ids = np.array([t["index_of_difficulty"] for t in subset])
        mts = np.array([t["movement_time"] for t in subset])
        jittered_ids = ids + rng.normal(0, 0.02, size=len(ids))
        ax.scatter(jittered_ids, mts, color=color, alpha=0.35, s=22, marker=marker, edgecolors="none", zorder=2)

        x_line = np.linspace(max(1.2, ids.min() - 0.1), min(4.2, ids.max() + 0.1), 50)
        y_line = model_info["a"] + model_info["b"] * x_line
        eq_label = (
            f"{label}: MT = {model_info['a']:.0f} + {model_info['b']:.0f}·ID "
            f"(R²={model_info['r2']:.2f}, TP={model_info['throughput']:.2f} bps)"
        )
        ax.plot(x_line, y_line, color=color, linestyle=ls, linewidth=2.5, label=eq_label, zorder=4)

    fb = results["fitts_law_models"]["baseline"]
    fr = results["fitts_law_models"]["reconfiguration"]
    fa = results["fitts_law_models"]["adapted"]

    plot_group(base, "#2563eb", "o", "Baseline (Layout A)", fb, "-")
    plot_group(adapted, "#059669", "s", "Adapted (Layout B)", fa, "--")

    # Scatter reconfig points separately so negative collapsed slope stays readable
    r_ids = np.array([t["index_of_difficulty"] for t in reconfig])
    r_mts = np.array([t["movement_time"] for t in reconfig])
    ax.scatter(
        r_ids + rng.normal(0, 0.025, size=len(r_ids)), r_mts,
        color="#dc2626", alpha=0.45, s=28, marker="^",
        label=f"Reconfiguration Swap (Model Collapse: R²={fr['r2']:.2f}, Mean={np.mean(r_mts):.0f} ms)",
        zorder=3
    )

    ax.axhline(np.mean(r_mts), color="#dc2626", linestyle=":", linewidth=1.6, alpha=0.85)

    ax.set_xlim(1.3, 4.1)
    ax.set_ylim(180, 1450)
    ax.grid(True, zorder=0)
    ax.set_xlabel("Shannon Index of Difficulty, ID = log₂(D / W + 1) [bits]", fontsize=10.5, fontweight="bold", color="#0f172a")
    ax.set_ylabel("Movement Time (ms)", fontsize=10.5, fontweight="bold", color="#0f172a")
    ax.set_title("Fitts's Law Pointing Regression & Throughput Breakdown", fontsize=12, fontweight="bold", pad=10, color="#0f172a")
    ax.legend(loc="upper left", frameon=True, facecolor="#ffffff", edgecolor="#cbd5e1", fontsize=8.5)

    plt.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(out_dir, f"fig2_fitts_regression.{ext}"), dpi=300, bbox_inches="tight")
    plt.close(fig)


def fig3_ergonomic_zones(trials, results, out_dir):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 4.4))

    # Left panel: Ergonomic Thumb Reach Zones (Steady state)
    zones = ["comfort", "reach", "stretch"]
    labels = ["Comfort Zone\n(Near Thumb)", "Reach Zone\n(Far Bottom)", "Stretch Zone\n(Top Header)"]
    colors = ["#10b981", "#f59e0b", "#ef4444"]
    z_stats = results["ergonomic_reach_zones"]

    means = [z_stats[z]["mean_mt"] for z in zones]
    sds = [z_stats[z]["sd_mt"] for z in zones]
    errs = [z_stats[z]["error_rate_pct"] for z in zones]

    bars1 = ax1.bar(labels, means, yerr=sds, capsize=5, color=colors, alpha=0.88, width=0.55, edgecolor="#0f172a", linewidth=0.7, zorder=3)
    ax1.grid(True, axis="y", zorder=0)
    ax1.set_ylim(0, 1180)
    ax1.set_ylabel("Mean Movement Time (ms ± SD)", fontsize=10, fontweight="bold", color="#0f172a")
    anova = results["hypothesis_tests"]["H4_ergonomic_anova"]
    ax1.set_title(f"Thumb Reach Zone Cost\nANOVA: F({anova['df_between']}, {anova['df_within']}) = {anova['F']}, p {anova['p_formatted']}", fontsize=10.5, fontweight="bold", color="#0f172a")

    for bar, m, sd, err in zip(bars1, means, sds, errs):
        ax1.text(bar.get_x() + bar.get_width() / 2, m + sd + 28, f"{m:.1f} ms\n({err:.1f}% err)", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#0f172a")

    # Right panel: Bottom-Bar Recovery vs Top-Bar Relocation Penalty
    desc = results["descriptive"]
    cats = ["Baseline\n(Layout A)", "Adapted\n(Bottom Bar)", "Adapted\n(Top Header)", "Immediate\nSwap"]
    c_means = [
        desc["baseline"]["mean_mt"],
        desc["adapted_plateau"]["bottom_bar_mean_mt"],
        desc["adapted_plateau"]["top_bar_mean_mt"],
        desc["immediate_reconfiguration"]["mean_mt"],
    ]
    c_sds = [
        desc["baseline"]["sd_mt"],
        desc["adapted_plateau"]["bottom_bar_sd_mt"],
        desc["adapted_plateau"]["top_bar_sd_mt"],
        desc["immediate_reconfiguration"]["sd_mt"],
    ]
    c_colors = ["#3b82f6", "#10b981", "#f97316", "#ef4444"]

    bars2 = ax2.bar(cats, c_means, yerr=c_sds, capsize=5, color=c_colors, alpha=0.88, width=0.55, edgecolor="#0f172a", linewidth=0.7, zorder=3)
    ax2.grid(True, axis="y", zorder=0)
    ax2.set_ylim(0, 1220)
    ax2.set_ylabel("Mean Movement Time (ms ± SD)", fontsize=10, fontweight="bold", color="#0f172a")
    ax2.set_title("Adapted Recovery vs. Top-Bar Penalty\n(Bottom Bar Recovers; Top Header Penalized)", fontsize=10.5, fontweight="bold", color="#0f172a")

    for bar, m, sd in zip(bars2, c_means, c_sds):
        ax2.text(bar.get_x() + bar.get_width() / 2, m + sd + 26, f"{m:.1f} ms", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#0f172a")

    plt.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(out_dir, f"fig3_ergonomic_zones.{ext}"), dpi=300, bbox_inches="tight")
    plt.close(fig)


def fig4_unlearning_kinetics(trials, results, out_dir):
    # Filter displaced targets ('search', 'activity') across trials 31..60
    disp_points = []
    for t_num in range(31, 61):
        sub = [t for t in trials if t["trial_number"] == t_num and t["target_id"] in ("search", "activity")]
        if sub:
            slips = [t for t in sub if t["outcome"] == "HABITUATION_SLIP"]
            disp_points.append((t_num - 30, (len(slips) / len(sub)) * 100.0))

    x_trials = np.array([p[0] for p in disp_points], dtype=float)
    y_slips = np.array([p[1] for p in disp_points], dtype=float)

    ak = results["adaptation_kinetics"]
    e0 = ak["fitted_e0"]
    e_inf = ak["fitted_e_inf"]
    lam = ak["estimated_decay_constant"]
    t_half = ak["half_life_trials"]
    t_95 = ak["trials_to_95pct_recovery"]

    x_smooth = np.linspace(1, 30, 150)
    y_fit = e_inf + (e0 - e_inf) * np.exp(-lam * (x_smooth - 1))

    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    ax.scatter(x_trials, y_slips, color="#ef4444", s=52, zorder=4, label="Empirical Slip Rate (Displaced Utilities)", edgecolor="#7f1d1d", linewidth=0.8)
    ax.plot(x_smooth, y_fit, color="#1d4ed8", linewidth=2.5, zorder=3, label=f"Exponential Fit: E(t) = {e_inf:.1f} + ({e0:.1f} − {e_inf:.1f})·e^(−{lam:.3f}t)")

    # Half-life marker
    half_x = 1 + t_half
    half_y = e_inf + (e0 - e_inf) * 0.5
    ax.axvline(half_x, color="#059669", linestyle="--", linewidth=1.5, zorder=2)
    ax.scatter([half_x], [half_y], color="#059669", s=70, zorder=5)
    ax.annotate(
        f"Half-Life t½ = {t_half:.2f} trials\n(50% Habit Extinguished)",
        xy=(half_x, half_y), xytext=(half_x + 3.2, half_y + 12),
        arrowprops=dict(arrowstyle="->", color="#059669", lw=1.2),
        fontsize=8.8, fontweight="bold", color="#065f46",
        bbox=dict(boxstyle="round,pad=0.3", fc="#ecfdf5", ec="#6ee7b7", lw=0.9)
    )

    # 95% recovery marker
    rec_x = 1 + t_95
    ax.axvline(rec_x, color="#7c3aed", linestyle=":", linewidth=1.5, zorder=2)
    ax.text(rec_x + 0.5, 36, f"95% Recovery\n(~{t_95:.1f} trials)", fontsize=8.5, fontweight="bold", color="#5b21b6")

    ax.set_xlim(0.2, 30.8)
    ax.set_ylim(-3, 102)
    ax.grid(True, zorder=0)
    ax.set_xlabel("Trials Post-Reconfiguration (t)", fontsize=10.5, fontweight="bold", color="#0f172a")
    ax.set_ylabel("Habituation Slip Rate (%)", fontsize=10.5, fontweight="bold", color="#0f172a")
    ax.set_title("Motor Schema Unlearning Kinetics Following Layout Reconfiguration", fontsize=11.5, fontweight="bold", pad=10, color="#0f172a")
    ax.legend(loc="upper right", frameon=True, facecolor="#ffffff", edgecolor="#cbd5e1", fontsize=8.5)

    plt.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(out_dir, f"fig4_unlearning_kinetics.{ext}"), dpi=300, bbox_inches="tight")
    plt.close(fig)


def main():
    out_dir = "paper/figures"
    os.makedirs(out_dir, exist_ok=True)
    trials, results = load_data()

    fig1_adaptation_curve(trials, results, out_dir)
    fig2_fitts_regression(trials, results, out_dir)
    fig3_ergonomic_zones(trials, results, out_dir)
    fig4_unlearning_kinetics(trials, results, out_dir)
    print("Generated all 4 publication figures (PNG + SVG) in paper/figures/.")


if __name__ == "__main__":
    main()
