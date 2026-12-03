#!/usr/bin/env python3
"""
Analyzes real human CSV exports collected from participants in data/pilot/*.csv,
computes descriptive metrics (mean, median, SD), bottom-bar habit redirects,
zone medians, Fitts's Law slope, paired t-test, and generates both paper and dark slide charts.
"""

import csv
import glob
import json
import os
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def analyze_pilot(folder="data/pilot", out_json="data/pilot_results.json"):
    files = sorted(glob.glob(os.path.join(folder, "*.csv")))
    if not files:
        print(f"No CSV files found in {folder}/.")
        return None

    all_rows = []
    for fpath in files:
        with open(fpath, "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                all_rows.append(row)

    participants = sorted(list(set(r["ParticipantID"] for r in all_rows)))
    p_base, p_reconfig, p_adapt = [], [], []
    p_base_med, p_reconfig_med, p_adapt_med = [], [], []

    for pid in participants:
        rows = [r for r in all_rows if r["ParticipantID"] == pid]
        b = [float(r["MovementTime_ms"]) for r in rows if r["Block"] == "baseline" and r["Outcome"] == "CORRECT"]
        rec = [float(r["MovementTime_ms"]) for r in rows if r["Block"] == "reconfiguration" and r["Outcome"] == "CORRECT"]
        adp = [float(r["MovementTime_ms"]) for r in rows if r["Block"] == "adaptation" and r["Outcome"] == "CORRECT"]

        if b:
            p_base.append(float(np.mean(b)))
            p_base_med.append(float(np.median(b)))
        if rec:
            p_reconfig.append(float(np.mean(rec)))
            p_reconfig_med.append(float(np.median(rec)))
        if adp:
            p_adapt.append(float(np.mean(adp)))
            p_adapt_med.append(float(np.median(adp)))

    phase_summary = {}
    for b_name in ["baseline", "reconfiguration", "adaptation"]:
        sub = [r for r in all_rows if r["Block"] == b_name]
        corr = [float(r["MovementTime_ms"]) for r in sub if r["Outcome"] == "CORRECT"]
        errs = [r for r in sub if r["Outcome"] != "CORRECT"]
        slips = [r for r in sub if r["Outcome"] == "HABITUATION_SLIP"]
        top_prompts = [r for r in sub if r["TargetSlot"] in ("top_search", "top_activity")]
        bottom_redirects = [r for r in top_prompts if r["TappedSlot"] in ("0", "1", "2", "3", "4")]
        phase_summary[b_name] = {
            "n_trials": len(sub),
            "n_correct": len(corr),
            "mean_mt": round(float(np.mean(corr)), 1) if corr else 0.0,
            "median_mt": round(float(np.median(corr)), 1) if corr else 0.0,
            "error_rate_pct": round(len(errs) / len(sub) * 100.0, 1) if sub else 0.0,
            "direct_habit_slips": len(slips),
            "bottom_bar_redirects": len(bottom_redirects),
            "top_prompts_count": len(top_prompts),
        }

    # Trial 11 immediate shock
    t11 = [r for r in all_rows if int(r["TrialNumber"]) == 11]
    t11_mts = [float(r["MovementTime_ms"]) for r in t11]
    t11_errs = [r for r in t11 if r["Outcome"] != "CORRECT"]

    # Post-swap top-bar queries where user tapped bottom nav bar
    all_top_prompts = [r for r in all_rows if r["TargetSlot"] in ("top_search", "top_activity")]
    all_bottom_redirects = [r for r in all_top_prompts if r["TappedSlot"] in ("0", "1", "2", "3", "4")]

    # Paired t-test (participant means & medians)
    t_mean, p_mean = stats.ttest_rel(p_reconfig, p_base)
    t_med, p_med = stats.ttest_rel(p_reconfig_med, p_base_med)

    # Fitts's Law & Zone medians on active correct trials (< 5000 ms to exclude idle pauses)
    active_corr = [r for r in all_rows if r["Outcome"] == "CORRECT" and float(r["MovementTime_ms"]) < 5000]
    fitts_res = stats.linregress(
        [float(r["IndexOfDifficulty_bits"]) for r in active_corr],
        [float(r["MovementTime_ms"]) for r in active_corr],
    )

    zones = {}
    for z in ["comfort", "reach", "stretch"]:
        zm = [float(r["MovementTime_ms"]) for r in active_corr if r["ThumbZone"] == z]
        zones[z] = {
            "n": len(zm),
            "mean_mt": round(float(np.mean(zm)), 1) if zm else 0.0,
            "median_mt": round(float(np.median(zm)), 1) if zm else 0.0,
        }

    results = {
        "n_participants": len(participants),
        "participants": participants,
        "total_trials": len(all_rows),
        "participant_level": {
            "baseline_mean_mt": round(float(np.mean(p_base)), 1),
            "baseline_sd_mt": round(float(np.std(p_base, ddof=1)), 1),
            "reconfig_mean_mt": round(float(np.mean(p_reconfig)), 1),
            "reconfig_sd_mt": round(float(np.std(p_reconfig, ddof=1)), 1),
            "adapted_mean_mt": round(float(np.mean(p_adapt)), 1),
            "adapted_sd_mt": round(float(np.std(p_adapt, ddof=1)), 1),
            "paired_t_mean": round(float(t_mean), 2),
            "paired_p_mean": round(float(p_mean), 4),
            "paired_t_median": round(float(t_med), 2),
            "paired_p_median": round(float(p_med), 4),
        },
        "phase_summary": phase_summary,
        "trial_11": {
            "mean_mt": round(float(np.mean(t11_mts)), 1),
            "median_mt": round(float(np.median(t11_mts)), 1),
            "error_rate_pct": round(len(t11_errs) / len(t11) * 100.0, 1),
        },
        "post_swap_bottom_redirects": {
            "count": len(all_bottom_redirects),
            "total_top_queries": len(all_top_prompts),
            "pct": round(len(all_bottom_redirects) / len(all_top_prompts) * 100.0, 1),
        },
        "fitts_trimmed_lt5s": {
            "n": len(active_corr),
            "intercept": round(float(fitts_res.intercept), 1),
            "slope": round(float(fitts_res.slope), 1),
            "r2": round(float(fitts_res.rvalue ** 2), 3),
            "p_val": round(float(fitts_res.pvalue), 4),
        },
        "zones_trimmed_lt5s": zones,
    }

    with open(out_json, "w") as f:
        json.dump(results, f, indent=2)

    print(f"\n=== REAL HUMAN PILOT COHORT (N={len(participants)}, {len(all_rows)} trials) ===")
    print(f"Participants: {', '.join(participants)}")
    print(f"Baseline Mean:       {results['participant_level']['baseline_mean_mt']} ± {results['participant_level']['baseline_sd_mt']} ms (Median: {phase_summary['baseline']['median_mt']} ms, Err: {phase_summary['baseline']['error_rate_pct']}%)")
    print(f"Reconfig Mean:       {results['participant_level']['reconfig_mean_mt']} ± {results['participant_level']['reconfig_sd_mt']} ms (Median: {phase_summary['reconfiguration']['median_mt']} ms, Err: {phase_summary['reconfiguration']['error_rate_pct']}%)")
    print(f"Adapted Mean:        {results['participant_level']['adapted_mean_mt']} ± {results['participant_level']['adapted_sd_mt']} ms (Median: {phase_summary['adaptation']['median_mt']} ms, Err: {phase_summary['adaptation']['error_rate_pct']}%)")
    print(f"Trial 11 Shock:      Median {results['trial_11']['median_mt']} ms | {results['trial_11']['error_rate_pct']}% errors")
    print(f"Bottom-bar Mis-taps: {results['post_swap_bottom_redirects']['count']}/{results['post_swap_bottom_redirects']['total_top_queries']} ({results['post_swap_bottom_redirects']['pct']}%) on relocated top-bar prompts")
    print(f"Fitts Slope (<5s):   {results['fitts_trimmed_lt5s']['slope']} ms/bit (p={results['fitts_trimmed_lt5s']['p_val']})")
    print(f"Zones Medians (<5s): Comfort {zones['comfort']['median_mt']}ms | Reach {zones['reach']['median_mt']}ms | Stretch {zones['stretch']['median_mt']}ms\n")

    make_pilot_charts(all_rows, results)
    return results


def make_pilot_charts(all_rows, results):
    os.makedirs("slides/dark_charts", exist_ok=True)
    os.makedirs("paper/figures", exist_ok=True)

    # Compute trial medians 1..20 for clean visualization without single-trial pause skew
    t_nums = np.arange(1, 21)
    med_mts, err_rates = [], []
    for t in t_nums:
        sub = [r for r in all_rows if int(r["TrialNumber"]) == t]
        mts = [float(r["MovementTime_ms"]) for r in sub]
        med_mts.append(float(np.median(mts)))
        errs = [r for r in sub if r["Outcome"] != "CORRECT"]
        err_rates.append(len(errs) / len(sub) * 100.0)

    # 1. Dark chart for Canva slides
    with plt.rc_context({
        "figure.facecolor": "#000000", "axes.facecolor": "#141414",
        "axes.edgecolor": "#333333", "axes.labelcolor": "#e5e5e5",
        "xtick.color": "#a3a3a3", "ytick.color": "#a3a3a3",
        "text.color": "#ffffff", "grid.color": "#262626",
        "grid.linestyle": "--", "grid.linewidth": 0.8,
    }):
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.8, 4.1))
        ax1.axvline(10.5, color="#ff5c5c", linestyle="--", lw=1.8)
        ax1.plot(t_nums, med_mts, color="#d2f980", lw=2.4, marker="o", ms=5, mfc="#000000")
        ax1.annotate("Trial 11 Swap\n2,494 ms median", xy=(11, med_mts[10]), xytext=(13.5, 2550),
                     arrowprops=dict(arrowstyle="->", color="#ff5c5c", lw=1.3),
                     color="#ff5c5c", fontsize=8.8, fontweight="bold")
        ax1.grid(True, axis="y")
        ax1.set_ylim(500, 3100)
        ax1.set_xlabel("Trial Number (20-Tap Mobile App)", fontsize=9.5, fontweight="bold")
        ax1.set_ylabel("Median Tap Time (ms)", fontsize=9.5, fontweight="bold")
        ax1.set_title("Real Pilot Users (N=5, 100 Trials)", fontsize=10.5, fontweight="bold")

        phases = ["Baseline\n(Trials 1–10)", "Swap Shock\n(Trials 11–14)", "Adapted\n(Trials 15–20)"]
        ps = results["phase_summary"]
        p_vals = [ps["baseline"]["mean_mt"], ps["reconfiguration"]["mean_mt"], ps["adaptation"]["mean_mt"]]
        cols = ["#d2f980", "#ff5c5c", "#5ce1e6"]
        bars = ax2.bar(phases, p_vals, color=cols, width=0.52)
        ax2.grid(True, axis="y")
        ax2.set_ylim(0, 3050)
        ax2.set_ylabel("Mean Tap Time (ms)", fontsize=9.5, fontweight="bold")
        ax2.set_title("Real Users: +95.5% Slowdown at Swap", fontsize=10.5, fontweight="bold")
        for b, v in zip(bars, p_vals):
            ax2.text(b.get_x() + b.get_width()/2, v + 60, f"{v:.0f} ms", ha="center", va="bottom", fontsize=9, fontweight="bold", color="#ffffff")

        plt.tight_layout()
        fig.savefig("slides/dark_charts/chart4_real_pilot.png", dpi=260, bbox_inches="tight", facecolor="#000000")
        plt.close(fig)

    # 2. Light chart for PDF Research Paper
    with plt.rc_context({
        "figure.facecolor": "#ffffff", "axes.facecolor": "#ffffff",
        "axes.edgecolor": "#cbd5e1", "axes.labelcolor": "#0f172a",
        "xtick.color": "#334155", "ytick.color": "#334155",
        "text.color": "#0f172a", "grid.color": "#e2e8f0",
        "grid.linestyle": "--", "grid.linewidth": 0.7,
    }):
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.8, 3.8))
        ax1.axvspan(0.5, 10.5, color="#eff6ff", alpha=0.65)
        ax1.axvspan(10.5, 14.5, color="#fef2f2", alpha=0.8)
        ax1.axvspan(14.5, 20.5, color="#ecfdf5", alpha=0.65)
        ax1.axvline(10.5, color="#dc2626", linestyle="--", lw=1.6)
        ax1.plot(t_nums, med_mts, color="#1d4ed8", lw=2.2, marker="o", ms=4.5, mfc="#ffffff")
        ax1.annotate("Swap (Trial 11)\n2,494 ms | 40% err", xy=(11, med_mts[10]), xytext=(12.2, 2600),
                     arrowprops=dict(arrowstyle="->", color="#dc2626", lw=1.2),
                     color="#b91c1c", fontsize=8.3, fontweight="bold")
        ax1.grid(True, axis="y")
        ax1.set_ylim(500, 3000)
        ax1.set_xlabel("Trial Number", fontsize=9.5, fontweight="bold")
        ax1.set_ylabel("Median Movement Time (ms)", fontsize=9.5, fontweight="bold")
        ax1.set_title("Live Mobile Pilot Trajectory (N = 5)", fontsize=10.5, fontweight="bold")

        phases = ["Baseline\n(1–10)", "Reconfig\n(11–14)", "Adapted\n(15–20)"]
        ps = results["phase_summary"]
        p_vals = [ps["baseline"]["mean_mt"], ps["reconfiguration"]["mean_mt"], ps["adaptation"]["mean_mt"]]
        bars = ax2.bar(phases, p_vals, color=["#3b82f6", "#ef4444", "#10b981"], width=0.5, edgecolor="#0f172a", lw=0.7)
        ax2.grid(True, axis="y")
        ax2.set_ylim(0, 3050)
        ax2.set_ylabel("Mean Movement Time (ms)", fontsize=9.5, fontweight="bold")
        ax2.set_title("Live Pilot Phase Means (+95.5% Swap Tax)", fontsize=10.5, fontweight="bold")
        for b, v in zip(bars, p_vals):
            ax2.text(b.get_x() + b.get_width()/2, v + 60, f"{v:.0f} ms", ha="center", va="bottom", fontsize=8.8, fontweight="bold")

        plt.tight_layout()
        fig.savefig("paper/figures/fig5_real_pilot.png", dpi=300, bbox_inches="tight")
        plt.close(fig)


if __name__ == "__main__":
    analyze_pilot()
