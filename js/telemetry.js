/**
 * High-Precision Telemetry and Trial Event Logger
 * Accurately captures sub-millisecond touch/pointer coordinates, timing, and error taxonomies.
 */

import { FittsModel, ErgonomicModel } from './models.js';

export class TelemetryManager {
  constructor() {
    this.participant = {
      id: 'P_' + Math.floor(1000 + Math.random() * 9000),
      handedness: 'right', // 'right', 'left', 'both'
      gripStyle: 'one_handed_thumb', // 'one_handed_thumb', 'two_handed_index', 'two_handed_thumbs'
      deviceType: 'iPhone 15 Pro (Simulated)',
      screenResolution: `${window.innerWidth}x${window.innerHeight}`,
      timestamp: new Date().toISOString()
    };

    this.trials = [];
    this.currentTrial = null;
    this.sessionActive = false;
    this.storageKey = 'mobile_nav_study_telemetry';
  }

  setParticipantInfo(info) {
    this.participant = { ...this.participant, ...info };
  }

  startTrial(trialConfig) {
    this.currentTrial = {
      participantId: this.participant.id,
      handedness: this.participant.handedness,
      gripStyle: this.participant.gripStyle,
      trialNumber: trialConfig.trialNumber || (this.trials.length + 1),
      block: trialConfig.block, // 'baseline', 'reconfiguration', 'adaptation', 'fitts_benchmark'
      layoutId: trialConfig.layoutId, // 'layout_a', 'layout_b', 'layout_c'
      targetId: trialConfig.targetId,
      targetLabel: trialConfig.targetLabel,
      targetSlot: trialConfig.targetSlot,
      oldSlot: trialConfig.oldSlot, // where it was in layout_a
      targetBounds: trialConfig.targetBounds || { x: 0, y: 0, width: 72, height: 56, viewportWidth: 390, viewportHeight: 776 },
      startPoint: trialConfig.startPoint || { x: 312, y: 660 },
      promptTimestamp: trialConfig.promptTimestamp || performance.now(),
      touchStartTimestamp: null,
      touchEndTimestamp: null,
      touchCoordinates: null,
      dwellTime: 0,
      movementTime: 0,
      distance: 0,
      width: trialConfig.targetBounds?.width || 72,
      indexOfDifficulty: 0,
      thumbZone: 'comfort',
      outcome: 'PENDING',
      tappedSlot: null,
      tappedTargetId: null,
      landingOffset: 0
    };
  }

  updateTrialGeometry(targetBounds, startPoint) {
    if (!this.currentTrial) return;
    if (targetBounds) {
      this.currentTrial.targetBounds = targetBounds;
      this.currentTrial.width = targetBounds.width || 72;
    }
    if (startPoint) {
      this.currentTrial.startPoint = startPoint;
    }
  }

  recordTouchStart() {
    if (!this.currentTrial) return;
    if (!this.currentTrial.touchStartTimestamp) {
      this.currentTrial.touchStartTimestamp = performance.now();
    }
  }

  recordTouchEnd(e, touchPoint, hitResult, currentLayout) {
    if (!this.currentTrial) return null;

    const endTime = performance.now();
    this.currentTrial.touchEndTimestamp = endTime;
    this.currentTrial.touchCoordinates = touchPoint;

    // Movement time = time from prompt appearance to touch completion
    this.currentTrial.movementTime = Math.round(endTime - this.currentTrial.promptTimestamp);
    
    // Dwell time = contact duration
    if (this.currentTrial.touchStartTimestamp) {
      this.currentTrial.dwellTime = Math.round(endTime - this.currentTrial.touchStartTimestamp);
    }

    const bounds = this.currentTrial.targetBounds;
    const targetCenter = {
      x: bounds.x + bounds.width / 2,
      y: bounds.y + bounds.height / 2
    };

    // Calculate landing offset from intended target center
    const dx = touchPoint.x - targetCenter.x;
    const dy = touchPoint.y - targetCenter.y;
    this.currentTrial.landingOffset = Math.round(Math.sqrt(dx * dx + dy * dy));

    // Distance from starting point
    const startDx = targetCenter.x - this.currentTrial.startPoint.x;
    const startDy = targetCenter.y - this.currentTrial.startPoint.y;
    this.currentTrial.distance = Math.round(Math.sqrt(startDx * startDx + startDy * startDy));

    // Fitts's Law Index of Difficulty (ID)
    this.currentTrial.indexOfDifficulty = Number(
      FittsModel.calculateID(this.currentTrial.distance, this.currentTrial.width).toFixed(3)
    );

    // Ergonomic Thumb Zone
    this.currentTrial.thumbZone = ErgonomicModel.getThumbZone(
      targetCenter.x,
      targetCenter.y,
      bounds.viewportWidth || window.innerWidth,
      bounds.viewportHeight || window.innerHeight,
      this.participant.handedness
    );

    // Classify Error Taxonomy
    this.currentTrial.tappedSlot = hitResult.tappedSlot;
    this.currentTrial.tappedTargetId = hitResult.tappedTargetId;

    if (hitResult.tappedTargetId === this.currentTrial.targetId) {
      this.currentTrial.outcome = 'CORRECT';
    } else if (
      this.currentTrial.block !== 'baseline' &&
      this.currentTrial.oldSlot !== null &&
      hitResult.tappedSlot === this.currentTrial.oldSlot
    ) {
      // User tapped the old location where this button lived in Layout A
      this.currentTrial.outcome = 'HABITUATION_SLIP';
    } else if (hitResult.isAdjacentMiss) {
      // User tapped near the intended button boundary
      this.currentTrial.outcome = 'ADJACENT_MISS';
    } else {
      // User tapped an unrelated button or blank space
      this.currentTrial.outcome = 'WRONG_TARGET';
    }

    const recordedTrial = { ...this.currentTrial, recordedAt: new Date().toISOString() };
    this.trials.push(recordedTrial);
    this.saveToStorage();
    this.currentTrial = null;

    return recordedTrial;
  }

  saveToStorage() {
    try {
      localStorage.setItem(this.storageKey, JSON.stringify({
        participant: this.participant,
        trials: this.trials
      }));
    } catch (e) {
      console.warn('Could not save to localStorage', e);
    }
  }

  loadFromStorage() {
    try {
      const data = localStorage.getItem(this.storageKey);
      if (data) {
        const parsed = JSON.parse(data);
        this.participant = parsed.participant || this.participant;
        this.trials = parsed.trials || [];
        return true;
      }
    } catch (e) {
      console.warn('Could not load from localStorage', e);
    }
    return false;
  }

  clearTrials() {
    this.trials = [];
    this.currentTrial = null;
    localStorage.removeItem(this.storageKey);
  }

  getMetricsSummary() {
    if (this.trials.length === 0) return null;

    const baselineTrials = this.trials.filter(t => t.block === 'baseline');
    const reconfigTrials = this.trials.filter(t => t.block === 'reconfiguration');
    const adaptationTrials = this.trials.filter(t => t.block === 'adaptation');

    const calcStats = (subset) => {
      if (subset.length === 0) return { meanMT: 0, errorRate: 0, count: 0, habitSlips: 0 };
      const correctSubset = subset.filter(t => t.outcome === 'CORRECT');
      const meanMT = correctSubset.length > 0
        ? Math.round(correctSubset.reduce((sum, t) => sum + t.movementTime, 0) / correctSubset.length)
        : 0;
      const errors = subset.filter(t => t.outcome !== 'CORRECT').length;
      const habitSlips = subset.filter(t => t.outcome === 'HABITUATION_SLIP').length;
      return {
        count: subset.length,
        meanMT,
        errorRate: Number(((errors / subset.length) * 100).toFixed(1)),
        habitSlipRate: Number(((habitSlips / subset.length) * 100).toFixed(1)),
        habitSlips
      };
    };

    return {
      totalTrials: this.trials.length,
      baseline: calcStats(baselineTrials),
      reconfiguration: calcStats(reconfigTrials),
      adaptation: calcStats(adaptationTrials),
      reconfigLatencyPenalty: (calcStats(reconfigTrials).meanMT - calcStats(baselineTrials).meanMT) || 0,
      habitSlipSpike: calcStats(reconfigTrials).habitSlipRate
    };
  }

  exportCSV() {
    if (this.trials.length === 0) return '';

    const headers = [
      'ParticipantID',
      'Handedness',
      'GripStyle',
      'TrialNumber',
      'Block',
      'LayoutId',
      'TargetId',
      'TargetSlot',
      'OldSlot',
      'TappedTargetId',
      'TappedSlot',
      'Outcome',
      'MovementTime_ms',
      'DwellTime_ms',
      'Distance_px',
      'TargetWidth_px',
      'IndexOfDifficulty_bits',
      'ThumbZone',
      'LandingOffset_px',
      'TouchX',
      'TouchY',
      'Timestamp'
    ];

    const rows = this.trials.map(t => [
      t.participantId || this.participant.id,
      t.handedness || this.participant.handedness,
      t.gripStyle || this.participant.gripStyle,
      t.trialNumber,
      t.block,
      t.layoutId,
      t.targetId,
      t.targetSlot,
      t.oldSlot !== null ? t.oldSlot : '',
      t.tappedTargetId || '',
      t.tappedSlot !== null ? t.tappedSlot : '',
      t.outcome,
      t.movementTime,
      t.dwellTime,
      t.distance,
      t.width,
      t.indexOfDifficulty,
      t.thumbZone,
      t.landingOffset,
      t.touchCoordinates?.x || '',
      t.touchCoordinates?.y || '',
      t.recordedAt || ''
    ]);

    return [headers.join(','), ...rows.map(r => r.join(','))].join('\n');
  }

  exportJSON() {
    return JSON.stringify({
      participant: this.participant,
      summary: this.getMetricsSummary(),
      trials: this.trials
    }, null, 2);
  }
}
