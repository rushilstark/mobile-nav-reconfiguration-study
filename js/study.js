/**
 * User Study Experiment Engine
 * Orchestrates experiment phases (Baseline -> Perturbation Swap -> Adaptation),
 * target randomization, timing triggers, audio cues, and prompt presentation.
 */

export class StudyEngine {
  constructor(telemetryManager, onStateChange) {
    this.telemetry = telemetryManager;
    this.onStateChange = onStateChange || (() => {});

    // Layout configurations
    this.layouts = {
      layout_a: {
        id: 'layout_a',
        name: 'Classic Layout (A)',
        description: 'Baseline layout: [Home, Search, Create, Activity, Profile]',
        topNavItems: [
          { id: 'app_title', label: 'Instagram', type: 'logo' },
          { id: 'top_messages', label: 'Messages', icon: 'message' }
        ],
        bottomNavItems: [
          { id: 'home', label: 'Home', icon: 'home', slot: 0 },
          { id: 'search', label: 'Search', icon: 'search', slot: 1 },
          { id: 'create', label: 'Create', icon: 'plus', slot: 2 },
          { id: 'activity', label: 'Activity', icon: 'heart', slot: 3 },
          { id: 'profile', label: 'Profile', icon: 'user', slot: 4 }
        ]
      },
      layout_b: {
        id: 'layout_b',
        name: 'Instagram Reels Swap (B)',
        description: 'Reconfigured layout: [Home, Reels, Create, Shop, Profile] with Search & Activity moved to Top Bar',
        topNavItems: [
          { id: 'app_title', label: 'Instagram', type: 'logo' },
          { id: 'search', label: 'Search', icon: 'search', slot: 'top_search' },
          { id: 'activity', label: 'Activity', icon: 'heart', slot: 'top_activity' },
          { id: 'top_messages', label: 'Messages', icon: 'message' }
        ],
        bottomNavItems: [
          { id: 'home', label: 'Home', icon: 'home', slot: 0 },
          { id: 'reels', label: 'Reels', icon: 'reels', slot: 1, highlight: true }, // Replaces Search!
          { id: 'create', label: 'Create', icon: 'plus', slot: 2 },
          { id: 'shop', label: 'Shop', icon: 'shop', slot: 3, highlight: true },   // Replaces Activity!
          { id: 'profile', label: 'Profile', icon: 'user', slot: 4 }
        ]
      },
      layout_c: {
        id: 'layout_c',
        name: 'Corner-to-Corner Swap (C)',
        description: 'Search moved to far right, Profile moved to slot 1',
        topNavItems: [
          { id: 'app_title', label: 'Instagram', type: 'logo' },
          { id: 'top_messages', label: 'Messages', icon: 'message' }
        ],
        bottomNavItems: [
          { id: 'home', label: 'Home', icon: 'home', slot: 0 },
          { id: 'profile', label: 'Profile', icon: 'user', slot: 1 },
          { id: 'create', label: 'Create', icon: 'plus', slot: 2 },
          { id: 'activity', label: 'Activity', icon: 'heart', slot: 3 },
          { id: 'search', label: 'Search', icon: 'search', slot: 4 }
        ]
      }
    };

    this.currentLayoutId = 'layout_a';
    this.phase = 'idle'; // 'idle', 'baseline', 'reconfiguration', 'adaptation', 'completed'
    this.config = {
      baselineTrials: 30,
      adaptationTrials: 30,
      interTrialDelayMs: 650,
      audioFeedback: true
    };

    this.currentTrialIndex = 0;
    this.totalTrialsInStudy = 60;
    this.targetQueue = [];
    this.activePrompt = null;
    this.timerId = null;

    // Web Audio Synthesizer
    this.audioCtx = null;
  }

  initAudio() {
    if (!this.audioCtx) {
      const AudioContextClass = window.AudioContext || window.webkitAudioContext;
      if (AudioContextClass) {
        this.audioCtx = new AudioContextClass();
      }
    }
  }

  playAudioTone(frequency = 600, duration = 0.08, type = 'sine') {
    if (!this.config.audioFeedback) return;
    try {
      this.initAudio();
      if (!this.audioCtx) return;
      if (this.audioCtx.state === 'suspended') {
        this.audioCtx.resume();
      }
      const osc = this.audioCtx.createOscillator();
      const gain = this.audioCtx.createGain();
      osc.type = type;
      osc.frequency.setValueAtTime(frequency, this.audioCtx.currentTime);
      gain.gain.setValueAtTime(0.12, this.audioCtx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, this.audioCtx.currentTime + duration);
      osc.connect(gain);
      gain.connect(this.audioCtx.destination);
      osc.start();
      osc.stop(this.audioCtx.currentTime + duration);
    } catch (e) {
      // Audio autoplay restriction fallback
    }
  }

  playSuccessSound() {
    this.playAudioTone(880, 0.07, 'sine');
  }

  playSlipSound() {
    this.playAudioTone(220, 0.16, 'sawtooth');
  }

  playSwapAlertSound() {
    setTimeout(() => this.playAudioTone(523, 0.1, 'triangle'), 0);
    setTimeout(() => this.playAudioTone(659, 0.1, 'triangle'), 120);
    setTimeout(() => this.playAudioTone(783, 0.15, 'triangle'), 240);
  }

  getCurrentLayout() {
    return this.layouts[this.currentLayoutId];
  }

  setLayout(layoutId) {
    if (this.layouts[layoutId]) {
      this.currentLayoutId = layoutId;
      this.onStateChange({ type: 'LAYOUT_CHANGED', layout: this.getCurrentLayout() });
    }
  }

  startStudy(customConfig = {}) {
    this.config = { ...this.config, ...customConfig };
    this.totalTrialsInStudy = this.config.baselineTrials + this.config.adaptationTrials;
    this.telemetry.clearTrials();
    this.currentTrialIndex = 0;
    this.phase = 'baseline';
    this.setLayout('layout_a');

    // Generate balanced pseudo-random target sequence
    this.generateTargetQueue();

    this.onStateChange({
      type: 'STUDY_STARTED',
      phase: this.phase,
      totalTrials: this.totalTrialsInStudy,
      swapIndex: this.config.baselineTrials
    });

    this.scheduleNextTrial(600);
  }

  generateTargetQueue() {
    // Generate targets with focus on frequently swapped buttons (search, activity) and standard buttons
    const baselineTargets = ['search', 'activity', 'create', 'search', 'activity', 'profile', 'home'];
    const postSwapTargets = ['search', 'reels', 'activity', 'shop', 'search', 'create', 'profile', 'reels'];
    const reconfigCount = Math.min(8, Math.max(4, Math.round(this.config.adaptationTrials * 0.3)));

    this.targetQueue = [];

    // Fill baseline phase
    for (let i = 0; i < this.config.baselineTrials; i++) {
      const target = baselineTargets[i % baselineTargets.length];
      this.targetQueue.push({
        targetId: target,
        block: 'baseline',
        expectedLayout: 'layout_a'
      });
    }

    // Fill post-swap reconfiguration and adaptation
    for (let i = 0; i < this.config.adaptationTrials; i++) {
      const isInitialReconfig = i < reconfigCount;
      const target = isInitialReconfig
        ? (i % 2 === 0 ? 'search' : 'activity') // Stress test the habituated buttons!
        : postSwapTargets[i % postSwapTargets.length];

      this.targetQueue.push({
        targetId: target,
        block: isInitialReconfig ? 'reconfiguration' : 'adaptation',
        expectedLayout: 'layout_b'
      });
    }
  }

  scheduleNextTrial(delayMs) {
    if (this.timerId) clearTimeout(this.timerId);

    this.timerId = setTimeout(() => {
      this.presentNextTrial();
    }, delayMs);
  }

  presentNextTrial() {
    if (this.currentTrialIndex >= this.totalTrialsInStudy) {
      this.completeStudy();
      return;
    }

    const trialSpec = this.targetQueue[this.currentTrialIndex];
    this.currentTrialIndex++;

    // Check if we hit the Swap boundary!
    if (trialSpec.block !== 'baseline' && this.currentLayoutId === 'layout_a') {
      this.triggerReconfigurationSwap();
    }

    // Determine target metadata in current layout vs Layout A
    const currentLayout = this.getCurrentLayout();
    const layoutA = this.layouts['layout_a'];

    // Find old slot in Layout A (for habit slip detection)
    const itemInA = layoutA.bottomNavItems.find(item => item.id === trialSpec.targetId);
    const oldSlot = itemInA !== undefined ? itemInA.slot : null;

    // Find target in current layout
    let targetItem = currentLayout.bottomNavItems.find(item => item.id === trialSpec.targetId);
    let isTopBar = false;

    if (!targetItem) {
      targetItem = currentLayout.topNavItems.find(item => item.id === trialSpec.targetId);
      isTopBar = true;
    }

    const targetLabel = targetItem ? targetItem.label : trialSpec.targetId;
    const targetSlot = targetItem ? targetItem.slot : null;

    this.activePrompt = {
      trialIndex: this.currentTrialIndex,
      block: trialSpec.block,
      targetId: trialSpec.targetId,
      targetLabel,
      targetSlot,
      oldSlot,
      isTopBar,
      currentLayoutId: this.currentLayoutId,
      promptTimestamp: performance.now()
    };

    this.telemetry.startTrial({
      block: this.activePrompt.block,
      layoutId: this.currentLayoutId,
      targetId: this.activePrompt.targetId,
      targetLabel: this.activePrompt.targetLabel,
      targetSlot: this.activePrompt.targetSlot,
      oldSlot: this.activePrompt.oldSlot,
      promptTimestamp: this.activePrompt.promptTimestamp
    });

    this.onStateChange({
      type: 'TRIAL_PROMPTED',
      prompt: this.activePrompt,
      progress: {
        current: this.currentTrialIndex,
        total: this.totalTrialsInStudy,
        phase: trialSpec.block
      }
    });
  }

  triggerReconfigurationSwap() {
    this.setLayout('layout_b');
    this.playSwapAlertSound();
    this.onStateChange({
      type: 'LAYOUT_SWAPPED',
      message: 'Interface Reconfiguration Applied! Navigation items have been updated.',
      layout: this.getCurrentLayout()
    });
  }

  handleTouchStart() {
    if (!this.activePrompt) return;
    this.telemetry.recordTouchStart();
  }

  handleUserTouch(touchPoint, targetElement, hitResult) {
    if (!this.activePrompt) return null;

    // Update target geometry bounds prior to finalizing telemetry
    this.telemetry.updateTrialGeometry(hitResult.targetBounds, hitResult.startPoint);

    const recordedTrial = this.telemetry.recordTouchEnd(
      null,
      touchPoint,
      hitResult,
      this.getCurrentLayout()
    );

    // Audio and Visual Feedback
    if (recordedTrial.outcome === 'CORRECT') {
      this.playSuccessSound();
    } else {
      this.playSlipSound();
    }

    this.onStateChange({
      type: 'TRIAL_COMPLETED',
      trial: recordedTrial,
      feedback: {
        outcome: recordedTrial.outcome,
        mt: recordedTrial.movementTime,
        message: this.getFeedbackMessage(recordedTrial)
      }
    });

    this.activePrompt = null;

    // Schedule next trial
    if (this.currentTrialIndex < this.totalTrialsInStudy) {
      this.scheduleNextTrial(this.config.interTrialDelayMs);
    } else {
      setTimeout(() => this.completeStudy(), 500);
    }

    return recordedTrial;
  }

  getFeedbackMessage(trial) {
    switch (trial.outcome) {
      case 'CORRECT':
        return `✓ Target Hit in ${trial.movementTime}ms!`;
      case 'HABITUATION_SLIP':
        return `⚠️ Habituation Slip! Tapped Slot ${trial.tappedSlot + 1} (old position) instead of updated position!`;
      case 'ADJACENT_MISS':
        return `✗ Target Missed (${trial.landingOffset}px offset)`;
      case 'WRONG_TARGET':
        return `✗ Wrong Button Tapped (${trial.tappedTargetId})`;
      default:
        return '';
    }
  }

  completeStudy() {
    this.phase = 'completed';
    this.activePrompt = null;
    const summary = this.telemetry.getMetricsSummary();

    this.onStateChange({
      type: 'STUDY_COMPLETED',
      summary,
      trials: this.telemetry.trials
    });
  }

  stopStudy() {
    if (this.timerId) clearTimeout(this.timerId);
    this.phase = 'idle';
    this.activePrompt = null;
    this.onStateChange({ type: 'STUDY_STOPPED' });
  }
}
