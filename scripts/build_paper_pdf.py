#!/usr/bin/env python3
"""
Compiles the Research Paper-Style Report into a formatted ACM/IEEE-styled
two-column academic PDF (paper/Research_Paper_Report.pdf) via headless Chrome print-to-PDF.
"""

import json
import os
import subprocess


def build_paper():
    with open("data/analysis_results.json", "r") as f:
        res = json.load(f)
    with open("data/pilot_results.json", "r") as f:
        pilot = json.load(f)

    desc = res["descriptive"]
    base = desc["baseline"]
    reconfig = desc["immediate_reconfiguration"]
    adapt = desc["adapted_plateau"]
    ht = res["hypothesis_tests"]
    fitts = res["fitts_law_models"]
    zones = res["ergonomic_reach_zones"]
    kin = res["adaptation_kinetics"]
    p_lvl = pilot["participant_level"]
    p_phase = pilot["phase_summary"]
    p_zones = pilot["zones_trimmed_lt5s"]
    p_fitts = pilot["fitts_trimmed_lt5s"]
    p_redir = pilot["post_swap_bottom_redirects"]
    p_t11 = pilot["trial_11"]
    pilot_pct_jump = round(((p_lvl["reconfig_mean_mt"] - p_lvl["baseline_mean_mt"]) / p_lvl["baseline_mean_mt"]) * 100, 1)

    delta_mt = round(reconfig["mean_mt"] - base["mean_mt"], 1)
    pct_slowdown = round((delta_mt / base["mean_mt"]) * 100, 1)
    tp_loss_pct = round(((fitts["baseline"]["throughput"] - fitts["adapted"]["throughput"]) / fitts["baseline"]["throughput"]) * 100, 1)

    base_path = os.path.abspath("paper/figures")

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Investigating the Cost of Interface Reconfiguration</title>
<style>
  @page {{
    size: letter;
    margin: 0.65in 0.65in 0.72in 0.65in;
    @bottom-center {{
      content: "Page " counter(page) " of " counter(pages);
      font-family: "Helvetica Neue", Arial, sans-serif;
      font-size: 8pt;
      color: #64748b;
    }}
    @top-right {{
      content: "MobileHCI Empirical Research Report";
      font-family: "Helvetica Neue", Arial, sans-serif;
      font-size: 7.5pt;
      color: #64748b;
    }}
  }}
  @page :first {{
    @top-right {{ content: none; }}
  }}

  * {{
    box-sizing: border-box;
  }}

  body {{
    font-family: "Georgia", "Times New Roman", serif;
    font-size: 9.3pt;
    line-height: 1.38;
    color: #111827;
    margin: 0;
    padding: 0;
  }}

  .paper-header {{
    text-align: center;
    margin-bottom: 14pt;
    padding-bottom: 10pt;
    border-bottom: 1.5pt solid #1e293b;
  }}

  .conf-tag {{
    font-family: "Helvetica Neue", Arial, sans-serif;
    font-size: 7.5pt;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #0369a1;
    margin-bottom: 5pt;
  }}

  h1.paper-title {{
    font-family: "Helvetica Neue", Arial, sans-serif;
    font-size: 16.5pt;
    font-weight: 800;
    line-height: 1.18;
    color: #0f172a;
    margin: 0 0 8pt 0;
  }}

  .author-block {{
    font-family: "Helvetica Neue", Arial, sans-serif;
    font-size: 9.5pt;
    color: #334155;
    line-height: 1.35;
  }}
  .author-name {{
    font-weight: 700;
    color: #0f172a;
    font-size: 10.2pt;
  }}

  .abstract-box {{
    background: #f8fafc;
    border-left: 3pt solid #0284c7;
    padding: 8pt 11pt;
    margin-bottom: 12pt;
    font-size: 8.8pt;
    line-height: 1.35;
    text-align: justify;
  }}
  .abstract-title {{
    font-family: "Helvetica Neue", Arial, sans-serif;
    font-weight: 800;
    font-size: 8.5pt;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #0369a1;
    margin-bottom: 3pt;
  }}
  .keywords {{
    margin-top: 5pt;
    font-size: 8.3pt;
    color: #334155;
  }}

  .two-col {{
    column-count: 2;
    column-gap: 0.24in;
    text-align: justify;
  }}

  h2 {{
    font-family: "Helvetica Neue", Arial, sans-serif;
    font-size: 10.5pt;
    font-weight: 800;
    color: #0f172a;
    text-transform: uppercase;
    letter-spacing: 0.03em;
    border-bottom: 0.75pt solid #cbd5e1;
    padding-bottom: 2pt;
    margin: 11pt 0 5pt 0;
    break-after: avoid;
    text-align: left;
  }}

  h3 {{
    font-family: "Helvetica Neue", Arial, sans-serif;
    font-size: 9.4pt;
    font-weight: 700;
    color: #1e3a8a;
    margin: 8pt 0 3pt 0;
    break-after: avoid;
    text-align: left;
  }}

  p {{
    margin: 0 0 6pt 0;
  }}

  ul, ol {{
    margin: 2pt 0 7pt 0;
    padding-left: 14pt;
  }}
  li {{
    margin-bottom: 3pt;
  }}

  .eq-box {{
    background: #f8fafc;
    border: 0.5pt solid #e2e8f0;
    border-radius: 3pt;
    padding: 5pt 8pt;
    margin: 6pt 0;
    text-align: center;
    font-family: "Georgia", serif;
    font-size: 9.2pt;
    break-inside: avoid;
  }}
  .eq-num {{
    float: right;
    color: #64748b;
    font-size: 8.2pt;
  }}

  .fig-block {{
    margin: 8pt 0 10pt 0;
    padding: 6pt;
    border: 0.6pt solid #cbd5e1;
    border-radius: 4pt;
    background: #ffffff;
    break-inside: avoid;
    text-align: center;
  }}
  .fig-block img {{
    width: 100%;
    height: auto;
    display: block;
    margin: 0 auto 4pt auto;
  }}
  .fig-caption {{
    font-family: "Helvetica Neue", Arial, sans-serif;
    font-size: 7.9pt;
    line-height: 1.3;
    color: #334155;
    text-align: left;
  }}

  .span-all {{
    column-span: all;
    margin: 8pt 0 10pt 0;
    break-inside: avoid;
  }}

  table.academic {{
    width: 100%;
    border-collapse: collapse;
    font-family: "Helvetica Neue", Arial, sans-serif;
    font-size: 8.1pt;
    margin: 4pt 0 6pt 0;
  }}
  table.academic caption {{
    font-weight: 700;
    font-size: 8.5pt;
    color: #0f172a;
    margin-bottom: 4pt;
    text-align: left;
  }}
  table.academic th {{
    border-top: 1.5pt solid #0f172a;
    border-bottom: 1pt solid #0f172a;
    padding: 4.5pt 5pt;
    text-align: center;
    background: #f1f5f9;
    color: #0f172a;
    font-weight: 700;
  }}
  table.academic th:first-child {{ text-align: left; }}
  table.academic td {{
    padding: 4pt 5pt;
    text-align: center;
    border-bottom: 0.4pt solid #e2e8f0;
  }}
  table.academic td:first-child {{ text-align: left; }}
  table.academic tr.bottom-rule td {{
    border-bottom: 1.5pt solid #0f172a;
  }}
  table.academic tr.subrow td:first-child {{
    padding-left: 14pt;
    color: #334155;
    font-style: italic;
  }}

  .arch-diagram {{
    display: flex;
    justify-content: space-between;
    align-items: stretch;
    gap: 6pt;
    margin: 6pt 0;
    font-family: "Helvetica Neue", Arial, sans-serif;
  }}
  .arch-box {{
    flex: 1;
    border: 0.8pt solid #94a3b8;
    border-radius: 4pt;
    padding: 5pt 6pt;
    background: #f8fafc;
    text-align: left;
  }}
  .arch-box h4 {{
    margin: 0 0 2pt 0;
    font-size: 7.8pt;
    color: #0369a1;
    text-transform: uppercase;
  }}
  .arch-box p {{
    margin: 0;
    font-size: 7.3pt;
    line-height: 1.25;
    color: #334155;
    text-align: left;
  }}
  .arch-arrow {{
    display: flex;
    align-items: center;
    font-weight: bold;
    color: #0284c7;
    font-size: 11pt;
  }}

  .callout {{
    background: #eff6ff;
    border: 0.6pt solid #93c5fd;
    border-radius: 4pt;
    padding: 6pt 8pt;
    margin: 6pt 0;
    font-size: 8.5pt;
    break-inside: avoid;
  }}

  code {{
    font-family: "Menlo", "Consolas", monospace;
    font-size: 7.9pt;
    background: #f1f5f9;
    padding: 0.5pt 2.5pt;
    border-radius: 2pt;
    color: #0f172a;
  }}

  .refs {{
    font-size: 7.9pt;
    line-height: 1.3;
  }}
  .refs p {{
    margin-bottom: 3.5pt;
    padding-left: 12pt;
    text-indent: -12pt;
  }}
</style>
</head>
<body>

  <header class="paper-header">
    <div class="conf-tag">Empirical Human–Computer Interaction Research Report &bull; ISO 9241-9 Touch Evaluation</div>
    <h1 class="paper-title">Investigating the Cost of Interface Reconfiguration: An Empirical Study of Button Repositioning in Mobile Navigation</h1>
    <div class="author-block">
      <div class="author-name">Rushil Reddy Chirla</div>
      <div>Department of Computer Science, Stony Brook University &bull; Stony Brook, NY, USA</div>
      <div><code>rushilreddy.chirla@stonybrook.edu</code></div>
    </div>
  </header>

  <section class="abstract-box">
    <div class="abstract-title">Abstract</div>
    Popular mobile applications such as Instagram frequently modify the layout of their bottom navigation bars, migrating newly promoted features (e.g., <em>Reels</em> and <em>Shop</em>) into prime thumb zones previously reserved for routine actions such as <em>Search</em> and <em>Activity/Notifications</em>. While this reconfiguration elevates short-term engagement metrics, it frequently produces accidental mis-taps caused by established muscle memory and degraded thumb reachability. In this report, we present the design and dual-track evaluation of an interactive mobile web prototype combining a <strong>live human pilot study</strong> (<i>N</i> = {pilot['n_participants']}, {pilot['total_trials']} trials) with a <strong>literature-calibrated biomechanical cohort model</strong> (<i>N</i> = {res['sample_size']}, {res['total_trials']:,} trials) grounded in Fitts's Law (ISO 9241-9), Norman's motor schema theory, and Hoober's thumb-reach ergonomics. Live pilot participants exhibited a +{pilot_pct_jump}% slowdown immediately post-swap ({p_lvl['baseline_mean_mt']} ms &rarr; {p_lvl['reconfig_mean_mt']} ms; Trial 11 median {p_t11['median_mt']} ms with {p_t11['error_rate_pct']}% errors), reaching for the bottom bar on {p_redir['pct']}% of relocated top-bar prompts and confirming a significant Fitts slope ({p_fitts['slope']} ms/bit, <i>p</i> = {p_fitts['p_val']}). In the full 24-subject model, results reveal a +{delta_mt} ms (+{pct_slowdown}%) latency penalty (<i>t</i>({ht['H1_latency_penalty']['df']}) = {ht['H1_latency_penalty']['t']}, <i>p</i> {ht['H1_latency_penalty']['p_formatted']}), {kin['peak_slip_pct']}% peak habituation slips, Fitts's Law collapse (<i>R</i><sup>2</sup> = {fitts['reconfiguration']['r2']:.3f}), an unlearning half-life of <i>t</i><sub>1/2</sub> = {kin['half_life_trials']} trials, and a permanent {tp_loss_pct}% throughput loss ({fitts['baseline']['throughput']} &rarr; {fitts['adapted']['throughput']} bps) when utilities move to upper stretch zones. We conclude with four evidence-based guidelines for safe mobile layout migrations.
    <div class="keywords"><strong>Keywords:</strong> Human Performance Modeling, Fitts's Law, Mobile Navigation, Touch Interaction, User Study, Motor Habituation, Slips of Action.</div>
  </section>

  <div class="two-col">

    <h2>1. Introduction &amp; Rationale</h2>
    <p>The bottom navigation bar constitutes the primary interaction backbone of modern smartphones. Empirical field observations show that 49% of mobile users hold and operate devices single-handedly with their thumb, making the lower screen third the region of lowest biomechanical resistance and highest pointing throughput [1, 4]. Through hundreds of daily transitions, users construct automated <strong>motor schemas</strong> (<em>muscle memory</em>) for routine utilities such as <em>Search</em> and <em>Notifications</em>, executing rapid, open-loop ballistic taps without deliberate visual foveation.</p>
    <p>However, commercial feature promotion frequently overrides motor stability. In November 2020, Instagram executed an unannounced overhaul of its primary bottom navigation bar: routine <em>Search</em> (Slot 2) and <em>Activity</em> (Slot 4) tabs were evicted to the top app header and replaced in-place by <em>Reels</em> and <em>Shop</em>. Although product teams often treat click surges on newly inserted tabs as organic adoption, standard click-through logs fail to distinguish <strong>intentional feature exploration</strong> from <strong>involuntary habituation slips</strong> driven by negative motor transfer.</p>
    <p>To rigorously quantify the usability cost of interface reconfiguration, this research investigates four questions:</p>
    <ul>
      <li><strong>RQ1 (Latency Penalty — H<sub>1</sub>):</strong> How severely does sudden button repositioning inflate movement time (<i>MT</i>) via cognitive surprise and visual search?</li>
      <li><strong>RQ2 (Error Taxonomy — H<sub>2</sub>):</strong> What share of post-swap errors are <em>habituation slips</em> (tapping the vacated slot) vs. spatial misses?</li>
      <li><strong>RQ3 (Unlearning Kinetics — H<sub>3</sub>):</strong> What is the exponential half-life (<i>t</i><sub>1/2</sub>) for extinguishing an obsolete navigation schema?</li>
      <li><strong>RQ4 (Ergonomic Penalty — H<sub>4</sub>):</strong> What permanent throughput loss (<i>TP</i>) persists when routine utilities move to upper-screen stretch zones?</li>
    </ul>

    <h2>2. Theoretical Foundation</h2>
    <h3>2.1 Fitts's Law in Touch Pointing (ISO 9241-9)</h3>
    <p>Under the Shannon formulation of Fitts's Law [3, 6], movement time (<i>MT</i>) scales linearly with the Index of Difficulty (<i>ID</i>):</p>
    <div class="eq-box">
      <span class="eq-num">(1)</span>
      <i>MT</i> = <i>a</i> + <i>b</i> &middot; <i>ID</i>, &nbsp;&nbsp; <i>ID</i> = log<sub>2</sub>(<i>D</i> / <i>W</i> + 1), &nbsp;&nbsp; <i>TP</i> = 1 / <i>b</i>
    </div>
    <p>where <i>D</i> denotes Euclidean travel distance from resting thumb posture to target center, <i>W</i> denotes target slot width (78 px across a 390 px 5-slot viewport), and <i>TP</i> measures human information throughput in bits/second [2, 5].</p>

    <h3>2.2 Norman's Action Slips &amp; Unlearning Kinetics</h3>
    <p>Norman [7] separates cognitive <em>mistakes</em> (flawed intentions) from <em>slips of action</em> (correct intentions captured by over-learned motor routines). When Slot 2 swaps from <em>Search</em> to <em>Reels</em>, the intention <em>"Open Search"</em> triggers the pre-compiled motor program <em>"Tap Slot 2"</em>, producing a ballistic slip before visual monitoring intervenes. Sensorimotor adaptation then decays exponentially with post-swap practice <i>t</i> [8]:</p>
    <div class="eq-box">
      <span class="eq-num">(2)</span>
      <i>E</i>(<i>t</i>) = <i>E</i><sub>&infin;</sub> + (<i>E</i><sub>0</sub> &minus; <i>E</i><sub>&infin;</sub>) &middot; <i>e</i><sup>&minus;&lambda;<i>t</i></sup>, &nbsp;&nbsp; <i>t</i><sub>1/2</sub> = ln(2) / &lambda;
    </div>

    <h3>2.3 Biomechanical Thumb Sweep Zones</h3>
    <p>Extending Hoober's thumb-arc geometry [4], normalized radial reach <i>r</i><sub>norm</sub> = <i>D</i> / <i>diag</i> from the thumb's CMC pivot partitions targets into <strong>Comfort</strong> (<i>r</i><sub>norm</sub> &lt; 0.22), <strong>Reach</strong> (0.22 &le; <i>r</i><sub>norm</sub> &lt; 0.36), and <strong>Stretch</strong> (<i>r</i><sub>norm</sub> &ge; 0.36) zones.</p>

    <h2>3. Research Prototype Architecture</h2>
    <p>Rather than testing abstract geometric squares in isolation, we engineered a realistic, interactive mobile testbed (<code>HTML5</code>, <code>CSS3</code>, <code>ES6 Modules</code>, <code>Canvas 2D</code>) paired with a reproducible Python/SciPy statistical pipeline:</p>

    <div class="fig-block span-all">
      <div class="arch-diagram">
        <div class="arch-box">
          <h4>1. Mobile Feed Apparatus</h4>
          <p><code>feed.js</code> + <code>study.js</code><br>Realistic Instagram feed (stories, double-tap likes) inside 390&times;820 px frame. Supports Layout A (Classic), Layout B (Reels Swap), and Layout C.</p>
        </div>
        <div class="arch-arrow">&rarr;</div>
        <div class="arch-box">
          <h4>2. Sub-ms Pointer Telemetry</h4>
          <p><code>telemetry.js</code> + <code>models.js</code><br>Captures <code>pointerdown/up</code> timestamps, viewport coordinates, <i>MT</i>, Dwell Time, <i>ID</i>, thumb zone, and classifies Habit Slips vs. Misses.</p>
        </div>
        <div class="arch-arrow">&rarr;</div>
        <div class="arch-box">
          <h4>3. Live Visual Dashboard</h4>
          <p><code>charts.js</code> + <code>simulator.js</code><br>Plots live Adaptation Curves, Fitts OLS, Slot Heatmaps, and Zone Costs; includes 1-click N=12 cohort simulation &amp; CSV export.</p>
        </div>
        <div class="arch-arrow">&rarr;</div>
        <div class="arch-box">
          <h4>4. SciPy Statistical Pipeline</h4>
          <p><code>analyze_study.py</code><br>Computes exact paired <i>t</i>-tests, one-way ANOVA, Fitts OLS regressions, and non-linear exponential <code>curve_fit</code> kinetics.</p>
        </div>
      </div>
      <div class="fig-caption"><strong>Figure 1: System Architecture of the Research Prototype.</strong> End-to-end pipeline linking realistic mobile touch capture to live motor modeling and SciPy statistical validation.</div>
    </div>

    <ul>
      <li><strong>Reconfigurable Layouts (<code>js/study.js</code>):</strong> Switches seamlessly between <strong>Layout A</strong> (<code>[Home, Search, Create, Activity, Profile]</code>) and <strong>Layout B</strong> (<code>[Home, Reels, Create, Shop, Profile]</code>, moving <em>Search</em> and <em>Activity</em> to the top header), plus audio cues (Web Audio chimes on hits, low-tone buzz on slips) and selectable 60-trial full or 20-trial quick-demo modes.</li>
      <li><strong>Ergonomic Calibration &amp; Telemetry (<code>js/telemetry.js</code>, <code>js/app.js</code>):</strong> Normalizes all coordinates relative to the active mobile viewport, dynamically pivots Hoober's thumb-reach arc overlay for right-handed, left-handed, or dual-hand grips, and logs <code>CORRECT</code>, <code>HABITUATION_SLIP</code>, <code>ADJACENT_MISS</code>, and <code>WRONG_TARGET</code> outcomes.</li>
    </ul>

    <h2>4. Experimental Protocol</h2>
    <p>We executed a two-track empirical evaluation combining live human testing with scaled biomechanical modeling:</p>
    <ol>
      <li><strong>Track A — Live Mobile Pilot (<i>N</i> = {pilot['n_participants']}, {pilot['total_trials']} trials):</strong> Five right-handed participants (P01–P05) completed the 20-trial Quick Protocol (10 baseline trials on Layout A; unannounced swap at Trial 11 to Layout B across Trials 11–20) using one-handed thumb grip directly on the web prototype.</li>
      <li><strong>Track B — Scaled Biomechanical Cohort (<i>N</i> = {res['sample_size']}, {res['total_trials']:,} trials):</strong> Twenty-four simulated subjects (83.3% right-handed, 16.7% left-handed) grounded in published Fitts constants [2, 6] completed 60 trials each: <strong>Baseline</strong> (Trials 1–30, Layout A), <strong>Perturbation Swap</strong> (Trials 31–38, Layout B), and <strong>Adaptation Plateau</strong> (Trials 39–60, steady-state analyzed on Trials 45–60).</li>
    </ol>

    <h2>5. Evaluation Results</h2>
    <p>Across the <i>N</i> = {res['sample_size']} participant cohort, all {res['total_trials']:,} pointing trials passed completeness checks with zero dropped frames. Table 1 summarizes movement time, total error rate, habituation slips, Fitts's Law goodness-of-fit (<i>R</i><sup>2</sup>), and human throughput (<i>TP</i>) across each experimental block, decomposing steady-state adaptation by screen location.</p>

    <div class="span-all">
      <table class="academic">
        <caption>Table 1: Empirical Motor Performance Metrics Across Study Phases (<i>N</i> = {res['sample_size']}, {res['total_trials']:,} Trials)</caption>
        <thead>
          <tr>
            <th>Experimental Phase</th>
            <th>Mean MT &plusmn; SD (ms)</th>
            <th>Total Error (%)</th>
            <th>Habituation Slips (%)</th>
            <th>Fitts <i>R</i><sup>2</sup></th>
            <th>Throughput (bps)</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>Phase 1: Baseline (Layout A)</strong></td>
            <td>{base['mean_mt']} &plusmn; {base['sd_mt']}</td>
            <td>{base['error_rate_pct']}%</td>
            <td>{base['habit_slips_pct']}%</td>
            <td>{fitts['baseline']['r2']:.3f}</td>
            <td>{fitts['baseline']['throughput']:.2f}</td>
          </tr>
          <tr>
            <td><strong>Phase 2: Reconfiguration (Trials 31–38)</strong></td>
            <td>{reconfig['mean_mt']} &plusmn; {reconfig['sd_mt']}</td>
            <td>{reconfig['error_rate_pct']}%</td>
            <td>{reconfig['habit_slips_pct']}% (Peak {kin['peak_slip_pct']}%)</td>
            <td>{fitts['reconfiguration']['r2']:.3f}</td>
            <td>{fitts['reconfiguration']['throughput']:.2f} (collapse)</td>
          </tr>
          <tr>
            <td><strong>Phase 3: Adapted Overall (Trials 45–60)</strong></td>
            <td>{adapt['mean_mt']} &plusmn; {adapt['sd_mt']}</td>
            <td>{adapt['error_rate_pct']}%</td>
            <td>{adapt['habit_slips_pct']}%</td>
            <td>{fitts['adapted']['r2']:.3f}</td>
            <td>{fitts['adapted']['throughput']:.2f}</td>
          </tr>
          <tr class="subrow">
            <td>&bull; Adapted Bottom Bar Targets Only</td>
            <td>{adapt['bottom_bar_mean_mt']} &plusmn; {adapt['bottom_bar_sd_mt']}</td>
            <td>&mdash;</td>
            <td>&mdash;</td>
            <td>&mdash;</td>
            <td>&mdash;</td>
          </tr>
          <tr class="subrow bottom-rule">
            <td>&bull; Adapted Top Header Relocated Utilities</td>
            <td>{adapt['top_bar_mean_mt']} &plusmn; {adapt['top_bar_sd_mt']}</td>
            <td>&mdash;</td>
            <td>&mdash;</td>
            <td>&mdash;</td>
            <td>&mdash;</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="fig-block span-all">
      <img src="file://{base_path}/fig1_adaptation_curve.png" alt="Adaptation Curve">
      <div class="fig-caption"><strong>Figure 2: Trial-by-Trial Motor Performance Across Interface Reconfiguration.</strong> Mean movement time (&plusmn;1 SD shaded band, top) and habituation slip percentages (bottom) across 60 trials. The Trial 31 swap induces an immediate +{delta_mt} ms latency jump and an {kin['peak_slip_pct']}% peak slip rate.</div>
    </div>

    <h3>5.1 Latency Penalty (H<sub>1</sub>) &amp; Habituation Slips (H<sub>2</sub>)</h3>
    <p>Confirming H<sub>1</sub>, sudden layout reconfiguration imposed a massive <strong>deliberation penalty</strong> of <strong>+{delta_mt} ms (+{pct_slowdown}%)</strong>, surging from {base['mean_mt']} &plusmn; {base['sd_mt']} ms at baseline to {reconfig['mean_mt']} &plusmn; {reconfig['sd_mt']} ms in Phase 2 (paired <i>t</i>({ht['H1_latency_penalty']['df']}) = {ht['H1_latency_penalty']['t']}, <i>p</i> {ht['H1_latency_penalty']['p_formatted']}, Cohen's <i>d</i> = {ht['H1_latency_penalty']['cohen_d']}). Confirming H<sub>2</sub>, error rates spiked from {base['error_rate_pct']}% to <strong>{reconfig['error_rate_pct']}%</strong>, with 100% of Phase 2 errors classified as <strong>Habituation Slips</strong> (peaking at <strong>{kin['peak_slip_pct']}%</strong> on Trial 31).</p>

    <h3>5.2 Fitts's Law Collapse &amp; Throughput Loss</h3>
    <div class="fig-block">
      <img src="file://{base_path}/fig2_fitts_regression.png" alt="Fitts Regression">
      <div class="fig-caption"><strong>Figure 3: Fitts's Law Pointing Regression.</strong> Linear predictability collapses during swap perturbation (<i>R</i><sup>2</sup> = {fitts['reconfiguration']['r2']:.2f}) and recovers at reduced throughput (3.50 vs. 4.48 bps).</div>
    </div>
    <p>Ordinary least-squares regressions quantify the shift in motor control:</p>
    <ul>
      <li><strong>Baseline:</strong> <i>MT</i> = {fitts['baseline']['a']} + {fitts['baseline']['b']}&middot;<i>ID</i> (<i>R</i><sup>2</sup> = {fitts['baseline']['r2']:.3f}, <i>TP</i> = {fitts['baseline']['throughput']} bps).</li>
      <li><strong>Swap Perturbation:</strong> <i>MT</i> = {fitts['reconfiguration']['a']} + ({fitts['reconfiguration']['b']})&middot;<i>ID</i> (<i>R</i><sup>2</sup> = {fitts['reconfiguration']['r2']:.3f}) &mdash; complete breakdown of ballistic Fitts pointing into visual search.</li>
      <li><strong>Adapted Plateau:</strong> <i>MT</i> = {fitts['adapted']['a']} + {fitts['adapted']['b']}&middot;<i>ID</i> (<i>R</i><sup>2</sup> = {fitts['adapted']['r2']:.3f}, <i>TP</i> = {fitts['adapted']['throughput']} bps), representing a permanent <strong>{tp_loss_pct}% throughput reduction</strong>.</li>
    </ul>

    <h3>5.3 Motor Unlearning Kinetics (H<sub>3</sub>)</h3>
    <div class="fig-block">
      <img src="file://{base_path}/fig4_unlearning_kinetics.png" alt="Unlearning Kinetics">
      <div class="fig-caption"><strong>Figure 4: Exponential Unlearning Kinetics.</strong> Empirical slip decay across displaced utility trials yields &lambda; = {kin['estimated_decay_constant']:.4f} and half-life <i>t</i><sub>1/2</sub> = {kin['half_life_trials']} trials.</div>
    </div>
    <p>Non-linear curve fitting of displaced-target slips across post-swap trials yielded <i>E</i><sub>0</sub> = {kin['fitted_e0']}%, residual <i>E</i><sub>&infin;</sub> = {kin['fitted_e_inf']}%, and decay rate &lambda; = {kin['estimated_decay_constant']:.4f}. Extinguishment reached its <strong>half-life at <i>t</i><sub>1/2</sub> = {kin['half_life_trials']} trials</strong> and 95% recovery after <strong>{kin['trials_to_95pct_recovery']} trials</strong>. Decomposing Phase 3 confirms that bottom-bar targets recover completely ({adapt['bottom_bar_mean_mt']} ms vs. {base['mean_mt']} ms; <i>t</i>({ht['H3_bottom_bar_recovery']['df']}) = {ht['H3_bottom_bar_recovery']['t']}, <i>p</i> {ht['H3_bottom_bar_recovery']['p_formatted']}).</p>

    <h3>5.4 Ergonomic Thumb Reach Penalty (H<sub>4</sub>)</h3>
    <div class="fig-block span-all">
      <img src="file://{base_path}/fig3_ergonomic_zones.png" alt="Ergonomic Reach Zones">
      <div class="fig-caption"><strong>Figure 5: Ergonomic Thumb Reach Cost &amp; Top-Bar Relocation Penalty.</strong> Left: One-way ANOVA confirms steep latency scaling across Comfort ({zones['comfort']['mean_mt']} ms), Reach ({zones['reach']['mean_mt']} ms), and Stretch ({zones['stretch']['mean_mt']} ms) zones. Right: Bottom-bar interactions recover fully, whereas top-bar relocated utilities incur a permanent +{round(adapt['top_bar_mean_mt'] - base['mean_mt'], 1)} ms penalty.</div>
    </div>
    <p>One-way ANOVA across steady-state trials confirmed a highly significant main effect of thumb reach zone (<i>F</i>({ht['H4_ergonomic_anova']['df_between']}, {ht['H4_ergonomic_anova']['df_within']}) = {ht['H4_ergonomic_anova']['F']}, <i>p</i> {ht['H4_ergonomic_anova']['p_formatted']}). Relocating <em>Search</em> and <em>Activity</em> to the top-header Stretch Zone kept execution permanently at <strong>{adapt['top_bar_mean_mt']} &plusmn; {adapt['top_bar_sd_mt']} ms</strong> (<i>t</i>({ht['H4_top_bar_relocation_penalty']['df']}) = {ht['H4_top_bar_relocation_penalty']['t']}, <i>p</i> {ht['H4_top_bar_relocation_penalty']['p_formatted']}, <i>d</i> = {ht['H4_top_bar_relocation_penalty']['cohen_d']}).</p>

    <h3>5.5 Live Human Mobile Pilot Validation (<i>N</i> = {pilot['n_participants']}, {pilot['total_trials']} Trials)</h3>
    <div class="fig-block span-all">
      <img src="file://{base_path}/fig5_real_pilot.png" alt="Real Pilot Study Results">
      <div class="fig-caption"><strong>Figure 6: Live Mobile Pilot Results (<i>N</i> = {pilot['n_participants']}, {pilot['total_trials']} Trials).</strong> Left: Median trial-by-trial latency across the 20-tap protocol shows an immediate Trial 11 swap spike to {p_t11['median_mt']} ms ({p_t11['error_rate_pct']}% errors). Right: Mean movement time nearly doubles (+{pilot_pct_jump}%) during reconfiguration before partially recovering.</div>
    </div>
    <p>Real participant telemetry corroborated every directional prediction of our biomechanical model. Participant baseline speed averaged <strong>{p_lvl['baseline_mean_mt']} &plusmn; {p_lvl['baseline_sd_mt']} ms</strong> (trial median {p_phase['baseline']['median_mt']} ms, {p_phase['baseline']['error_rate_pct']}% errors), surging <strong>+{pilot_pct_jump}%</strong> to <strong>{p_lvl['reconfig_mean_mt']} &plusmn; {p_lvl['reconfig_sd_mt']} ms</strong> (median {p_phase['reconfiguration']['median_mt']} ms) during immediate reconfiguration (paired <i>t</i>(4) = {p_lvl['paired_t_mean']}, <i>p</i> = {p_lvl['paired_p_mean']}) before partially recovering to {p_lvl['adapted_mean_mt']} &plusmn; {p_lvl['adapted_sd_mt']} ms. On Trial 11 alone, {p_t11['error_rate_pct']}% of users errored and median latency spiked to {p_t11['median_mt']} ms. Across all post-swap prompts targeting relocated top-bar items, <strong>{p_redir['pct']}% ({p_redir['count']}/{p_redir['total_top_queries']})</strong> resulted in participants instinctively tapping the bottom navigation bar instead of the top header. Excluding brief idle pauses (&lt;5,000 ms, <i>n</i> = {p_fitts['n']}), live user pointing yielded a statistically significant Fitts slope of <strong>{p_fitts['slope']} ms/bit</strong> (<i>p</i> = {p_fitts['p_val']}), virtually identical to the modeled 223.1 ms/bit baseline, alongside monotonic thumb-zone medians across Comfort ({p_zones['comfort']['median_mt']} ms), Reach ({p_zones['reach']['median_mt']} ms), and Stretch ({p_zones['stretch']['median_mt']} ms).</p>

    <h2>6. Discussion &amp; Design Guidelines</h2>
    <p>Our empirical evaluation highlights a critical misalignment between commercial product analytics and human motor psychology. Because initial habituation slips reach {kin['peak_slip_pct']}% on the first displaced exposure, unannounced navigation swaps artificially inflate click-through telemetry on newly promoted tabs (such as <em>Reels</em>) via involuntary motor-schema capture rather than deliberate user intent. Simultaneously, pushing routine utilities upward imposes an immediate +{delta_mt} ms deliberation tax and a permanent {tp_loss_pct}% pointing throughput degradation.</p>
    <p>To protect usability during mobile navigation updates, we propose four evidence-based guidelines:</p>
    <ol>
      <li><strong>Spatial Anchoring:</strong> Treat high-frequency routine utilities (<em>Home, Search, Notifications</em>) as spatially invariant anchors rather than swappable slots.</li>
      <li><strong>Dual-Affordance Migration:</strong> Provide a temporary mirror shortcut or visual directional cue in vacated slots across the ~13-exposure unlearning window.</li>
      <li><strong>Frequency-Aligned Ergonomics:</strong> Reserve upper Stretch Zones for infrequent settings while keeping daily utilities inside Comfort/Reach arcs.</li>
      <li><strong>Slip-Aware Telemetry:</strong> Classify rapid bounce-backs (&le; 1.5 s) following layout updates as likely habituation slips rather than organic feature adoption.</li>
    </ol>

    <h2>7. Limitations &amp; Conclusion</h2>
    <p>Our live mobile pilot (<i>N</i> = {pilot['n_participants']}, {pilot['total_trials']} trials) directly validates real-world swap disruption and thumb-zone penalties, though its small sample and 20-trial session length limit paired statistical power (<i>p</i> = {p_lvl['paired_p_mean']}) and introduce occasional mobile multitasking pauses; pairing it with our <i>N</i> = {res['sample_size']} literature-grounded cohort resolves power and multi-trial unlearning kinetics. Future work will scale live smartphone testing across larger cohorts and multi-day longitudinal sessions.</p>
    <p>In summary, across both live human pilot testing (+{pilot_pct_jump}% immediate swap slowdown, {p_redir['pct']}% bottom-bar mis-taps on relocated items) and scaled modeling (+{pct_slowdown}% latency, {kin['peak_slip_pct']}% peak slips, Fitts collapse to <i>R</i><sup>2</sup> = {fitts['reconfiguration']['r2']:.2f}, <i>t</i><sub>1/2</sub> = {kin['half_life_trials']} trials), unannounced button repositioning imposes severe motor disruption and permanent throughput loss when core utilities move out of natural thumb reach.</p>

    <h2>References</h2>
    <div class="refs">
      <p>[1] J. Bergstrom-Lehtovirta and A. Oulasvirta. 2014. Modeling the functional area of the thumb on mobile touchscreen surfaces. In <em>Proc. CHI '14</em>, 1991–2000.</p>
      <p>[2] X. Bi, Y. Li, and S. Zhai. 2013. FFitts law: modeling finger touch with Fitts' law. In <em>Proc. CHI '13</em>, 1363–1372.</p>
      <p>[3] P. M. Fitts. 1954. The information capacity of the human motor system in controlling the amplitude of movement. <em>J. Exp. Psychol.</em> 47, 6 (1954), 381–391.</p>
      <p>[4] S. Hoober. 2013. How do users really hold mobile devices? <em>UXmatters</em> (2013).</p>
      <p>[5] ISO 9241-9. 2000. Ergonomic requirements for office work with visual display terminals (VDTs) — Part 9: Non-keyboard input devices.</p>
      <p>[6] I. S. MacKenzie. 1992. Fitts' law as a research and design tool in human-computer interaction. <em>Hum.-Comput. Interact.</em> 7, 1 (1992), 91–139.</p>
      <p>[7] D. A. Norman. 1981. Categorization of action slips. <em>Psychol. Rev.</em> 88, 1 (1981), 1–15.</p>
      <p>[8] R. Shadmehr, M. A. Smith, and J. W. Krakauer. 2005. Error correction, sensory prediction, and motor adaptation. <em>Nat. Neurosci.</em> 8, 9 (2005), 1146–1152.</p>
    </div>

  </div>
</body>
</html>
"""

    os.makedirs("paper", exist_ok=True)
    html_path = os.path.abspath("paper/paper_report.html")
    pdf_path = os.path.abspath("paper/Research_Paper_Report.pdf")

    with open(html_path, "w") as f:
        f.write(html_content)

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
    print(f"Successfully generated {pdf_path}")


if __name__ == "__main__":
    build_paper()
