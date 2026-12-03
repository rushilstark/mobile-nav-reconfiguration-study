# Investigating the Cost of Interface Reconfiguration: An Empirical Study of Button Repositioning in Mobile Navigation

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![HCI Standard](https://img.shields.io/badge/HCI-Fitts's%20Law%20%7C%20ISO%209241--9-success.svg)](paper/Research_Paper_Report.pdf)
[![Frontend](https://img.shields.io/badge/Apparatus-HTML5%20%7C%20ES6%20%7C%20Canvas%202D-orange.svg)](index.html)
[![Analysis](https://img.shields.io/badge/Pipeline-Python%20%7C%20SciPy%20%7C%20Matplotlib-blueviolet.svg)](scripts/analyze_study.py)

An end-to-end Human–Computer Interaction (HCI) research prototype, telemetry apparatus, SciPy statistical evaluation pipeline, revised presentation deck, and research paper studying how repositioning buttons in mobile bottom navigation bars disrupts established muscle memory, triggers habituation slips, and degrades Fitts's Law pointing throughput.

---

## Submission Deliverables Quick Links

| Deliverable | Description | Path |
| :--- | :--- | :--- |
| **Interactive Prototype** | Zero-build browser mobile testbed & live dashboard | [`index.html`](index.html) |
| **Research Paper Report (PDF)** | Formatted two-column ACM/IEEE paper (Prototype, Rationale, Results) | [`paper/Research_Paper_Report.pdf`](paper/Research_Paper_Report.pdf) |
| **Research Paper Source** | Markdown & LaTeX manuscripts + 300-DPI figures | [`paper/research_paper.md`](paper/research_paper.md), [`paper/paper.tex`](paper/paper.tex) |
| **Revised Presentation Slides** | 11-slide widescreen 16:9 PDF + interactive HTML deck | [`slides/Revised_Presentation_Slides.pdf`](slides/Revised_Presentation_Slides.pdf), [`slides/presentation.html`](slides/presentation.html) |
| **3-Minute Demo Video Script** | Timestamped walkthrough guide for recording system demo | [`docs/VIDEO_DEMO_SCRIPT.md`](docs/VIDEO_DEMO_SCRIPT.md) |
| **Study Protocol & IRB Docs** | Participant instructions, NASA-TLX, and SUS questionnaires | [`docs/STUDY_PROTOCOL.md`](docs/STUDY_PROTOCOL.md) |

---

## Research Overview & Motivation

Popular mobile applications such as **Instagram** frequently modify their bottom navigation bars, migrating promoted features (like **Reels** and **Shop**) into prime thumb slots previously reserved for routine utilities such as **Search** and **Activity/Notifications**.

While raw engagement clicks on newly promoted tabs jump immediately after an update, standard product analytics cannot separate **intentional exploration** from **involuntary muscle-memory slips**. Using Fitts's Law (ISO 9241-9), Norman's schema theory of action slips, and Hoober's thumb-reach ergonomics, this system quantifies:
1. **Reconfiguration Latency Penalty ($H_1$):** Immediate deliberation slowdown ($\Delta MT$) following a swap.
2. **Action Slip Surge ($H_2$):** Frequency of *habituation slips* (tapping the old physical slot).
3. **Motor Unlearning Kinetics ($H_3$):** Exponential decay rate ($\lambda$) and unlearning half-life ($t_{1/2}$).
4. **Ergonomic Stretch Penalty ($H_4$):** Permanent throughput ($TP$) reduction when utilities relocate to top-bar stretch zones.

---

## Empirical Evaluation Summary

### Track A: Live Human Mobile Pilot ($N = 5$, $100$ Trials)
Five participants (`Rushil`, `Rishabh`, `Eesha`, `Tarang`, `Pranitha`) completed the 20-trial Quick Protocol directly on the web prototype (`data/pilot/*.csv`):
- **Immediate Swap Slowdown:** Participant mean movement time nearly doubled (**$+95.5\%$**, from **$1297.7 \pm 417.0\text{ ms}$** baseline to **$2537.0 \pm 1123.6\text{ ms}$** post-swap; $t(4) = 2.54, p = 0.0642$), before partially recovering to $1545.8 \pm 240.3\text{ ms}$.
- **Trial 11 Swap Shock:** Median tap time surged from $1011.0\text{ ms}$ to **$2494.0\text{ ms}$**, with **$40.0\%$** error rate on the first swapped trial.
- **Bottom-Bar Habit Redirects:** On **$23.3\%$ ($7/30$)** of post-swap prompts targeting relocated top-bar items (*Search*, *Activity*), participants instinctively tapped the bottom navigation bar instead.
- **Fitts's Law & Thumb Zones (active trials $<5\text{ s}, n=81$):** Yielded a significant Fitts slope of **$223.0\text{ ms/bit}$** ($p = 0.0232$) and monotonic median latency across Comfort ($980.0\text{ ms}$) $<$ Reach ($1113.0\text{ ms}$) $<$ Stretch ($1272.0\text{ ms}$).

### Track B: Scaled Biomechanical Cohort ($N = 24$, $1,440$ Trials)

| Experimental Phase | Mean MT ± SD (ms) | Error Rate (%) | Habituation Slips (%) | Fitts $R^2$ | Throughput (bps) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Phase 1: Baseline (Layout A)** | **$441.7 \pm 35.7$** | $1.67\%$ | $0.00\%$ | $0.799$ | $4.48$ |
| **Phase 2: Reconfiguration (Trials 31–38)** | **$1024.3 \pm 82.4$** | $42.19\%$ | **$42.19\%$ (Peak $87.5\%$)** | $0.050$ | $0.00$ (collapse) |
| **Phase 3: Adapted Overall (Trials 45–60)** | **$621.8 \pm 50.8$** | $2.86\%$ | $1.04\%$ | $0.922$ | $3.50$ |
| &nbsp;&nbsp;• *Adapted Bottom Bar Targets Only* | $431.0 \pm 36.5$ | — | — | — | — |
| &nbsp;&nbsp;• *Adapted Top Header Relocated Utilities* | $939.4 \pm 80.5$ | — | — | — | — |

- **Latency Surge ($H_1$):** $+582.6\text{ ms}$ ($+131.9\%$) slowdown immediately post-swap ($t(23) = 55.601, p < 0.001$, Cohen's $d = 11.349$).
- **Fitts's Law Collapse:** Linear fit collapses from $R^2 = 0.799$ to $R^2 = 0.050$ during perturbation, confirming ballistic pointing shifts to cognitive visual search.
- **Unlearning Half-Life ($H_3$):** Exponential fit yields $\lambda = 0.2267$, $t_{1/2} = 3.06\text{ trials}$, and $\approx 13.2\text{ trials}$ to $95\%$ extinction.
- **Thumb Reach ANOVA ($H_4$):** $F(2, 1078) = 5866.55, p < 0.001$ across Comfort ($345.1\text{ ms}$), Reach ($565.5\text{ ms}$), and Stretch ($938.2\text{ ms}$) zones; relocating utilities upward causes a permanent **$21.9\%$ throughput loss** ($4.48 \rightarrow 3.50\text{ bps}$).

---

## Structure of the Codebase

```text
mobile-nav-reconfiguration-study/
├── index.html                        # Entry UI: mobile device simulator + research control center
├── package.json                      # NPM metadata and local server / Python analysis scripts
├── LICENSE                           # MIT Open-Source License
├── README.md                         # Project overview, code structure guide, and setup instructions
│
├── css/
│   └── style.css                     # Responsive layout, phone mockup frames, HUD, and dark dashboard theme
│
├── js/                               # Modular ES6 Frontend Architecture (Zero build step)
│   ├── app.js                        # App controller: DOM bindings, pointerdown/up normalization, UI updates
│   ├── models.js                     # Math engine: FittsModel (Shannon ID/OLS), ErgonomicModel, HabituationModel, Statistics
│   ├── telemetry.js                  # Sub-ms Pointer Events logger, error taxonomy classifier, localStorage, CSV/JSON export
│   ├── study.js                      # StudyEngine: Layouts A/B/C, 20- & 60-trial protocols, Web Audio cues, swap triggers
│   ├── feed.js                       # FeedManager: Authentic Instagram feed (stories, photo cards, double-tap likes)
│   ├── charts.js                     # ChartEngine: Canvas 2D Adaptation Curve, Fitts OLS, Slot Heatmap, Zone Bars
│   └── simulator.js                  # ParticipantSimulator: Biomechanical human motor simulator (single & N=12 cohort)
│
├── scripts/                          # Reproducible Python Scientific & Document Pipeline
│   ├── simulate_study.py             # Generates N=24 within-subjects cohort dataset (1,440 trials)
│   ├── analyze_study.py              # SciPy pipeline: paired t-tests, one-way ANOVA, OLS, exponential curve_fit
│   ├── analyze_pilot.py              # Analyzes real participant CSV exports in data/pilot/*.csv
│   ├── generate_figures.py           # Matplotlib 300-DPI PNG + vector SVG figure generator
│   ├── build_paper_pdf.py            # Compiles HTML + figures into two-column paper/Research_Paper_Report.pdf
│   └── build_slides_pdf.py           # Generates interactive slides/presentation.html & 16:9 Revised_Presentation_Slides.pdf
│
├── data/                             # Empirical Study Data & Statistical Output
│   ├── pilot/                        # Real human participant CSV exports (N=5, 100 trials)
│   ├── pilot_results.json            # Real pilot cohort SciPy evaluation metrics
│   ├── study_dataset_n24.csv         # Scaled biomechanical cohort telemetry (24 × 60 = 1,440 rows)
│   ├── study_dataset_n24.json        # Structured JSON mirror of cohort dataset
│   └── analysis_results.json         # Complete SciPy output consumed by paper & slide builders
│
├── paper/                            # Research Paper Report & Figures
│   ├── Research_Paper_Report.pdf     # Print-ready two-column academic report (5 pages)
│   ├── research_paper.md             # Full Markdown manuscript
│   ├── paper.tex                     # ACM SIGCHI / MobileHCI LaTeX source
│   └── figures/                      # fig1_adaptation_curve, fig2_fitts_regression, fig3_ergonomic_zones, fig4_unlearning_kinetics (.png/.svg)
│
├── slides/                           # Revised Final Presentation Deck
│   ├── Revised_Presentation_Slides.pdf # 11-slide widescreen 16:9 presentation PDF
│   ├── presentation.html             # Interactive keyboard-navigable browser slide deck
│   └── assets/                       # Live captured UI screenshots embedded in slides
│
└── docs/                             # Study & Presentation Manuals
    ├── STUDY_PROTOCOL.md             # Experimenter script, phases, NASA-TLX & SUS surveys
    ├── PRESENTATION_GUIDE.md         # Verbal defense talking points and Q&A sheet
    └── VIDEO_DEMO_SCRIPT.md          # Shot-by-shot 3-minute demo video recording script
```

---

## Module Architecture & Data Flow

```text
[ User Pointer Event / Simulator ]
               │
               ▼
[ js/study.js + js/telemetry.js ]  ──► Normalizes coords to 390×776 phone screen; computes MT, DT, ID, Outcome
               │
               ├──► [ js/models.js ]    ──► Fitts OLS, Hoober Comfort/Reach/Stretch, Cohort Unlearning Half-Life
               ├──► [ js/charts.js ]    ──► Real-time Canvas 2D Adaptation Curve, Fitts Scatter, Heatmap, Zone Bars
               └──► [ Export CSV/JSON ] ──► Offline analysis via scripts/analyze_study.py (SciPy & Matplotlib)
```

### Key Classes & Responsibilities
- **`StudyEngine` (`js/study.js`)**: Defines Layout A (`[Home, Search, Create, Activity, Profile]`), Layout B (`[Home, Reels, Create, Shop, Profile]` with *Search* & *Activity* moved to the top bar), and Layout C (`[Home, Profile, Create, Activity, Search]`). Schedules trials, captures prompt timestamps at stimulus onset, triggers unannounced swaps, and synthesizes hit/slip feedback tones via the Web Audio API.
- **`TelemetryManager` (`js/telemetry.js`)**: Tracks exact `promptTimestamp`, `touchStartTimestamp`, and `touchEndTimestamp` to compute Movement Time (`MT`) and Dwell Time (`DT`). Classifies every response into `CORRECT`, `HABITUATION_SLIP`, `ADJACENT_MISS`, or `WRONG_TARGET`, persists to `localStorage`, and exports clean CSV/JSON files.
- **`FittsModel`, `ErgonomicModel`, `HabituationModel`, `Statistics` (`js/models.js`)**: Implements Shannon Index of Difficulty $\log_2(D/W + 1)$, ordinary least squares regression ($MT = a + b\cdot ID$), Hoober's radial reach zones pivoted by handedness, cohort-aggregated exponential decay fitting, and paired Student's *t*-tests.
- **`ParticipantSimulator` (`js/simulator.js`)**: Emulates single participants or a 12-subject cohort using literature-grounded motor intercepts, Fitts slopes, Gaussian spatial dispersion, and decaying habit-intrusion probabilities.
- **`ChartEngine` (`js/charts.js`)**: Renders high-DPI Canvas 2D visualizations—automatically aggregating per-trial means when cohort data is present—and updates dynamically on every completed trial.

---

## Quick Start Guide

### 1. Run the Interactive Mobile Prototype
Start any static HTTP server from the repository root (zero `npm install` or build step required):

```bash
python3 -m http.server 3000
# or: npx serve -l 3000 .
```

Open [`http://localhost:3000`](http://localhost:3000) in any desktop or mobile browser.
- **Live Trial Mode:** Choose **Quick Live Demo (20 Trials: 10 + 10)** or **Full Study (60 Trials)** and click **Start Human User Study**.
- **Cohort Simulation:** Click **Simulate Cohort (N=12)** to populate 720 trials and inspect live regression & reach charts.

### 2. Reproduce Statistical Analysis, Figures & PDFs
Requires Python 3.11+ (`numpy`, `scipy`, `matplotlib`) and Google Chrome (for headless PDF compilation):

```bash
# 1. Generate synthetic N=24 cohort dataset (1,440 trials)
python3 scripts/simulate_study.py

# 2. Run SciPy hypothesis tests, ANOVA, Fitts OLS, and curve fitting
python3 scripts/analyze_study.py

# 3. Render 300-DPI publication figures (PNG + SVG)
python3 scripts/generate_figures.py

# 4. Rebuild PDF Research Report & Revised Presentation Slides
python3 scripts/build_paper_pdf.py
python3 scripts/build_slides_pdf.py
```

---

## Author
**Rushil Reddy Chirla**  
Department of Computer Science, Stony Brook University  
Email: `rushilreddy.chirla@stonybrook.edu`
