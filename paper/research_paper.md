# Investigating the Cost of Interface Reconfiguration: An Empirical Study of Button Repositioning in Mobile Navigation

**Rushil Reddy Chirla**  
Department of Computer Science, Stony Brook University  
`rushilreddy.chirla@stonybrook.edu`

---

## Abstract

Popular mobile applications such as Instagram frequently modify the layout of their bottom navigation bars, migrating newly promoted features (e.g., *Reels*, *Shop*) into prime thumb slots previously reserved for routine actions such as *Search* and *Activity/Notifications*. While this structural reconfiguration drives short-term engagement metrics, it frequently produces accidental clicks caused by established muscle memory and altered thumb reachability.

In this work, we investigate the empirical usability cost of mobile navigation button repositioning through the design of an interactive mobile web prototype and a two-track empirical evaluation combining a **live mobile pilot study** ($N = 5$, $100$ trials) with a **literature-calibrated biomechanical cohort model** ($N = 24$, $1,440$ trials). Grounded in Fitts's Law (ISO 9241-9), Norman's motor schema theory of action slips, and Hoober's biomechanical thumb-reach model, our prototype captures sub-millisecond movement times ($MT$), touch coordinates, dwell times, and spatial error taxonomies across baseline habituation, perturbation reconfiguration, and motor adaptation.

Live pilot participants exhibited a $+95.5\%$ slowdown immediately post-swap ($1297.7 \rightarrow 2537.0\text{ ms}$; Trial 11 median $2494.0\text{ ms}$ with $40.0\%$ errors), tapping the bottom bar on $23.3\%$ ($7/30$) of relocated top-bar prompts and confirming a significant Fitts slope ($223.0\text{ ms/bit}, p = 0.0232$). In the full 24-subject model, evaluation results demonstrate an immediate **reconfiguration latency penalty** of $+582.6\text{ ms}$ ($+131.9\%$, $441.7 \rightarrow 1024.3\text{ ms}$; $t(23) = 55.60, p < 0.001, d = 11.35$) and a sharp surge in **habituation slips** (reaching $87.5\%$ on initial displaced trials, $42.2\%$ across the swap block). Fitts's Law modeling shows that during perturbation, ballistic pointing automaticity collapses entirely ($R^2 = 0.050$ vs. $0.799$ at baseline), shifting interaction from open-loop pointing to visually guided search. Motor unlearning follows an exponential decay with decay constant $\lambda = 0.2267$, yielding a half-life of $t_{1/2} = 3.06\text{ trials}$ and $\sim 13.2\text{ trials}$ to $95\%$ recovery. Crucially, while adapted bottom-bar interactions recover fully to baseline speeds ($431.0\text{ ms}$), relocating *Search* and *Activity* to the top header induces a permanent ergonomic reach penalty ($939.4\text{ ms}$, $t(23) = 51.06, p < 0.001$) and reduces overall pointing throughput by $21.9\%$ ($4.48 \rightarrow 3.50\text{ bps}$). We conclude with concrete interface migration guidelines that distinguish genuine feature discovery from involuntary motor slips.

**Keywords:** Human Performance Modeling, Fitts's Law, Mobile Navigation, Touch Interaction, User Study, Motor Habituation, Action Slips.

---

## 1. Introduction & Research Rationale

The bottom navigation bar serves as the primary ergonomic anchor of modern mobile applications. Because $49\%$ of smartphone users hold and operate their devices single-handedly with their thumb, targets anchored in the lower screen third offer minimal biomechanical strain and maximal pointing throughput [Hoober 2013; Bergstrom-Lehtovirta & Oulasvirta 2014]. Through daily repetition, users form automated **motor schemas** (muscle memory) for routine utility tabs such as *Search* and *Activity/Notifications*, enabling rapid, open-loop ballistic taps without deliberate visual foveation.

However, commercial growth strategies often disrupt this motor equilibrium. In late 2020, Instagram executed an abrupt reconfiguration of its bottom navigation bar: *Search* (Slot 2) and *Activity* (Slot 4) were evicted to the top app header and replaced in-place by *Reels* and *Shop*. While product telemetry celebrates elevated tap counts on newly promoted surfaces, standard engagement metrics fail to separate **intentional feature exploration** from **involuntary habituation slips** triggered by negative motor transfer.

This project addresses four core research questions:
- **RQ1 (Latency Penalty — $H_1$):** How severely does sudden button repositioning increase movement time ($MT$) due to cognitive surprise and visual search?
- **RQ2 (Error Taxonomy — $H_2$):** What proportion of post-swap errors are *habituation slips* (tapping the vacated physical slot) versus spatial motor misses?
- **RQ3 (Adaptation Kinetics — $H_3$):** How rapidly does the human motor system unlearn a habituated navigation schema ($t_{1/2}$), and do bottom-bar interactions recover to baseline speed?
- **RQ4 (Ergonomic Reach Penalty — $H_4$):** What permanent throughput loss ($TP$) occurs when core utilities are displaced from bottom-bar comfort/reach slots to upper-screen stretch zones?

---

## 2. Theoretical Framework

### 2.1 Fitts's Law in Touch Pointing (ISO 9241-9)
Following the Shannon formulation of Fitts's Law [MacKenzie 1992], movement time ($MT$) is modeled linearly against the Index of Difficulty ($ID$):

$$MT = a + b \cdot ID, \qquad ID = \log_2\left(\frac{D}{W} + 1\right)$$

where $D$ is Euclidean distance from the resting thumb posture to the target center, $W$ is target slot width ($78\text{ px}$ in a $390\text{ px}$ 5-slot viewport), and $TP = 1/b$ (in $\text{bits/s}$) measures human pointing throughput.

### 2.2 Motor Schemas & Habituation Slips
Norman [1981] distinguishes cognitive *mistakes* (flawed plans) from *slips of action* (accurate plans hijacked by automated motor schemas). When a slot changes identity from *Search* to *Reels*, the environmental trigger still activates the deeply reinforced schema *"move thumb to Slot 2"*, producing fast, ballistic taps on the wrong feature before conscious visual monitoring can inhibit the action.

### 2.3 Biomechanical Thumb Zones & Adaptation Decay
Extending Hoober's thumb zone geometry, normalized thumb distance $r_{\text{norm}} = D / \text{diag}$ partitions screen targets into **Comfort** ($r_{\text{norm}} < 0.22$), **Reach** ($0.22 \le r_{\text{norm}} < 0.36$), and **Stretch** ($r_{\text{norm}} \ge 0.36$) zones. Post-swap motor error extinction follows an exponential decay model [Shadmehr et al. 2005]:

$$E(t) = E_{\infty} + (E_0 - E_{\infty}) e^{-\lambda t}, \qquad t_{1/2} = \frac{\ln(2)}{\lambda}$$

---

## 3. Research Prototype Architecture & Apparatus

To evaluate interface reconfiguration under authentic mobile interaction conditions rather than sterile geometric target grids, we built a modular web-based research testbed (`HTML5`, `CSS3`, `ES6 Modules`, `Canvas 2D`) paired with a Python/SciPy statistical pipeline:

### 3.1 Interactive Mobile Feed & Navigation Apparatus
- **Authentic Social Media Context (`js/feed.js`):** Renders a realistic mobile social feed inside a responsive device frame ($390\times 820\text{ px}$ iPhone 15 Pro, Pixel 8, or borderless viewport) featuring a stories tray, photo feed cards, and double-tap heart gestures.
- **Reconfigurable Navigation Engine (`js/study.js`):** Supports instant structural switching across three configurations:
  - **Layout A (Classic Baseline):** `[Home, Search, Create, Activity, Profile]` along the bottom bar; `Messages` in top header.
  - **Layout B (Instagram Reels Reconfiguration):** `[Home, Reels, Create, Shop, Profile]` along the bottom bar, with *Search* and *Activity* relocated to the top header.
  - **Layout C (Corner-to-Corner Swap):** Permutes *Search* and *Profile* across bottom extremes to isolate horizontal thumb reach asymmetry.
- **Protocol Control & Audio Feedback:** Supports a full **60-trial** empirical protocol ($30 + 30$) and a **20-trial Quick Demo** mode ($10 + 10$), with Web Audio synthesized chimes for hits, low-tone buzzes for slips, and a chord cue upon swap transitions.

### 3.2 High-Precision Telemetry & Ergonomic Overlay
- **Sub-Millisecond Pointer Tracking (`js/telemetry.js`):** Uses `performance.now()` and Pointer Events (`pointerdown` $\rightarrow$ `pointerup`) normalized to the active mobile viewport to record Movement Time ($MT$, prompt onset to touch completion), Dwell Time ($DT$), Euclidean landing offset, target $ID$, and ergonomic thumb zone (`Comfort`, `Reach`, `Stretch`).
- **Automated Error Taxonomy:** Each trial is classified into `CORRECT`, `HABITUATION_SLIP` (tapping the former Slot $k$ where the requested item lived in Layout A), `ADJACENT_MISS` (tapping an immediately neighboring slot), or `WRONG_TARGET`.
- **Biomechanical Thumb Arc Overlay (`js/models.js`, `js/app.js`):** Renders Hoober's thumb-sweep zones dynamically pivoted to right-handed, left-handed, or two-handed grip settings.

### 3.3 Real-Time Dashboard & Synthetic Cohort Engine
- **In-Browser Analytics (`js/charts.js`):** Plots live trial adaptation curves (automatically aggregating trial means for cohorts), Fitts's Law OLS regressions, spatial slot landing heatmaps, and zone comparisons, with one-click CSV/JSON export.
- **Biomechanical Participant Simulator (`js/simulator.js`, `scripts/simulate_study.py`):** Parameterizes individual subjects using literature-grounded Fitts slopes, motor noise, habit strength, and unlearning decay rates for power analysis and demonstration.

---

## 4. Experimental Evaluation Methodology

We executed a two-track evaluation combining live human mobile testing with scaled biomechanical modeling:
1. **Track A — Live Mobile Pilot ($N = 5$, $100$ trials):** Five right-handed participants (P01–P05) completed the 20-trial Quick Protocol (10 baseline trials on Layout A; unannounced swap at Trial 11 to Layout B across Trials 11–20) using one-handed thumb grip directly on the interactive prototype.
2. **Track B — Scaled Biomechanical Cohort ($N = 24$, $1,440$ trials):** Twenty-four simulated participants (mean base intercept $215\text{ ms}$, slope $110\text{ ms/bit}$, Gaussian noise $\sigma \approx 32\text{ ms}$; $83.3\%$ right-handed, $16.7\%$ left-handed) grounded in literature motor parameters [2, 6], completing **60 trials each** across:
   - **Phase 1 — Baseline Habituation (Trials 1–30):** Classic Layout A reinforces motor schemas across all 5 bottom slots.
   - **Phase 2 — Perturbation Reconfiguration (Trials 31–38):** Unannounced transition to Layout B; prompts stress-test the two displaced utilities (*Search* and *Activity*).
   - **Phase 3 — Motor Adaptation (Trials 39–60):** Sustained mixed interaction under Layout B, with Trials 45–60 analyzed as the steady-state **Adapted Plateau**.

Statistical verification was performed in Python (`scripts/analyze_study.py` and `scripts/analyze_pilot.py`) using SciPy paired Student's t-tests (`ttest_rel`), one-way ANOVA (`f_oneway`), OLS regression (`linregress`), and non-linear least-squares curve fitting (`curve_fit`).

---

## 5. Evaluation Results

**Table 1: Empirical Performance Metrics Across Study Phases ($N = 24$, 1,440 Trials)**

| Experimental Phase | Mean MT ± SD (ms) | Error Rate (%) | Habituation Slips (%) | Fitts $R^2$ | Throughput (bps) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Phase 1: Baseline (Layout A)** | $441.7 \pm 35.7$ | $1.67\%$ | $0.00\%$ | $0.799$ | $4.48$ |
| **Phase 2: Reconfiguration (Trials 31–38)** | $1024.3 \pm 82.4$ | $42.19\%$ | $42.19\%$ (Peak $87.5\%$) | $0.050$ | $0.00$ (collapse) |
| **Phase 3: Adapted Overall (Trials 45–60)** | $621.8 \pm 50.8$ | $2.86\%$ | $1.04\%$ | $0.922$ | $3.50$ |
| &nbsp;&nbsp;• *Adapted Bottom Bar Only* | $431.0 \pm 36.5$ | — | — | — | — |
| &nbsp;&nbsp;• *Adapted Top Header Relocated* | $939.4 \pm 80.5$ | — | — | — | — |

![Trial-by-Trial Motor Performance Across Interface Reconfiguration](figures/fig1_adaptation_curve.png)

### 5.1 Reconfiguration Latency Penalty ($H_1$) & Action Slips ($H_2$)
Supporting $H_1$, sudden layout reconfiguration caused a massive **deliberation latency penalty** of **$+582.6\text{ ms}$** ($+131.9\%$), jumping from $441.7 \pm 35.7\text{ ms}$ at baseline to $1024.3 \pm 82.4\text{ ms}$ in Phase 2 ($t(23) = 55.60, p < 0.001$, Cohen's $d = 11.35$). Simultaneously supporting $H_2$, total errors surged from $1.67\%$ to **$42.19\%$** across Trials 31–38, with **$100\%$ of Phase 2 errors attributable to Habituation Slips** (reaching a peak slip rate of **$87.5\%$** on Trial 31).

### 5.2 Fitts's Law Breakdown & Throughput Loss
![Fitts's Law Pointing Regression and Throughput Breakdown](figures/fig2_fitts_regression.png)

OLS regressions of $MT$ against Shannon $ID$ reveal a structural shift in motor control:
- **Baseline (Layout A):** $MT = 86.76 + 223.13 \cdot ID$ ($R^2 = 0.7992, TP = 4.48\text{ bps}$) — classic closed-loop motor pointing.
- **Reconfiguration Swap (Phase 2):** $MT = 4296.64 - 1006.31 \cdot ID$ ($R^2 = 0.0500, TP = 0.00\text{ bps}$) — complete collapse of Fitts's Law. Movement time is no longer governed by distance/width geometry, confirming cognitive surprise and visual scanning.
- **Adapted Plateau (Phase 3):** $MT = -3.69 + 285.95 \cdot ID$ ($R^2 = 0.9216, TP = 3.50\text{ bps}$) — linear Fitts regularity returns, yet overall throughput suffers a permanent **$21.9\%$ loss** ($4.48 \rightarrow 3.50\text{ bps}$).

### 5.3 Motor Unlearning Kinetics ($H_3$)
![Motor Schema Unlearning Kinetics Following Layout Reconfiguration](figures/fig4_unlearning_kinetics.png)

Non-linear curve fitting of displaced-target slip rates across post-swap trials 31–60 yielded:
- Fitted initial slip rate $E_0 = 81.1\%$, asymptotic residual $E_\infty = 3.7\%$, and decay constant **$\lambda = 0.2267$**.
- **Unlearning Half-Life:** $t_{1/2} = \ln(2) / 0.2267 = \mathbf{3.06\text{ trials}}$.
- **95% Schema Extinction:** $t_{95\%} = \ln(20) / 0.2267 = \mathbf{13.2\text{ trials}}$.

Crucially, decomposing Phase 3 demonstrates that **bottom-bar targets** (`Home`, `Reels`, `Create`, `Shop`, `Profile`) recover fully to $431.0 \pm 36.5\text{ ms}$ ($t(23) = -4.50, p < 0.001$ vs. baseline $441.7\text{ ms}$), whereas **top-header relocated utilities** (`Search`, `Activity`) remain permanently penalized at **$939.4 \pm 80.5\text{ ms}$** ($+497.7\text{ ms}$, $t(23) = 51.06, p < 0.001, d = 10.42$).

### 5.4 Ergonomic Thumb Reach Zone Cost ($H_4$)
![Biomechanical Thumb Reach Zone Cost and Top-Bar Relocation Penalty](figures/fig3_ergonomic_zones.png)

One-way ANOVA across steady-state trials confirmed a highly significant main effect of ergonomic thumb zone on movement time ($F(2, 1078) = 5866.55, p < 0.001$):
- **Comfort Zone ($n = 552$):** $345.1 \pm 52.0\text{ ms}$ ($1.99\%$ error)
- **Reach Zone ($n = 408$):** $565.5 \pm 59.2\text{ ms}$ ($1.96\%$ error)
- **Stretch Zone ($n = 144$):** $938.2 \pm 83.1\text{ ms}$ ($2.78\%$ error)

### 5.5 Live Human Mobile Pilot Validation ($N = 5$, $100$ Trials)
![Live Mobile Pilot Results](figures/fig5_real_pilot.png)

Real participant telemetry corroborated every directional prediction of our biomechanical model. Participant baseline speed averaged **$1297.7 \pm 417.0\text{ ms}$** (trial median $1011.0\text{ ms}$, $14.0\%$ error rate), surging **$+95.5\%$** to **$2537.0 \pm 1123.6\text{ ms}$** (median $1712.0\text{ ms}$) during immediate reconfiguration ($t(4) = 2.54, p = 0.0642$) before partially recovering to $1545.8 \pm 240.3\text{ ms}$. On Trial 11 alone, $40.0\%$ of users errored and median latency spiked to $2494.0\text{ ms}$. Across all post-swap prompts targeting relocated top-bar items, **$23.3\%$ ($7/30$)** resulted in participants tapping the bottom navigation bar instead of the top header. Excluding brief idle pauses ($<5,000\text{ ms}, n=81$), live user pointing yielded a statistically significant Fitts slope of **$223.0\text{ ms/bit}$** ($p = 0.0232$), virtually identical to the modeled $223.1\text{ ms/bit}$ baseline, alongside monotonic thumb-zone medians across Comfort ($980.0\text{ ms}$), Reach ($1113.0\text{ ms}$), and Stretch ($1272.0\text{ ms}$).

---

## 6. Design Implications & Conclusion

Our findings highlight the conflict between short-term product metrics and human motor ergonomics. Because initial slip rates reach $87.5\%$, unannounced swaps inflate click volume on newly promoted tabs (like *Reels*) via involuntary muscle-memory capture rather than deliberate user intent, at the cost of a $+132\%$ immediate slowdown and a permanent $21.9\%$ throughput reduction when utilities move to the top header.

We recommend four actionable guidelines for mobile UI updates:
1. **Spatial Anchoring:** Treat long-standing core utilities (*Home, Search, Notifications*) as fixed spatial anchors rather than swappable slots.
2. **Transitional Dual-Affordances:** Provide a temporary mirror shortcut or visual nudge in the vacated slot across the $\sim 13$-exposure unlearning window.
3. **Frequency-Aligned Ergonomics:** Reserve top-bar Stretch Zones for low-frequency actions (*Settings, Drafts*) and keep daily utilities within the lower Comfort/Reach arcs.
4. **Slip-Aware Analytics:** Filter rapid bounce-backs ($\le 1.5\text{ s}$) following layout updates as likely habituation slips rather than organic feature adoption.

---

## References

1. Bergstrom-Lehtovirta, J., & Oulasvirta, A. (2014). Modeling the functional area of the thumb on mobile touchscreen surfaces. *CHI '14*, 1991–2000.
2. Bi, X., Li, Y., & Zhai, S. (2013). FFitts law: modeling finger touch with Fitts' law. *CHI '13*, 1363–1372.
3. Fitts, P. M. (1954). The information capacity of the human motor system in controlling the amplitude of movement. *J. Exp. Psychol.*, 47(6), 381–391.
4. Hoober, S. (2013). How do users really hold mobile devices? *UXmatters*.
5. ISO 9241-9 (2000). Ergonomic requirements for office work with VDTs — Part 9: Non-keyboard input devices.
6. MacKenzie, I. S. (1992). Fitts' law as a research and design tool in HCI. *Human-Computer Interaction*, 7(1), 91–139.
7. Norman, D. A. (1981). Categorization of action slips. *Psychological Review*, 88(1), 1–15.
8. Shadmehr, R., Smith, M. A., & Krakauer, J. W. (2005). Error correction, sensory prediction, and motor adaptation. *Nature Neuroscience*, 8(9), 1146–1152.
