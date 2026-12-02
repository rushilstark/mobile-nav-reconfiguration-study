# 3-Minute System Demo Video Recording Guide

**Target Duration:** 2:45 – 3:00 minutes  
**Recommended Tool (macOS):** Press `Cmd + Shift + 5` (Built-in macOS Screen Recording with Microphone) or record via Zoom local recording.  
**Browser Setup:** Launch `python3 -m http.server 3000`, open `http://localhost:3000` in Chrome/Safari at full screen (`1440×900` or wider). Click **Clear Data** before starting so charts start clean.

---

## Shot-by-Shot Script & Exact Actions

### 0:00 – 0:25 | Hook & Research Rationale (25 sec)
* **On Screen:** Keep `http://localhost:3000` open showing the Instagram-like mobile mockup on the left and Control Center on the right.
* **Action:** Slowly scroll the Instagram feed inside the phone frame and double-tap a photo to trigger the heart animation.
* **What to Say:**
  > *"Hi, I'm Rushil Reddy Chirla, and this is my research prototype investigating the usability cost of interface reconfiguration in mobile navigation. When apps like Instagram swapped routine buttons like Search and Activity out of the bottom bar to promote Reels and Shop, users experienced accidental taps from muscle memory. I built this interactive testbed to measure that exact latency penalty, slip rate, and adaptation time using Fitts's Law and human motor modeling."*

---

### 0:25 – 0:55 | Apparatus Walkthrough & Ergonomic Controls (30 sec)
* **On Screen:** Point your cursor across the right-hand **Study Controls** card.
* **Actions:**
  1. Check **"Show Thumb Reach Arcs (Hoober's 49%)"** to display the green Comfort, yellow Reach, and red Stretch arcs over the phone.
  2. Switch **Handedness** briefly from *Right-Handed Thumb* to *Left-Handed Thumb* and back so viewers see the arcs dynamically mirror.
  3. Toggle **Navigation Layout Mode** from *Classic Layout A* to *Reels Swap Layout B* (pointing out *Search* and *Activity* moving to the top header while *Reels* and *Shop* take Slots 2 & 4). Switch back to *Layout A*.
* **What to Say:**
  > *"On the left is an authentic mobile feed inside a 390-by-820 viewport. The prototype lets us calibrate right- or left-handed thumb grip and visualize Hoober's Comfort, Reach, and Stretch zones. Notice how in Classic Layout A, Search sits in Slot 2 and Activity sits in Slot 4—whereas in Layout B, Reels and Shop take over those prime thumb slots and push Search and Activity to the top Stretch Zone."*

---

### 0:55 – 2:00 | Live Interactive Experiment: Baseline -> Swap -> Slip! (65 sec)
* **Actions:**
  1. Under **Study Protocol Length**, select **"Quick Live Demo (20 Trials: 10 + 10)"**.
  2. Click **"Start Human User Study"**.
  3. **Trials 1–10 (Baseline):** Tap the prompted buttons smoothly as they appear (*Search*, *Activity*, *Create*, *Profile*, *Home*). Show the green toast (`✓ Target Hit in ~450ms!`) and point out the baseline points appearing on the Adaptation Curve chart.
  4. **Trial 11 (The Unannounced Swap!):** Right after Trial 10, the bar suddenly morphs into Layout B with an audio chord cue! The prompt asks for **Search**.
  5. **Deliberately tap Slot 2 (now Reels!):** Let the low buzz sound and point to the red warning toast: *"Habituation Slip! Tapped Slot 2 (old position) instead of updated position!"*
  6. **Trials 12–20:** Now pause for a moment, locate **Search** or **Activity** in the top header, and tap accurately through Trial 20 until **"Study Completed!"** appears.
* **What to Say:**
  > *"Let's run a live 20-trial demo. During the first 10 baseline trials, tapping Search and Activity in the bottom bar is fast and automatic—around 400 to 500 milliseconds. Now watch Trial 11... the interface just swapped without warning! The prompt asks for Search, and my muscle memory goes straight to Slot 2—triggering Reels instead! The telemetry engine immediately flags that as a Habituation Slip, separate from random misses. On the next trials, I have to visually hunt for Search in the top header, spiking movement time above a second until I adapt."*

---

### 2:00 – 2:40 | Cohort Simulation, Live Charts & Data Export (40 sec)
* **Actions:**
  1. Click **"Simulate Cohort (N=12)"** to populate 720 trials instantly.
  2. Hover/point to the **Empirical Results** KPI tiles: `Baseline MT`, `Reconfigured MT`, `Habit Slip Spike`, `Unlearning Half-Life`, `Throughput (TP)`, and `Fitts's Law R²`.
  3. Point briefly at each of the 4 live charts: *Motor Adaptation Kinetics*, *Fitts's Law Regression*, *Spatial Touch Dispersion*, and *Thumb Reach Ergonomic Penalty*.
  4. Click **"Export CSV Telemetry"** to show raw data export.
* **What to Say:**
  > *"For larger statistical power, we can simulate an entire 12-subject cohort—or export live human CSV telemetry into our Python SciPy pipeline. Across all 4 live charts, you can see the trial-by-trial latency spike at the swap line, the Fitts's Law linear regression, the spatial cluster of red habituation slips on Slots 2 and 4, and the steep ergonomic penalty between Comfort, Reach, and top-bar Stretch zones."*

---

### 2:40 – 3:00 | Wrap-Up & Key Findings (20 sec)
* **On Screen:** Switch tabs briefly to show `slides/Revised_Presentation_Slides.pdf` (Slide 7 or 9) or `paper/Research_Paper_Report.pdf` Page 3.
* **What to Say:**
  > *"In our N=24 evaluation across 1,440 trials, sudden swaps caused a 582-millisecond latency penalty, an 87.5% initial slip rate, a complete collapse of Fitts's Law pointing, an unlearning half-life of 3.06 trials, and a permanent 21.9% throughput loss when core utilities moved to the top bar. Thanks for watching!"*
