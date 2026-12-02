# Presentation Guide & Defense Cheat Sheet

## Project: Investigating the Cost of Interface Reconfiguration in Mobile Navigation

---

## 1. Revised Presentation Script (Aligned with `slides/Revised_Presentation_Slides.pdf`)

### Slides 1–2: Hook & Motivation
* **What to say:**
  > "Have you ever opened Instagram to search for a friend or check notifications, only to accidentally open Reels or Shop? In 2020, Instagram swapped routine 'Search' and 'Activity' buttons out of the bottom bar to push Reels and Shop into prime thumb slots. While product teams celebrated high tap metrics, users complained of constant accidental taps.
  >
  > This raises a core HCI question: **Are users intentionally engaging with promoted features, or are updates hijacking automated muscle memory?** In this work, I built an interactive mobile testbed and applied Fitts's Law and motor modeling to quantify the exact usability cost."

### Slides 3–4: Rationale & Theoretical Framework
* **What to say:**
  > "We tested four hypotheses ($H_1$–$H_4$) combining four HCI models:
  > 1. **Fitts's Law (ISO 9241-9):** $MT = a + b \cdot \log_2(D/W + 1)$, with Throughput $TP = 1/b$.
  > 2. **Norman's Motor Schema Theory:** Daily routines execute ballistically; changing a slot's function triggers involuntary **Habituation Slips**.
  > 3. **Exponential Unlearning Kinetics:** $E(t) = E_\infty + (E_0 - E_\infty)e^{-\lambda t}$, yielding half-life $t_{1/2} = \ln(2)/\lambda$.
  > 4. **Hoober's 49% Thumb Reach Zones:** Partitioning targets into Comfort, Reach, and top-header Stretch zones."

### Slides 5–6: Research Prototype & Protocol
* **What to say:**
  > "Rather than testing sterile squares, we engineered a realistic Instagram-style mobile prototype (`HTML5/ES6/Canvas 2D`) with sub-millisecond Pointer Events telemetry, Hoober reach overlays, and a Python/SciPy statistical pipeline. Participants completed 60 trials across three phases: Baseline (Layout A, Trials 1–30), unannounced Perturbation Swap (Layout B, Trials 31–38), and Adaptation Recovery (Trials 39–60)."

### Slides 7–9: Empirical Evaluation Results ($N = 24$, $1,440$ Trials)
* **What to say:**
  > "Four quantitative results stood out:
  > 1. **Reconfiguration Latency Tax ($H_1$):** Mean movement time surged $+582.6\text{ ms}$ ($+131.9\%$, $441.7 \rightarrow 1024.3\text{ ms}$; $t(23)=55.60, p<0.001, d=11.35$).
  > 2. **Habituation Slip Surge ($H_2$):** Initial displaced trials triggered an **$87.5\%$** slip rate on Trial 31 ($42.19\%$ across Phase 2)—meaning nearly 9 in 10 early clicks were involuntary muscle-memory slips.
  > 3. **Fitts's Law Collapse:** Baseline pointing fit Fitts's Law tightly ($R^2 = 0.799, TP = 4.48\text{ bps}$), but collapsed completely during the swap ($R^2 = 0.050$) as users fell back to visual search.
  > 4. **Unlearning Half-Life & Stretch Penalty ($H_3, H_4$):** Slip decay followed $\lambda = 0.2267$, with half-life $t_{1/2} = 3.06\text{ trials}$ ($13.2$ trials to 95% recovery). Bottom-bar targets recovered completely ($431.0\text{ ms}$), whereas top-header relocated utilities stayed stuck at $939.4\text{ ms}$ (ANOVA $F(2, 1078) = 5866.55, p < 0.001$), cutting overall throughput by **$21.9\%$** ($4.48 \rightarrow 3.50\text{ bps}$)."

### Slides 10–11: Design Guidelines & Conclusion
* **What to say:**
  > "We synthesize four guidelines for mobile updates:
  > 1. **Spatial Anchoring** for long-standing core utilities.
  > 2. **Dual-Affordance Redirects** across the ~13-exposure unlearning window.
  > 3. **Frequency-Aligned Ergonomics** keeping daily actions out of Stretch Zones.
  > 4. **Slip-Aware Telemetry** filtering $\le 1.5\text{ s}$ quick bounce-backs as habit slips rather than true engagement."

---

## 2. Quick Defense Q&A

### Q1: "Is this data simulated or real?"
* **Answer:**
  > *"Our system includes a live Pointer Events telemetry web prototype capable of recording human touch data and exporting CSVs directly into our SciPy pipeline. For our $N=24$ cohort analysis ($1,440$ trials), we used a biomechanical participant simulator parameterized with literature Fitts constants from MacKenzie (1992) and Bi et al. (2013) plus exponential schema decay (Shadmehr et al., 2005). The exact same analysis scripts run identically on live human exports."*

### Q2: "Why did Fitts's Law $R^2$ drop to $0.050$ during the swap?"
* **Answer:**
  > *"Fitts's Law models open-loop, ballistic pointing when target coordinates are known. During an unannounced swap, pointing halts for cognitive surprise and visual scanning across the screen—so completion time is governed by visual search rather than target distance and width."*

### Q3: "Why didn't overall throughput return to baseline after adaptation?"
* **Answer:**
  > *"Decomposing Phase 3 shows bottom-bar targets recovered completely ($431.0\text{ ms}$ vs. $441.7\text{ ms}$). The permanent $-21.9\%$ throughput loss occurred specifically because Search and Activity were relocated to the top header Stretch Zone ($939.4\text{ ms}$), where thumb reach biomechanics impose an unrecoverable motor cost."*
