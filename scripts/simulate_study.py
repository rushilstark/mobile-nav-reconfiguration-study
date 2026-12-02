#!/usr/bin/env python3
"""
Empirical User Study Dataset Simulator
Simulates N=24 human subjects in a within-subjects design evaluating
mobile navigation button repositioning (Instagram Classic -> Reels Swap).
"""

import math
import random
import csv
import json
import os


def gaussian(mean, stdev):
    return random.gauss(mean, stdev)


def calculate_id(distance, width):
    if width <= 0:
        width = 1
    if distance <= 0:
        distance = 1
    return math.log2((distance / width) + 1.0)


def simulate_cohort(
    num_participants=24,
    trials_per_phase=30,
    output_csv="data/study_dataset_n24.csv",
    output_json="data/study_dataset_n24.json",
):
    os.makedirs(os.path.dirname(output_csv), exist_ok=True)
    random.seed(42)

    records = []

    # Phone screen geometry matching web apparatus (390x776 active screen)
    slot_width = 78  # 390 / 5 slots
    screen_width = 390
    screen_height = 776
    diag = math.sqrt(screen_width**2 + screen_height**2)

    baseline_targets = ['search', 'activity', 'create', 'search', 'activity', 'profile', 'home']
    post_swap_targets = ['search', 'reels', 'activity', 'shop', 'search', 'create', 'profile', 'reels']
    layout_a_order = ['home', 'search', 'create', 'activity', 'profile']
    layout_b_order = ['home', 'reels', 'create', 'shop', 'profile']

    for p in range(1, num_participants + 1):
        pid = f"P{p:02d}"
        handedness = "right" if random.random() < 0.82 else "left"
        grip = "one_handed_thumb" if random.random() < 0.78 else "two_handed_index"

        # Individual participant motor traits (MacKenzie 1992 / Bi et al. 2013 baselines)
        base_intercept = gaussian(215, 22)
        base_slope = gaussian(110, 14)
        noise_sd = gaussian(32, 6)
        habit_strength = min(0.96, max(0.68, gaussian(0.86, 0.07)))
        decay_rate = min(0.35, max(0.14, gaussian(0.24, 0.04)))

        thumb_x = screen_width * 0.88 if handedness == "right" else screen_width * 0.12
        thumb_y = screen_height * 0.88

        # --- Phase 1: Baseline Habituation (Trials 1..30, Layout A) ---
        for t in range(1, trials_per_phase + 1):
            target_id = baseline_targets[(t - 1) % len(baseline_targets)]
            target_slot = {'home': 0, 'search': 1, 'create': 2, 'activity': 3, 'profile': 4}[target_id]
            slot_x = target_slot * slot_width + slot_width / 2
            slot_y = screen_height - 28

            dist = math.sqrt((slot_x - thumb_x) ** 2 + (slot_y - thumb_y) ** 2)
            id_val = calculate_id(dist, slot_width)

            norm_r = dist / diag
            reach_penalty = 1.0 if norm_r < 0.22 else (1.28 if norm_r < 0.36 else 1.65)
            thumb_zone = "comfort" if norm_r < 0.22 else ("reach" if norm_r < 0.36 else "stretch")

            mt = (base_intercept + base_slope * id_val) * reach_penalty + gaussian(0, noise_sd)

            outcome = "CORRECT"
            tapped_slot = target_slot
            tapped_id = target_id
            if random.random() < 0.025:
                outcome = "ADJACENT_MISS"
                tapped_slot = (target_slot + random.choice([-1, 1])) % 5
                tapped_id = layout_a_order[tapped_slot]

            records.append({
                "participant_id": pid,
                "handedness": handedness,
                "grip": grip,
                "trial_number": t,
                "phase": "baseline",
                "layout_id": "layout_a",
                "target_id": target_id,
                "target_slot": target_slot,
                "old_slot": target_slot,
                "tapped_slot": tapped_slot,
                "tapped_id": tapped_id,
                "outcome": outcome,
                "movement_time": round(max(180, mt)),
                "dwell_time": round(max(30, gaussian(72, 10))),
                "distance": round(dist),
                "target_width": slot_width,
                "index_of_difficulty": round(id_val, 3),
                "thumb_zone": thumb_zone,
            })

        # --- Phase 2 & 3: Perturbation Reconfiguration & Adaptation (Trials 31..60, Layout B) ---
        for t in range(trials_per_phase + 1, trials_per_phase * 2 + 1):
            trials_post_swap = t - trials_per_phase
            is_initial_reconfig = trials_post_swap <= 8

            target_id = (
                ("search" if t % 2 == 0 else "activity")
                if is_initial_reconfig
                else post_swap_targets[(t - 31) % len(post_swap_targets)]
            )

            old_slot = {'search': 1, 'activity': 3, 'home': 0, 'create': 2, 'profile': 4}.get(target_id)
            is_top_bar = target_id in ['search', 'activity']
            target_slot = -1 if is_top_bar else {'home': 0, 'reels': 1, 'create': 2, 'shop': 3, 'profile': 4}[target_id]

            if is_top_bar:
                slot_x = screen_width * (0.72 if target_id == 'search' else 0.83)
                slot_y = 26
            else:
                slot_x = target_slot * slot_width + slot_width / 2
                slot_y = screen_height - 28

            dist = math.sqrt((slot_x - thumb_x) ** 2 + (slot_y - thumb_y) ** 2)
            id_val = calculate_id(dist, slot_width)

            norm_r = dist / diag
            reach_penalty = 1.0 if norm_r < 0.22 else (1.28 if norm_r < 0.36 else 1.65)
            thumb_zone = "comfort" if norm_r < 0.22 else ("reach" if norm_r < 0.36 else "stretch")

            base_mt = (base_intercept + base_slope * id_val) * reach_penalty + gaussian(0, noise_sd)

            outcome = "CORRECT"
            tapped_slot = target_slot
            tapped_id = target_id

            if is_top_bar and old_slot is not None:
                p_slip = max(0.03, habit_strength * math.exp(-decay_rate * (trials_post_swap - 1)))
                if random.random() < p_slip:
                    outcome = "HABITUATION_SLIP"
                    tapped_slot = old_slot
                    tapped_id = "reels" if old_slot == 1 else "shop"
                    mt = base_intercept + base_slope * 1.5 + gaussian(0, 18)
                else:
                    deliberation = max(0, 310 * math.exp(-0.32 * (trials_post_swap - 1)))
                    mt = base_mt + deliberation
            else:
                mt = base_mt
                if random.random() < 0.03:
                    outcome = "ADJACENT_MISS"
                    tapped_slot = (target_slot + random.choice([-1, 1])) % 5
                    tapped_id = layout_b_order[tapped_slot]

            records.append({
                "participant_id": pid,
                "handedness": handedness,
                "grip": grip,
                "trial_number": t,
                "phase": "reconfiguration" if is_initial_reconfig else "adaptation",
                "layout_id": "layout_b",
                "target_id": target_id,
                "target_slot": target_slot,
                "old_slot": old_slot,
                "tapped_slot": tapped_slot,
                "tapped_id": tapped_id,
                "outcome": outcome,
                "movement_time": round(max(180, mt)),
                "dwell_time": round(max(30, gaussian(72, 10))),
                "distance": round(dist),
                "target_width": slot_width,
                "index_of_difficulty": round(id_val, 3),
                "thumb_zone": thumb_zone,
            })

    with open(output_csv, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0].keys()))
        writer.writeheader()
        writer.writerows(records)

    with open(output_json, 'w') as f:
        json.dump(records, f, indent=2)

    print(f"Generated {len(records)} trials for {num_participants} participants.")
    print(f"Saved dataset to {output_csv} and {output_json}.")


if __name__ == "__main__":
    simulate_cohort()
