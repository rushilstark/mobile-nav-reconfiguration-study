# User Study Protocol & Experimenter Manual

## Title: Investigating the Cost of Interface Reconfiguration: An Empirical Study of Button Repositioning in Mobile Navigation

**Principal Investigator:** Rushil Reddy Chirla  
**Methodology:** Quantitative Within-Subjects Controlled Experiment  
**Standard Compliance:** ISO 9241-9 (Ergonomic Requirements for Office Work with Visual Display Terminals — Non-Keyboard Input Device Test Methods)

---

## 1. Study Overview & Research Objectives

Mobile applications regularly update their navigation architectures, displacing established routine utility buttons (e.g., *Search*, *Notifications*) to insert commercial or engagement-driving features (e.g., *Instagram Reels*, *TikTok Shop*) into high-reach prime thumb zones. 

This study empirically investigates the motor and cognitive consequences of such interface reconfigurations:
1. **Hypothesis 1 ($H_1$):** Repositioning habituated buttons incurs an immediate **Reconfiguration Latency Penalty** ($\Delta MT = MT_{\text{reconfig}} - MT_{\text{baseline}} > 0$).
2. **Hypothesis 2 ($H_2$):** Button swaps induce a significant spike in **Action Slips** ($E_{\text{slip}} > 0$), where users involuntarily tap the displaced button's former physical slot.
3. **Hypothesis 3 ($H_3$):** Motor routines adapt following an exponential recovery curve, reaching an asymptotic plateau within a quantifiable number of trials ($t_{1/2}$).
4. **Hypothesis 4 ($H_4$):** Long-term pointing throughput ($TP$) is constrained by thumb reach biomechanics; relocating routine buttons to low-reach upper screen regions produces a permanent performance decrement.

---

## 2. Participant Recruitment & Demographics

- **Target Cohort:** $N = 24$ smartphone users (ages 18–45).
- **Inclusion Criteria:** Daily smartphone users ($\ge 2$ hours/day) with normal or corrected-to-normal vision and unimpaired fine motor skills.
- **Handedness Distribution:**
  - 80% Right-handed thumb users.
  - 20% Left-handed / Ambidextrous thumb users.
- **Grip Modes Evaluated:**
  - One-handed cradle with thumb interaction (Primary).
  - Two-handed phone hold with index finger pointing (Secondary).

---

## 3. Apparatus & Setup

1. **Experimental Prototype:** Realistic interactive mobile web application simulating a social photo feed (stories tray, scrollable cards, double-tap gestures, bottom navigation bar).
2. **Device Hardware:** Responsive touchscreen testing (iOS Safari / Android Chrome on physical smartphones) or high-fidelity simulated mobile frame (390 &times; 844 px at 60–120Hz display refresh).
3. **Telemetry Tracking:**
   - Touch Coordinates: $(X, Y)$ at sub-millisecond precision using Pointer Events API.
   - Timing Metrics: Movement Time ($MT$), Dwell Time ($DT$), Reaction Time ($RT$).
   - Target Geometry: Distance ($D$), Slot Width ($W$), Shannon Index of Difficulty ($ID$).
   - Error Taxonomy: Correct Hit, Habituation Slip, Adjacent Miss, Cognitive Mis-selection.

---

## 4. Experimental Phases & Task Sequence

Each participant completes **60 discrete pointing trials** organized into three consecutive experimental blocks:

### Phase 1: Baseline Habituation Block (Trials 1–30)
- **Interface:** Classic Layout A (`[Home, Search, Create, Activity, Profile]`).
- **Procedure:** The participant is prompted with randomized target stimuli (e.g., *"Tap Target: Search"*). The participant locates and taps the designated icon.
- **Objective:** Establish automated motor routines, muscle memory schemas, and baseline Fitts's Law pointing parameters ($a, b, TP$).

### Phase 2: Perturbation / Reconfiguration Block (Trials 31–38)
- **Interface:** Layout B (`[Home, Reels, Create, Shop, Profile]`, *Search* and *Activity* moved to the Top Bar).
- **Procedure:** The swap occurs seamlessly (mimicking an unannounced app store update). The prompt immediately asks for the displaced targets (*"Tap Target: Search"*, *"Tap Target: Activity"*).
- **Objective:** Capture the immediate post-perturbation error spike (Habit Slips), cognitive hesitation latency, and spatial trajectory confusion.

### Phase 3: Motor Adaptation Block (Trials 39–60)
- **Interface:** Layout B maintained.
- **Procedure:** Continuous pseudo-randomized trials across all 5 navigation slots and top bar actions.
- **Objective:** Measure trial-by-trial unlearning kinetics, adaptation half-life ($t_{1/2}$), and final adapted pointing throughput.

---

## 5. Experimenter Script & Instructions

### Pre-Experiment Briefing:
> *"Thank you for participating in this mobile interaction study. You will interact with a simulated social media feed on a smartphone. During the session, prompts will appear at the top of the screen asking you to tap specific navigation buttons (such as Home, Search, or Profile). Please complete each task as quickly and accurately as possible using your natural one-handed thumb grip. The system will record your touch timing and precision."*

### Debriefing:
> *"During the session, the navigation bar was reconfigured midway through the experiment. Did you notice any confusion or involuntary mis-taps when looking for Search or Notifications? How frustrated did you feel when the buttons moved?"*

---

## 6. Subjective Evaluation Questionnaires

### Post-Study NASA-TLX (Task Load Index)
Participants rate the workload experienced on a 7-point Likert scale (1 = Low, 7 = High):
1. **Mental Demand:** How mentally demanding was locating buttons before vs. after the swap?
2. **Physical Demand:** How much thumb stretching or awkward reaching was required?
3. **Temporal Demand:** Did you feel hurried during the tasks?
4. **Performance:** How successful do you think you were in hitting targets accurately?
5. **Effort:** How hard did you have to work to adapt to the new layout?
6. **Frustration:** How irritated or annoyed were you when clicking the wrong button by habit?

### System Usability Scale (SUS)
Standard 10-item usability survey administered to measure overall perceived usability impact of interface reconfiguration.
