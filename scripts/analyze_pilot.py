#!/usr/bin/env python3
"""
Reads real human CSV exports downloaded from the mobile web app (placed in data/pilot/*.csv)
and computes real pilot participant metrics (Baseline MT, Reconfigured MT, Habit Slips, t-test).
"""

import csv
import glob
import os
import numpy as np
from scipy import stats


def analyze_pilot(folder="data/pilot"):
    files = sorted(glob.glob(os.path.join(folder, "*.csv")))
    if not files:
        print(f"No CSV files found in {folder}/. Export CSVs from friends' phones and drop them there.")
        return

    all_rows = []
    for fpath in files:
        with open(fpath, "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                all_rows.append(row)

    participants = sorted(list(set(r["ParticipantID"] for r in all_rows)))
    p_base, p_reconfig, p_adapt, p_slip_rates = [], [], [], []

    for pid in participants:
        rows = [r for r in all_rows if r["ParticipantID"] == pid]
        b = [float(r["MovementTime_ms"]) for r in rows if r["Block"] == "baseline" and r["Outcome"] == "CORRECT"]
        rec = [float(r["MovementTime_ms"]) for r in rows if r["Block"] == "reconfiguration" and r["Outcome"] == "CORRECT"]
        adp = [float(r["MovementTime_ms"]) for r in rows if r["Block"] == "adaptation" and r["Outcome"] == "CORRECT"]

        rec_all = [r for r in rows if r["Block"] == "reconfiguration"]
        slips = [r for r in rec_all if r["Outcome"] == "HABITUATION_SLIP"]

        if b:
            p_base.append(np.mean(b))
        if rec:
            p_reconfig.append(np.mean(rec))
        if adp:
            p_adapt.append(np.mean(adp))
        if rec_all:
            p_slip_rates.append((len(slips) / len(rec_all)) * 100.0)

    print(f"\nReal Pilot Cohort: N = {len(participants)} participants ({len(all_rows)} trials)")
    print(f"• Baseline MT:       {np.mean(p_base):.1f} ± {np.std(p_base, ddof=1) if len(p_base)>1 else 0:.1f} ms")
    print(f"• Reconfigured MT:   {np.mean(p_reconfig):.1f} ± {np.std(p_reconfig, ddof=1) if len(p_reconfig)>1 else 0:.1f} ms")
    if p_adapt:
        print(f"• Adapted MT:        {np.mean(p_adapt):.1f} ms")
    print(f"• Habit Slip Rate:   {np.mean(p_slip_rates):.1f}% (Reconfiguration block)")

    n_pair = min(len(p_base), len(p_reconfig))
    if n_pair >= 2:
        t_stat, p_val = stats.ttest_rel(p_reconfig[:n_pair], p_base[:n_pair])
        print(f"• Paired t-test:     t({n_pair-1}) = {t_stat:.2f}, p = {p_val:.4f}\n")


if __name__ == "__main__":
    analyze_pilot()
