#!/usr/bin/env python3
"""
Builds the Revised Presentation Slides (HTML interactive deck + 16:9 widescreen PDF)
at slides/presentation.html and slides/Revised_Presentation_Slides.pdf.
"""

import json
import os
import subprocess


def build_slides():
    with open("data/analysis_results.json", "r") as f:
        res = json.load(f)

    desc = res["descriptive"]
    base = desc["baseline"]
    reconfig = desc["immediate_reconfiguration"]
    adapt = desc["adapted_plateau"]
    ht = res["hypothesis_tests"]
    fitts = res["fitts_law_models"]
    zones = res["ergonomic_reach_zones"]
    kin = res["adaptation_kinetics"]

    delta_mt = round(reconfig["mean_mt"] - base["mean_mt"], 1)
    pct_slowdown = round((delta_mt / base["mean_mt"]) * 100, 1)
    tp_loss_pct = round(((fitts["baseline"]["throughput"] - fitts["adapted"]["throughput"]) / fitts["baseline"]["throughput"]) * 100, 1)

    fig_dir = os.path.abspath("paper/figures")
    asset_dir = os.path.abspath("slides/assets")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Investigating the Cost of Interface Reconfiguration — Revised Presentation Slides</title>
<style>
  @page {{
    size: 13.333in 7.5in;
    margin: 0;
  }}

  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }}

  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    background: #020617;
    color: #f8fafc;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}

  .slide {{
    width: 13.333in;
    height: 7.5in;
    padding: 0.48in 0.62in 0.45in 0.62in;
    position: relative;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    background: #0f172a;
    border-bottom: 1px solid #1e293b;
    page-break-after: always;
    break-after: page;
  }}

  .slide.light {{
    background: #ffffff;
    color: #0f172a;
  }}

  .slide.hero {{
    background: radial-gradient(circle at 82% 20%, rgba(14, 165, 233, 0.22), transparent 48%),
                radial-gradient(circle at 15% 85%, rgba(239, 68, 68, 0.14), transparent 45%),
                linear-gradient(135deg, #090d1a 0%, #0f172a 55%, #172554 100%);
    color: #f8fafc;
  }}

  /* Slide Header */
  .slide-top {{
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    border-bottom: 2px solid #e2e8f0;
    padding-bottom: 0.14in;
    margin-bottom: 0.22in;
  }}
  .slide:not(.light) .slide-top {{
    border-bottom-color: #334155;
  }}

  .slide-kicker {{
    font-size: 10.5pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #0284c7;
    margin-bottom: 3pt;
  }}
  .slide:not(.light) .slide-kicker {{
    color: #38bdf8;
  }}

  .slide-title {{
    font-size: 23pt;
    font-weight: 800;
    letter-spacing: -0.02em;
    line-height: 1.15;
  }}

  .slide-tag {{
    font-size: 10pt;
    font-weight: 600;
    padding: 4pt 10pt;
    border-radius: 999px;
    background: #eff6ff;
    color: #1d4ed8;
    border: 1px solid #bfdbfe;
  }}
  .slide:not(.light) .slide-tag {{
    background: rgba(56, 189, 248, 0.12);
    color: #7dd3fc;
    border-color: rgba(56, 189, 248, 0.35);
  }}

  /* Slide Body */
  .slide-body {{
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }}

  .grid-2 {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 0.34in;
    align-items: center;
  }}
  .grid-2-asym {{
    display: grid;
    grid-template-columns: 1.18fr 0.82fr;
    gap: 0.32in;
    align-items: center;
  }}
  .grid-2-left {{
    display: grid;
    grid-template-columns: 0.85fr 1.15fr;
    gap: 0.32in;
    align-items: center;
  }}
  .grid-4 {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 0.22in;
  }}
  .grid-3 {{
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    gap: 0.22in;
  }}

  /* Cards */
  .card {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 10pt;
    padding: 0.20in 0.24in;
  }}
  .slide:not(.light) .card {{
    background: rgba(30, 41, 59, 0.78);
    border-color: #334155;
  }}
  .card.blue-accent {{ border-left: 5pt solid #2563eb; }}
  .card.red-accent {{ border-left: 5pt solid #dc2626; background: #fef2f2; }}
  .card.green-accent {{ border-left: 5pt solid #059669; background: #ecfdf5; }}
  .card.amber-accent {{ border-left: 5pt solid #d97706; background: #fffbeb; }}

  .card h3 {{
    font-size: 13.5pt;
    font-weight: 700;
    margin-bottom: 7pt;
    color: #0f172a;
  }}
  .slide:not(.light) .card h3 {{
    color: #f8fafc;
  }}
  .card p, .card li {{
    font-size: 11.2pt;
    line-height: 1.42;
    color: #334155;
  }}
  .slide:not(.light) .card p, .slide:not(.light) .card li {{
    color: #cbd5e1;
  }}

  /* Big KPI Tiles */
  .kpi-stack {{
    display: flex;
    flex-direction: column;
    gap: 0.14in;
  }}
  .kpi {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-left: 5pt solid #0284c7;
    border-radius: 8pt;
    padding: 0.13in 0.18in;
  }}
  .kpi.danger {{ border-left-color: #dc2626; background: #fef2f2; }}
  .kpi.success {{ border-left-color: #059669; background: #ecfdf5; }}
  .kpi-label {{
    font-size: 9.5pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: #475569;
  }}
  .kpi-val {{
    font-size: 21pt;
    font-weight: 800;
    color: #0f172a;
    margin: 2pt 0;
  }}
  .kpi.danger .kpi-val {{ color: #b91c1c; }}
  .kpi.success .kpi-val {{ color: #047857; }}
  .kpi-sub {{
    font-size: 9.8pt;
    color: #475569;
  }}

  /* Nav Bar Mockup Visuals */
  .nav-mockup {{
    background: #000000;
    border: 2px solid #334155;
    border-radius: 12pt;
    padding: 0.14in 0.16in;
    color: #ffffff;
    margin-top: 8pt;
  }}
  .nav-mockup-row {{
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 6pt;
    text-align: center;
  }}
  .nav-slot {{
    padding: 8pt 4pt;
    border-radius: 7pt;
    background: #111827;
    font-size: 9.5pt;
    font-weight: 600;
    border: 1px solid #1f2937;
  }}
  .nav-slot.swapped {{
    background: rgba(239, 68, 68, 0.22);
    border-color: #ef4444;
    color: #fca5a5;
  }}
  .nav-slot.anchor {{
    background: rgba(56, 189, 248, 0.16);
    border-color: #38bdf8;
    color: #7dd3fc;
  }}

  /* Tables */
  table.slide-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 10.5pt;
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 8pt;
    overflow: hidden;
  }}
  table.slide-table th {{
    background: #0f172a;
    color: #ffffff;
    padding: 8pt 10pt;
    text-align: left;
    font-weight: 700;
  }}
  table.slide-table td {{
    padding: 8pt 10pt;
    border-bottom: 1px solid #e2e8f0;
    color: #1e293b;
  }}
  table.slide-table tr:nth-child(even) td {{
    background: #f8fafc;
  }}
  table.slide-table tr.highlight-row td {{
    background: #fef2f2;
    font-weight: 700;
    color: #991b1b;
  }}

  /* Images */
  .chart-frame {{
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 10pt;
    padding: 8pt;
    text-align: center;
  }}
  .chart-frame img {{
    max-width: 100%;
    max-height: 4.95in;
    width: auto;
    height: auto;
    display: block;
    margin: 0 auto;
  }}

  .eq-pill {{
    background: #0f172a;
    color: #38bdf8;
    font-family: "Georgia", serif;
    font-size: 13pt;
    padding: 8pt 12pt;
    border-radius: 7pt;
    margin: 6pt 0;
    text-align: center;
  }}

  /* Footer */
  .slide-footer {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 9pt;
    color: #64748b;
    padding-top: 0.10in;
    border-top: 1px solid #e2e8f0;
  }}
  .slide:not(.light) .slide-footer {{
    color: #94a3b8;
    border-top-color: #1e293b;
  }}

  /* Hero Specific */
  .hero-pills {{
    display: flex;
    gap: 10pt;
    flex-wrap: wrap;
    margin-bottom: 0.25in;
  }}
  .hero-pill {{
    background: rgba(56, 189, 248, 0.14);
    border: 1px solid rgba(56, 189, 248, 0.45);
    color: #7dd3fc;
    font-size: 10.5pt;
    font-weight: 600;
    padding: 5pt 12pt;
    border-radius: 999px;
  }}
  .hero-title {{
    font-size: 34pt;
    font-weight: 800;
    line-height: 1.15;
    letter-spacing: -0.025em;
    margin-bottom: 0.18in;
    color: #ffffff;
  }}
  .hero-subtitle {{
    font-size: 16pt;
    font-weight: 400;
    color: #cbd5e1;
    line-height: 1.4;
    max-width: 10.2in;
    margin-bottom: 0.38in;
  }}
  .hero-meta {{
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    border-top: 1px solid #334155;
    padding-top: 0.22in;
  }}

  /* Timeline */
  .timeline {{
    display: grid;
    grid-template-columns: 1fr 0.35in 1fr 0.35in 1fr;
    align-items: stretch;
    margin-bottom: 0.22in;
  }}
  .t-arrow {{
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 22pt;
    font-weight: 800;
    color: #0284c7;
  }}

  ul.clean {{
    padding-left: 16pt;
  }}
  ul.clean li {{
    margin-bottom: 6pt;
  }}

  /* Interactive Web Nav (Hidden in Print) */
  @media screen {{
    body {{
      padding: 20px 0 70px 0;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 24px;
    }}
    .slide {{
      box-shadow: 0 20px 50px rgba(0, 0, 0, 0.65);
      border-radius: 10px;
    }}
    .presenter-bar {{
      position: fixed;
      bottom: 14px;
      left: 50%;
      transform: translateX(-50%);
      background: rgba(15, 23, 42, 0.94);
      border: 1px solid #334155;
      padding: 8px 16px;
      border-radius: 999px;
      display: flex;
      align-items: center;
      gap: 14px;
      z-index: 999;
      color: #e2e8f0;
      font-size: 13px;
      box-shadow: 0 10px 25px rgba(0, 0, 0, 0.5);
    }}
    .presenter-bar button {{
      background: #0284c7;
      color: #fff;
      border: none;
      padding: 5px 12px;
      border-radius: 999px;
      cursor: pointer;
      font-weight: 600;
    }}
  }}
  @media print {{
    .presenter-bar {{ display: none !important; }}
    body {{ background: none; }}
    .slide {{ border-bottom: none; }}
  }}
</style>
</head>
<body>

  <!-- SLIDE 1: TITLE -->
  <section class="slide hero">
    <div style="margin-top: 0.35in;">
      <div class="hero-pills">
        <span class="hero-pill">Empirical HCI Evaluation</span>
        <span class="hero-pill">ISO 9241-9 Fitts's Law</span>
        <span class="hero-pill">Motor Habituation &amp; Action Slips</span>
        <span class="hero-pill">N = {res['sample_size']} &bull; {res['total_trials']:,} Trials</span>
      </div>
      <h1 class="hero-title">Investigating the Cost of Interface Reconfiguration:<br>An Empirical Study of Button Repositioning in Mobile Navigation</h1>
      <p class="hero-subtitle">Quantifying task completion latency, involuntary habituation slips, motor unlearning kinetics, and permanent thumb-reach penalties when mobile apps relocate core navigation buttons.</p>
    </div>
    <div class="hero-meta">
      <div>
        <div style="font-size: 15pt; font-weight: 700; color: #ffffff;">Rushil Reddy Chirla</div>
        <div style="font-size: 11.5pt; color: #94a3b8;">Department of Computer Science, Stony Brook University &bull; rushilreddy.chirla@stonybrook.edu</div>
      </div>
      <div style="text-align: right; color: #7dd3fc; font-size: 11pt; font-weight: 600;">
        Final Revised Presentation<br>Prototype &bull; Rationale &bull; Empirical Evaluation
      </div>
    </div>
  </section>

  <!-- SLIDE 2: MOTIVATION & REAL-WORLD CONTEXT -->
  <section class="slide light">
    <div class="slide-top">
      <div>
        <div class="slide-kicker">01 &bull; Problem &amp; Motivation</div>
        <h2 class="slide-title">The Hidden Cost of Mobile Layout Swaps</h2>
      </div>
      <span class="slide-tag">Case Study: Instagram Redesign</span>
    </div>
    <div class="slide-body">
      <div class="grid-2">
        <div style="display: flex; flex-direction: column; gap: 0.18in;">
          <div class="card blue-accent">
            <h3>Before: Classic Layout A (Habituated Schema)</h3>
            <p>Users interact with bottom bars tens to hundreds of times daily, forming <strong>open-loop ballistic muscle memory</strong> for routine utilities (<em>Search</em> in Slot 2, <em>Activity</em> in Slot 4).</p>
            <div class="nav-mockup">
              <div class="nav-mockup-row">
                <div class="nav-slot">1. Home</div>
                <div class="nav-slot anchor">2. Search</div>
                <div class="nav-slot">3. Create</div>
                <div class="nav-slot anchor">4. Activity</div>
                <div class="nav-slot">5. Profile</div>
              </div>
            </div>
          </div>
          <div class="card red-accent">
            <h3>After: Layout B (Reels &amp; Shop Swap)</h3>
            <p>Routine <em>Search</em> &amp; <em>Activity</em> were evicted to the top header; promoted features (<em>Reels</em>, <em>Shop</em>) occupied the vacated prime thumb slots.</p>
            <div class="nav-mockup">
              <div class="nav-mockup-row">
                <div class="nav-slot">1. Home</div>
                <div class="nav-slot swapped">2. Reels ⚡</div>
                <div class="nav-slot">3. Create</div>
                <div class="nav-slot swapped">4. Shop ⚡</div>
                <div class="nav-slot">5. Profile</div>
              </div>
            </div>
          </div>
        </div>
        <div class="kpi-stack">
          <div class="card">
            <h3>The Core HCI Conflict</h3>
            <ul class="clean">
              <li><strong>Business Analytics Illusion:</strong> Clicks on newly inserted tabs spike immediately after an app update.</li>
              <li><strong>Human Motor Reality:</strong> Standard click analytics fail to separate <em>intentional discovery</em> from <em>involuntary muscle-memory slips</em>.</li>
              <li><strong>Dual Usability Tax:</strong> Users incur immediate surprise delays plus permanent ergonomic strain when daily utilities move to upper screen edges.</li>
            </ul>
          </div>
          <div class="kpi danger">
            <div class="kpi-label">Central Research Question</div>
            <div class="kpi-val" style="font-size: 16.5pt;">How long does it take to unlearn a motor habit — and at what throughput cost?</div>
          </div>
        </div>
      </div>
    </div>
    <div class="slide-footer">
      <span>Investigating Interface Reconfiguration in Mobile Navigation</span>
      <span>Slide 2 / 11</span>
    </div>
  </section>

  <!-- SLIDE 3: RESEARCH RATIONALE & HYPOTHESES -->
  <section class="slide light">
    <div class="slide-top">
      <div>
        <div class="slide-kicker">02 &bull; Research Rationale</div>
        <h2 class="slide-title">Research Questions &amp; Testable Hypotheses</h2>
      </div>
      <span class="slide-tag">Four Empirical Axes</span>
    </div>
    <div class="slide-body">
      <div class="grid-4">
        <div class="card red-accent">
          <h3>H<sub>1</sub>: Reconfiguration Latency Penalty</h3>
          <p>Sudden button repositioning disrupts open-loop pointing, forcing cognitive surprise and visual scanning that sharply increases movement time (<i>&Delta;MT</i> &gt; 0).</p>
        </div>
        <div class="card amber-accent">
          <h3>H<sub>2</sub>: Action Slip Surge</h3>
          <p>Negative motor transfer causes users to involuntarily tap the <strong>old physical slot</strong> (<em>habituation slips</em>) rather than random fat-finger misses.</p>
        </div>
        <div class="card blue-accent">
          <h3>H<sub>3</sub>: Exponential Unlearning Kinetics</h3>
          <p>Post-swap error rates extinguish smoothly following exponential decay, with measurable half-life (<i>t</i><sub>1/2</sub>), while bottom-bar speeds return to baseline.</p>
        </div>
        <div class="card green-accent">
          <h3>H<sub>4</sub>: Ergonomic Stretch Penalty</h3>
          <p>Moving routine actions out of the bottom thumb arc to the top header permanently degrades Fitts's Law throughput (<i>TP</i>) even after adaptation.</p>
        </div>
      </div>
    </div>
    <div class="slide-footer">
      <span>Investigating Interface Reconfiguration in Mobile Navigation</span>
      <span>Slide 3 / 11</span>
    </div>
  </section>

  <!-- SLIDE 4: THEORETICAL MODELING -->
  <section class="slide light">
    <div class="slide-top">
      <div>
        <div class="slide-kicker">03 &bull; Theoretical Framework</div>
        <h2 class="slide-title">Human Motor &amp; Ergonomic Performance Models</h2>
      </div>
      <span class="slide-tag">ISO 9241-9 &bull; Norman &bull; Hoober</span>
    </div>
    <div class="slide-body">
      <div class="grid-2">
        <div class="card">
          <h3>1. Fitts's Law (Shannon Formulation)</h3>
          <div class="eq-pill">MT = a + b &middot; log<sub>2</sub>(D / W + 1), &nbsp;&nbsp; TP = 1 / b</div>
          <p>Models rapid ballistic pointing from resting thumb posture (distance <i>D</i>) to navigation button width (<i>W</i> = 78 px). Slope <i>b</i> captures motor information capacity; breakdown in <i>R</i><sup>2</sup> signals loss of pointing automaticity.</p>
        </div>
        <div class="card">
          <h3>2. Norman's Motor Schema Theory</h3>
          <div class="eq-pill">Intention ("Search") &rarr; Hijacked Schema ("Tap Slot 2")</div>
          <p>Over-learned routines execute without visual confirmation. When Slot 2 mutates to <em>Reels</em>, ballistic motor execution completes before visual feedback can inhibit the tap &mdash; producing a <strong>Habituation Slip</strong>.</p>
        </div>
        <div class="card">
          <h3>3. Exponential Adaptation Kinetics</h3>
          <div class="eq-pill">E(t) = E<sub>&infin;</sub> + (E<sub>0</sub> &minus; E<sub>&infin;</sub>)e<sup>&minus;&lambda;t</sup>, &nbsp;&nbsp; t<sub>1/2</sub> = ln(2) / &lambda;</div>
          <p>Quantifies how rapidly negative motor transfer decays across post-swap trials <i>t</i>, estimating both unlearning half-life (<i>t</i><sub>1/2</sub>) and 95% schema recovery threshold (<i>t</i><sub>95%</sub>).</p>
        </div>
        <div class="card">
          <h3>4. Hoober's 49% Thumb Reach Arcs</h3>
          <div class="eq-pill" style="font-size: 11.3pt;">r<sub>norm</sub> = D / diag &isin; {{Comfort &lt;0.22, Reach &lt;0.36, Stretch &ge;0.36}}</div>
          <p>Single-handed thumb pivots around the lower palm corner. Opposite corners and top headers fall inside the <strong>Stretch Zone</strong>, enforcing wrist yaw and re-grip delays.</p>
        </div>
      </div>
    </div>
    <div class="slide-footer">
      <span>Investigating Interface Reconfiguration in Mobile Navigation</span>
      <span>Slide 4 / 11</span>
    </div>
  </section>

  <!-- SLIDE 5: RESEARCH PROTOTYPE SYSTEM -->
  <section class="slide">
    <div class="slide-top">
      <div>
        <div class="slide-kicker">04 &bull; Interactive Prototype</div>
        <h2 class="slide-title">End-to-End Mobile Testbed &amp; Live Dashboard</h2>
      </div>
      <span class="slide-tag">Zero-Build HTML5 / ES6 / SciPy</span>
    </div>
    <div class="slide-body">
      <div class="grid-2-asym">
        <div class="chart-frame" style="background: #020617; border-color: #334155; padding: 6pt;">
          <img src="file://{asset_dir}/prototype_dashboard.png" alt="Prototype Dashboard" style="max-height: 5.25in; border-radius: 6pt;">
        </div>
        <div style="display: flex; flex-direction: column; gap: 0.14in;">
          <div class="card">
            <h3>Authentic Mobile Context (<code>feed.js</code>)</h3>
            <p>Instagram-like feed with stories, photo cards, double-tap likes inside a 390&times;820 px frame (iPhone 15 / Pixel 8).</p>
          </div>
          <div class="card">
            <h3>Sub-ms Telemetry (<code>telemetry.js</code>)</h3>
            <p>Pointer Events capture viewport coordinates, MT, Dwell Time, <i>ID</i>, thumb zone, and classify Habit Slips vs. Adjacent Misses.</p>
          </div>
          <div class="card">
            <h3>Thumb Reach Overlay &amp; Audio Cues</h3>
            <p>Dynamic Hoober comfort/reach/stretch arcs for left/right thumbs + Web Audio hit/slip feedback + 20-trial Quick Demo mode.</p>
          </div>
          <div class="card">
            <h3>Live Canvas Charts &amp; Export</h3>
            <p>Real-time Adaptation Curve, Fitts OLS, Slot Heatmap, Zone Bar Chart, N=12 cohort simulator, and CSV/JSON export.</p>
          </div>
        </div>
      </div>
    </div>
    <div class="slide-footer">
      <span>Investigating Interface Reconfiguration in Mobile Navigation</span>
      <span>Slide 5 / 11</span>
    </div>
  </section>

  <!-- SLIDE 6: EXPERIMENTAL PROTOCOL & TAXONOMY -->
  <section class="slide light">
    <div class="slide-top">
      <div>
        <div class="slide-kicker">05 &bull; Methodology</div>
        <h2 class="slide-title">Within-Subjects Protocol (N = {res['sample_size']}, {res['total_trials']:,} Trials)</h2>
      </div>
      <span class="slide-tag">3-Phase Longitudinal Block Design</span>
    </div>
    <div class="slide-body">
      <div class="timeline">
        <div class="card blue-accent">
          <h3>Phase 1: Baseline (Trials 1–30)</h3>
          <p><strong>Classic Layout A:</strong><br><code>[Home, Search, Create, Activity, Profile]</code></p>
          <p style="margin-top: 6pt;">Builds strong ballistic motor schemas and calibrates baseline Fitts's Law throughput.</p>
        </div>
        <div class="t-arrow">&rarr;</div>
        <div class="card red-accent">
          <h3>Phase 2: Swap (Trials 31–38)</h3>
          <p><strong>Reconfigured Layout B:</strong><br><em>Search &amp; Activity</em> moved to top bar; <em>Reels &amp; Shop</em> take Slots 2 &amp; 4.</p>
          <p style="margin-top: 6pt;">Stress-tests displaced targets immediately after unannounced update.</p>
        </div>
        <div class="t-arrow">&rarr;</div>
        <div class="card green-accent">
          <h3>Phase 3: Adaptation (Trials 39–60)</h3>
          <p><strong>Sustained Layout B:</strong><br>Mixed randomized targets across bottom bar and top header.</p>
          <p style="margin-top: 6pt;">Trials 45–60 measure unlearning half-life and adapted plateau.</p>
        </div>
      </div>

      <table class="slide-table">
        <thead>
          <tr>
            <th>Telemetry Error Taxonomy</th>
            <th>Detection Condition</th>
            <th>Cognitive / Motor Meaning</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>CORRECT</strong></td>
            <td><code>tappedTargetId === targetId</code></td>
            <td>Intended navigation feature accurately acquired.</td>
          </tr>
          <tr class="highlight-row">
            <td><strong>HABITUATION_SLIP</strong></td>
            <td><code>block !== 'baseline' &amp;&amp; tappedSlot === oldSlot</code></td>
            <td>Muscle memory executed pre-swap motor schema (tapped Reels when seeking Search).</td>
          </tr>
          <tr>
            <td><strong>ADJACENT_MISS</strong></td>
            <td><code>|tappedSlot &minus; targetSlot| === 1</code> (non-habit)</td>
            <td>Physical fat-finger boundary error / motor noise.</td>
          </tr>
          <tr>
            <td><strong>WRONG_TARGET</strong></td>
            <td>Unrelated non-adjacent slot</td>
            <td>Visual search disorientation.</td>
          </tr>
        </tbody>
      </table>
    </div>
    <div class="slide-footer">
      <span>Investigating Interface Reconfiguration in Mobile Navigation</span>
      <span>Slide 6 / 11</span>
    </div>
  </section>

  <!-- SLIDE 7: EVALUATION RESULTS 1 — ADAPTATION CURVE -->
  <section class="slide light">
    <div class="slide-top">
      <div>
        <div class="slide-kicker">06 &bull; Evaluation Results (H<sub>1</sub> &amp; H<sub>2</sub>)</div>
        <h2 class="slide-title">Reconfiguration Latency Penalty &amp; Action Slip Surge</h2>
      </div>
      <span class="slide-tag">Paired t-test: p &lt; 0.001</span>
    </div>
    <div class="slide-body">
      <div class="grid-2-asym">
        <div class="chart-frame">
          <img src="file://{fig_dir}/fig1_adaptation_curve.png" alt="Adaptation Curve">
        </div>
        <div class="kpi-stack">
          <div class="kpi danger">
            <div class="kpi-label">Latency Penalty (&Delta;MT)</div>
            <div class="kpi-val">+{delta_mt} ms (+{pct_slowdown}%)</div>
            <div class="kpi-sub">{base['mean_mt']} ms &rarr; {reconfig['mean_mt']} ms | t({ht['H1_latency_penalty']['df']}) = {ht['H1_latency_penalty']['t']}, d = {ht['H1_latency_penalty']['cohen_d']}</div>
          </div>
          <div class="kpi danger">
            <div class="kpi-label">Peak Habituation Slip Rate</div>
            <div class="kpi-val">{kin['peak_slip_pct']}% on Trial 31</div>
            <div class="kpi-sub">100% of Phase 2 errors ({reconfig['error_rate_pct']}%) were Habit Slips</div>
          </div>
          <div class="kpi">
            <div class="kpi-label">The Vanity Metric Trap</div>
            <div class="kpi-sub" style="font-size: 10.5pt; color: #1e293b; line-height: 1.4;">Nearly 9 out of 10 first exposures to promoted slots result from involuntary muscle-memory capture rather than genuine user intent.</div>
          </div>
        </div>
      </div>
    </div>
    <div class="slide-footer">
      <span>Investigating Interface Reconfiguration in Mobile Navigation</span>
      <span>Slide 7 / 11</span>
    </div>
  </section>

  <!-- SLIDE 8: EVALUATION RESULTS 2 — FITTS COLLAPSE -->
  <section class="slide light">
    <div class="slide-top">
      <div>
        <div class="slide-kicker">07 &bull; Evaluation Results (Fitts's Law)</div>
        <h2 class="slide-title">Collapse of Ballistic Pointing &amp; Permanent Throughput Loss</h2>
      </div>
      <span class="slide-tag">OLS Regression Breakdown</span>
    </div>
    <div class="slide-body">
      <div class="grid-2-asym">
        <div class="chart-frame">
          <img src="file://{fig_dir}/fig2_fitts_regression.png" alt="Fitts Regression">
        </div>
        <div style="display: flex; flex-direction: column; gap: 0.16in;">
          <table class="slide-table">
            <thead>
              <tr>
                <th>Phase</th>
                <th>Fitts Model (MT)</th>
                <th>R<sup>2</sup></th>
                <th>TP (bps)</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>Baseline (A)</strong></td>
                <td>{fitts['baseline']['a']:.1f} + {fitts['baseline']['b']:.1f}&middot;ID</td>
                <td><strong>{fitts['baseline']['r2']:.3f}</strong></td>
                <td><strong>{fitts['baseline']['throughput']:.2f}</strong></td>
              </tr>
              <tr class="highlight-row">
                <td><strong>Swap (Phase 2)</strong></td>
                <td>{fitts['reconfiguration']['a']:.0f} &minus; {abs(fitts['reconfiguration']['b']):.0f}&middot;ID</td>
                <td><strong>{fitts['reconfiguration']['r2']:.3f}</strong></td>
                <td><strong>0.00</strong></td>
              </tr>
              <tr>
                <td><strong>Adapted (B)</strong></td>
                <td>{fitts['adapted']['a']:.1f} + {fitts['adapted']['b']:.1f}&middot;ID</td>
                <td><strong>{fitts['adapted']['r2']:.3f}</strong></td>
                <td><strong>{fitts['adapted']['throughput']:.2f}</strong></td>
              </tr>
            </tbody>
          </table>
          <div class="kpi">
            <div class="kpi-label">Why Did R<sup>2</sup> Collapse to {fitts['reconfiguration']['r2']:.2f}?</div>
            <div class="kpi-sub" style="font-size: 10.5pt; color: #1e293b; line-height: 1.4;">Under unexpected layout swaps, motor execution halts and shifts into <strong>cognitive visual search</strong> &mdash; time is no longer governed by distance/width geometry.</div>
          </div>
          <div class="kpi danger">
            <div class="kpi-label">Long-Term Throughput Loss</div>
            <div class="kpi-val">&minus;{tp_loss_pct}% ({fitts['baseline']['throughput']} &rarr; {fitts['adapted']['throughput']} bps)</div>
            <div class="kpi-sub">Permanent slowdown caused by top-header displacement.</div>
          </div>
        </div>
      </div>
    </div>
    <div class="slide-footer">
      <span>Investigating Interface Reconfiguration in Mobile Navigation</span>
      <span>Slide 8 / 11</span>
    </div>
  </section>

  <!-- SLIDE 9: EVALUATION RESULTS 3 — UNLEARNING & ERGONOMICS -->
  <section class="slide light">
    <div class="slide-top">
      <div>
        <div class="slide-kicker">08 &bull; Evaluation Results (H<sub>3</sub> &amp; H<sub>4</sub>)</div>
        <h2 class="slide-title">Unlearning Half-Life &amp; Ergonomic Thumb Zone Penalty</h2>
      </div>
      <span class="slide-tag">ANOVA: F(2, 1078) = 5866.55, p &lt; 0.001</span>
    </div>
    <div class="slide-body">
      <div class="grid-2" style="align-items: start;">
        <div>
          <div class="chart-frame">
            <img src="file://{fig_dir}/fig4_unlearning_kinetics.png" alt="Unlearning Kinetics" style="max-height: 3.45in;">
          </div>
          <div class="card blue-accent" style="margin-top: 0.12in; padding: 0.12in 0.16in;">
            <h3>Motor Schema Unlearning (H<sub>3</sub>)</h3>
            <p>Decay rate <b>&lambda; = {kin['estimated_decay_constant']:.4f}</b> yields half-life <b>t<sub>1/2</sub> = {kin['half_life_trials']} trials</b> and <b>{kin['trials_to_95pct_recovery']} trials</b> to 95% extinction. Bottom-bar targets recover fully (<b>{adapt['bottom_bar_mean_mt']} ms</b> vs. {base['mean_mt']} ms).</p>
          </div>
        </div>
        <div>
          <div class="chart-frame">
            <img src="file://{fig_dir}/fig3_ergonomic_zones.png" alt="Ergonomic Zones" style="max-height: 3.45in;">
          </div>
          <div class="card red-accent" style="margin-top: 0.12in; padding: 0.12in 0.16in;">
            <h3>Permanent Top-Bar Stretch Penalty (H<sub>4</sub>)</h3>
            <p>Comfort (<b>{zones['comfort']['mean_mt']} ms</b>) &lt; Reach (<b>{zones['reach']['mean_mt']} ms</b>) &lt; Stretch (<b>{zones['stretch']['mean_mt']} ms</b>). Moving Search &amp; Activity upward leaves them stuck at <b>{adapt['top_bar_mean_mt']} ms</b> (<i>d</i> = {ht['H4_top_bar_relocation_penalty']['cohen_d']}).</p>
          </div>
        </div>
      </div>
    </div>
    <div class="slide-footer">
      <span>Investigating Interface Reconfiguration in Mobile Navigation</span>
      <span>Slide 9 / 11</span>
    </div>
  </section>

  <!-- SLIDE 10: DESIGN GUIDELINES -->
  <section class="slide light">
    <div class="slide-top">
      <div>
        <div class="slide-kicker">09 &bull; Actionable Takeaways</div>
        <h2 class="slide-title">Four Evidence-Based Guidelines for Mobile UI Updates</h2>
      </div>
      <span class="slide-tag">Engineering &amp; Product Guidance</span>
    </div>
    <div class="slide-body">
      <div class="grid-4">
        <div class="card blue-accent">
          <h3>1. Spatial Anchoring of Routines</h3>
          <p>Buttons anchored for &ge;6 months (<em>Home, Search, Notifications</em>) form deep motor schemas. Treat them as <strong>spatially invariant fixtures</strong> rather than swappable promo slots.</p>
        </div>
        <div class="card green-accent">
          <h3>2. Transitional Dual-Affordances</h3>
          <p>When migration is unavoidable, maintain a temporary <strong>mirror shortcut</strong> or directional nudge in the vacated slot across the ~13-exposure unlearning window.</p>
        </div>
        <div class="card amber-accent">
          <h3>3. Frequency-Aligned Ergonomics</h3>
          <p>Reserve top-bar Stretch Zones ({zones['stretch']['mean_mt']} ms) for low-frequency settings; keep high-frequency daily actions inside bottom Comfort/Reach zones.</p>
        </div>
        <div class="card red-accent">
          <h3>4. Slip-Aware Bounce Telemetry</h3>
          <p>Product analytics must filter <strong>rapid exits (&le;1.5 s)</strong> following navigation updates as involuntary habit slips rather than true feature discovery.</p>
        </div>
      </div>
    </div>
    <div class="slide-footer">
      <span>Investigating Interface Reconfiguration in Mobile Navigation</span>
      <span>Slide 10 / 11</span>
    </div>
  </section>

  <!-- SLIDE 11: SUMMARY & CONCLUSION -->
  <section class="slide hero">
    <div class="slide-top">
      <div>
        <div class="slide-kicker">10 &bull; Conclusion &amp; Future Work</div>
        <h2 class="slide-title" style="color: #fff;">Summary of Contributions</h2>
      </div>
      <span class="slide-tag">Questions &amp; Live Demo</span>
    </div>
    <div class="slide-body">
      <div class="grid-3" style="margin-bottom: 0.28in;">
        <div class="card">
          <h3>1. Research Prototype</h3>
          <p>Built an authentic Instagram-style mobile testbed with sub-ms Pointer Events telemetry, Hoober thumb-reach overlays, live Canvas analytics, and a cohort simulator.</p>
        </div>
        <div class="card">
          <h3>2. Empirical Quantification</h3>
          <p>Demonstrated a <strong>+{delta_mt} ms</strong> surprise tax, <strong>{kin['peak_slip_pct']}%</strong> peak slip rate, Fitts's Law collapse (<i>R</i><sup>2</sup>=0.05), <strong>{kin['half_life_trials']}-trial</strong> half-life, and <strong>&minus;{tp_loss_pct}%</strong> throughput loss.</p>
        </div>
        <div class="card">
          <h3>3. Limitations &amp; Next Steps</h3>
          <p>N=24 cohort simulated using literature motor priors; prototype is deployment-ready for multi-day live smartphone field studies across age groups &amp; hand sizes.</p>
        </div>
      </div>
      <div style="text-align: center; padding: 0.22in; background: rgba(15, 23, 42, 0.7); border: 1px solid #334155; border-radius: 10pt;">
        <div style="font-size: 16pt; font-weight: 700; color: #38bdf8; margin-bottom: 4pt;">Thank You &mdash; Ready for Live System Walkthrough &amp; Questions</div>
        <div style="font-size: 11pt; color: #cbd5e1;">Deliverables: Interactive Web Prototype &bull; Python/SciPy Pipeline &bull; Research Paper PDF &bull; Video Walkthrough &bull; GitHub Repository</div>
      </div>
    </div>
    <div class="slide-footer">
      <span>Rushil Reddy Chirla &bull; Stony Brook University</span>
      <span>Slide 11 / 11</span>
    </div>
  </section>

  <!-- Interactive Browser Presentation Bar (hidden in PDF export) -->
  <div class="presenter-bar" id="presenter-bar">
    <button onclick="scrollSlide(-1)">&larr; Prev</button>
    <span id="slide-indicator">Scroll or Use Arrow Keys &bull; 11 Slides</span>
    <button onclick="scrollSlide(1)">Next &rarr;</button>
  </div>

  <script>
    let currentSlide = 0;
    const slides = Array.from(document.querySelectorAll('.slide'));
    function scrollSlide(delta) {{
      currentSlide = Math.max(0, Math.min(slides.length - 1, currentSlide + delta));
      slides[currentSlide].scrollIntoView({{ behavior: 'smooth', block: 'center' }});
      document.getElementById('slide-indicator').textContent = `Slide ${{currentSlide + 1}} / ${{slides.length}}`;
    }}
    window.addEventListener('keydown', (e) => {{
      if (e.key === 'ArrowRight' || e.key === 'ArrowDown' || e.key === ' ') {{ e.preventDefault(); scrollSlide(1); }}
      if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') {{ e.preventDefault(); scrollSlide(-1); }}
    }});
  </script>
</body>
</html>
"""

    os.makedirs("slides", exist_ok=True)
    html_path = os.path.abspath("slides/presentation.html")
    pdf_path = os.path.abspath("slides/Revised_Presentation_Slides.pdf")

    with open(html_path, "w") as f:
        f.write(html)

    chrome_bin = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    cmd = [
        chrome_bin,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--user-data-dir=/tmp/chrome_pdf_profile",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        f"file://{html_path}",
    ]
    subprocess.run(cmd, check=True)
    print(f"Successfully generated {html_path} and {pdf_path}")


if __name__ == "__main__":
    build_slides()
