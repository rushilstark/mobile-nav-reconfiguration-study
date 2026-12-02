/**
 * Synthetic Participant Simulator
 * Emulates human motor performance, thumb biomechanics, and motor habit intrusion
 * based on empirical parameters from MacKenzie (1992), Norman (1981), and Hoober (2013).
 */

import { FittsModel, ErgonomicModel } from './models.js';

export class ParticipantSimulator {
  constructor(telemetryManager) {
    this.telemetry = telemetryManager;
  }

  /**
   * Generates a Gaussian random variable using Box-Muller transform
   */
  gaussianRandom(mean = 0, stdev = 1) {
    const u = 1 - Math.random();
    const v = Math.random();
    const z = Math.sqrt(-2.0 * Math.log(u)) * Math.cos(2.0 * Math.PI * v);
    return z * stdev + mean;
  }

  /**
   * Simulates a single human trial
   */
  simulateTrial(trialSpec, participantParams = {}) {
    const {
      baseIntercept = 210, // ms (MacKenzie baseline)
      baseSlope = 115,     // ms/bit
      noiseSD = 35,
      habitStrength = 0.85,
      adaptationRate = 0.22,
      handedness = 'right'
    } = participantParams;

    const slotWidth = 78; // 390 / 5 slots
    const screenWidth = 390;
    const screenHeight = 776;

    // Determine target slot position
    const slotX = trialSpec.targetSlot !== null && typeof trialSpec.targetSlot === 'number'
      ? (trialSpec.targetSlot * slotWidth) + slotWidth / 2
      : (trialSpec.targetId === 'search' ? screenWidth * 0.72 : screenWidth * 0.83); // top bar icons
    const slotY = trialSpec.isTopBar ? 26 : screenHeight - 28;

    // Resting thumb position
    const thumbX = handedness === 'right' ? screenWidth * 0.88 : screenWidth * 0.12;
    const thumbY = screenHeight * 0.88;

    const dx = slotX - thumbX;
    const dy = slotY - thumbY;
    const distance = Math.sqrt(dx * dx + dy * dy);
    const id = FittsModel.calculateID(distance, slotWidth);

    // Ergonomic Thumb Zone
    const zone = ErgonomicModel.getThumbZone(slotX, slotY, screenWidth, screenHeight, handedness);
    const reachPenalty = ErgonomicModel.getReachPenalty(zone);

    // Calculate Movement Time via Fitts's Law + Ergonomic Multiplier + Motor Noise
    let mt = (baseIntercept + baseSlope * id) * reachPenalty + this.gaussianRandom(0, noiseSD);

    // Outcome determination
    let outcome = 'CORRECT';
    let tappedSlot = trialSpec.targetSlot;
    let tappedTargetId = trialSpec.targetId;
    let actualTouchCenterX = slotX;
    let actualTouchCenterY = slotY;

    if (trialSpec.block === 'baseline') {
      // Very low motor slip rate during habituation (~3%)
      if (Math.random() < 0.035) {
        outcome = 'ADJACENT_MISS';
        const layoutAOrder = ['home', 'search', 'create', 'activity', 'profile'];
        tappedSlot = (trialSpec.targetSlot + (Math.random() > 0.5 ? 1 : -1) + 5) % 5;
        tappedTargetId = layoutAOrder[tappedSlot];
        actualTouchCenterX = tappedSlot * slotWidth + slotWidth / 2;
      }
    } else if (trialSpec.block === 'reconfiguration' || trialSpec.block === 'adaptation') {
      // Reconfiguration phase: check if this was a swapped button (search or activity)
      const isSwappedTarget = trialSpec.targetId === 'search' || trialSpec.targetId === 'activity';
      const trialsPostSwap = trialSpec.trialIndex - 30; // Assuming swap at 30

      if (isSwappedTarget && trialSpec.oldSlot !== null) {
        // Probability of habit intrusion slip: decays exponentially with post-swap practice
        const pSlip = Math.max(0.04, habitStrength * Math.exp(-adaptationRate * Math.max(0, trialsPostSwap - 1)));

        if (Math.random() < pSlip) {
          // Motor routine triggers reaching for old slot!
          outcome = 'HABITUATION_SLIP';
          tappedSlot = trialSpec.oldSlot;
          tappedTargetId = trialSpec.oldSlot === 1 ? 'reels' : 'shop';
          actualTouchCenterX = tappedSlot * slotWidth + slotWidth / 2;
          actualTouchCenterY = screenHeight - 28;
          // Habit slip reaction time is often fast (automaticity / ballistics)
          mt = baseIntercept + baseSlope * 1.5 + this.gaussianRandom(0, 20);
        } else {
          // User hesitated, cognitively noticed the swap, and corrected
          const deliberationSurprisePenalty = Math.max(0, 320 * Math.exp(-0.35 * Math.max(0, trialsPostSwap - 1)));
          mt += deliberationSurprisePenalty;
          outcome = 'CORRECT';
        }
      } else {
        // Non-swapped button during adaptation
        if (Math.random() < 0.04) {
          outcome = 'ADJACENT_MISS';
          if (typeof trialSpec.targetSlot === 'number') {
            const layoutBOrder = ['home', 'reels', 'create', 'shop', 'profile'];
            tappedSlot = (trialSpec.targetSlot + (Math.random() > 0.5 ? 1 : -1) + 5) % 5;
            tappedTargetId = layoutBOrder[tappedSlot];
            actualTouchCenterX = tappedSlot * slotWidth + slotWidth / 2;
          }
        }
      }
    }

    // Touch coordinate simulation with Gaussian spread around actual tapped target center
    const spreadSD = outcome === 'CORRECT' ? 8 : (outcome === 'HABITUATION_SLIP' ? 10 : 18);
    const touchX = actualTouchCenterX + this.gaussianRandom(0, spreadSD);
    const touchY = actualTouchCenterY + this.gaussianRandom(0, spreadSD);

    return {
      participantId: trialSpec.participantId || 'P_SIM',
      handedness,
      gripStyle: 'one_handed_thumb',
      trialNumber: trialSpec.trialIndex,
      block: trialSpec.block,
      layoutId: trialSpec.currentLayoutId,
      targetId: trialSpec.targetId,
      targetLabel: trialSpec.targetLabel,
      targetSlot: trialSpec.targetSlot,
      oldSlot: trialSpec.oldSlot,
      tappedSlot,
      tappedTargetId,
      outcome,
      movementTime: Math.max(160, Math.round(mt)),
      dwellTime: Math.round(this.gaussianRandom(75, 12)),
      distance: Math.round(distance),
      width: slotWidth,
      indexOfDifficulty: Number(id.toFixed(3)),
      thumbZone: zone,
      landingOffset: Math.round(Math.sqrt(Math.pow(touchX - slotX, 2) + Math.pow(touchY - slotY, 2))),
      touchCoordinates: { x: Math.round(touchX), y: Math.round(touchY) },
      recordedAt: new Date().toISOString()
    };
  }

  /**
   * Run a complete automated study session (60 trials)
   */
  simulateFullStudy(participantId = 'P_SIM_' + Math.floor(100 + Math.random() * 900), handedness = 'right', clearExisting = true) {
    if (clearExisting) {
      this.telemetry.clearTrials();
    }
    this.telemetry.setParticipantInfo({
      id: participantId,
      handedness,
      gripStyle: 'one_handed_thumb',
      deviceType: 'Automated Biomechanical Simulator'
    });

    const baselineTargets = ['search', 'activity', 'create', 'search', 'activity', 'profile', 'home'];
    const postSwapTargets = ['search', 'reels', 'activity', 'shop', 'search', 'create', 'profile', 'reels'];

    const participantParams = {
      baseIntercept: this.gaussianRandom(220, 20),
      baseSlope: this.gaussianRandom(112, 12),
      noiseSD: 32,
      habitStrength: 0.82 + Math.random() * 0.12,
      adaptationRate: 0.18 + Math.random() * 0.08,
      handedness
    };

    // 1. Baseline Phase (30 trials)
    for (let i = 1; i <= 30; i++) {
      const targetId = baselineTargets[(i - 1) % baselineTargets.length];
      const slotMap = { home: 0, search: 1, create: 2, activity: 3, profile: 4 };
      const trialSpec = {
        participantId,
        trialIndex: i,
        block: 'baseline',
        currentLayoutId: 'layout_a',
        targetId,
        targetLabel: targetId.toUpperCase(),
        targetSlot: slotMap[targetId],
        oldSlot: slotMap[targetId],
        isTopBar: false
      };
      const trial = this.simulateTrial(trialSpec, participantParams);
      this.telemetry.trials.push(trial);
    }

    // 2. Perturbation & Adaptation Phase (30 trials)
    for (let i = 31; i <= 60; i++) {
      const isReconfig = i <= 38;
      const targetId = isReconfig
        ? (i % 2 === 0 ? 'search' : 'activity')
        : postSwapTargets[(i - 31) % postSwapTargets.length];

      // In Layout B: Reels=1, Shop=3, Search=top_search, Activity=top_activity
      const slotMapB = { home: 0, reels: 1, create: 2, shop: 3, profile: 4, search: 'top_search', activity: 'top_activity' };
      const oldSlotMap = { search: 1, activity: 3, home: 0, create: 2, profile: 4 };

      const trialSpec = {
        participantId,
        trialIndex: i,
        block: isReconfig ? 'reconfiguration' : 'adaptation',
        currentLayoutId: 'layout_b',
        targetId,
        targetLabel: targetId.toUpperCase(),
        targetSlot: slotMapB[targetId],
        oldSlot: oldSlotMap[targetId] !== undefined ? oldSlotMap[targetId] : null,
        isTopBar: targetId === 'search' || targetId === 'activity'
      };
      const trial = this.simulateTrial(trialSpec, participantParams);
      this.telemetry.trials.push(trial);
    }

    this.telemetry.saveToStorage();
    return this.telemetry.trials;
  }
}
