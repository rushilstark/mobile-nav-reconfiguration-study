/**
 * Main Application Orchestrator
 * Integrates Telemetry, Feed, Study Engine, Charts, and Biomechanical Simulator
 */

import { TelemetryManager } from './telemetry.js';
import { FeedManager } from './feed.js';
import { StudyEngine } from './study.js';
import { ChartEngine } from './charts.js';
import { ParticipantSimulator } from './simulator.js';
import { FittsModel, HabituationModel, Statistics } from './models.js';

class App {
  constructor() {
    this.telemetry = new TelemetryManager();
    this.chartEngine = new ChartEngine();
    this.simulator = new ParticipantSimulator(this.telemetry);

    this.studyEngine = new StudyEngine(this.telemetry, (state) => this.handleStudyStateChange(state));
    this.feedManager = null;
    this.swapIndex = 30;

    this.dom = {};
  }

  init() {
    this.cacheDOM();
    this.feedManager = new FeedManager(this.dom.feedContainer);
    this.feedManager.render();

    this.telemetry.loadFromStorage();

    this.bindEvents();
    this.renderNavigationBars();
    this.updateThumbReachOverlay();
    this.updateMetricsUI();
    this.renderAllCharts();
  }

  cacheDOM() {
    this.dom = {
      phoneFrame: document.getElementById('phone-frame'),
      phoneScreen: document.getElementById('phone-screen'),
      feedContainer: document.getElementById('feed-container'),
      topNavBar: document.getElementById('top-nav-bar'),
      bottomNavBar: document.getElementById('bottom-nav-bar'),
      thumbOverlay: document.getElementById('thumb-overlay'),

      // Study HUD
      promptBanner: document.getElementById('prompt-banner'),
      promptText: document.getElementById('prompt-text'),
      progressFill: document.getElementById('progress-fill'),
      trialCounter: document.getElementById('trial-counter'),
      phaseBadge: document.getElementById('phase-badge'),
      feedbackToast: document.getElementById('feedback-toast'),

      // Controls
      btnStartStudy: document.getElementById('btn-start-study'),
      btnStopStudy: document.getElementById('btn-stop-study'),
      btnSimulateOne: document.getElementById('btn-simulate-one'),
      btnSimulateCohort: document.getElementById('btn-simulate-cohort'),
      btnExportCSV: document.getElementById('btn-export-csv'),
      btnExportJSON: document.getElementById('btn-export-json'),
      btnClearData: document.getElementById('btn-clear-data'),
      selectHandedness: document.getElementById('select-handedness'),
      selectGrip: document.getElementById('select-grip'),
      selectDevice: document.getElementById('select-device'),
      selectLayoutManual: document.getElementById('select-layout-manual'),
      selectProtocolMode: document.getElementById('select-protocol-mode'),
      toggleThumbReach: document.getElementById('toggle-thumb-reach'),

      // Analytics Metric Displays
      valBaselineMT: document.getElementById('val-baseline-mt'),
      valReconfigMT: document.getElementById('val-reconfig-mt'),
      valAdaptMT: document.getElementById('val-adapt-mt'),
      valSlipSpike: document.getElementById('val-slip-spike'),
      valHalfLife: document.getElementById('val-half-life'),
      valThroughput: document.getElementById('val-throughput'),
      valR2: document.getElementById('val-r2'),
      valPValue: document.getElementById('val-p-value'),

      // Canvases
      canvasAdaptation: document.getElementById('canvas-adaptation'),
      canvasFitts: document.getElementById('canvas-fitts'),
      canvasLanding: document.getElementById('canvas-landing'),
      canvasErgonomics: document.getElementById('canvas-ergonomics'),

      // Mobile Quick Bar & Complete Card
      mobilePidInput: document.getElementById('mobile-participant-id'),
      btnMobileStart: document.getElementById('btn-mobile-start'),
      btnMobileCsv: document.getElementById('btn-mobile-csv'),
      mobileCompleteOverlay: document.getElementById('mobile-complete-overlay'),
      completeSummaryText: document.getElementById('complete-summary-text'),
      btnCompleteCsv: document.getElementById('btn-complete-csv'),
      btnCompleteClose: document.getElementById('btn-complete-close'),

      // Modals
      analyticsModal: document.getElementById('analytics-modal'),
      btnOpenAnalytics: document.getElementById('btn-open-analytics'),
      btnCloseAnalytics: document.getElementById('btn-close-analytics')
    };
  }

  bindEvents() {
    // Handedness and Grip changes
    this.dom.selectHandedness.addEventListener('change', (e) => {
      this.telemetry.setParticipantInfo({ handedness: e.target.value });
      this.updateThumbReachOverlay();
      this.renderAllCharts();
    });

    this.dom.selectGrip.addEventListener('change', (e) => {
      this.telemetry.setParticipantInfo({ gripStyle: e.target.value });
    });

    this.dom.selectDevice.addEventListener('change', (e) => {
      const device = e.target.value;
      this.dom.phoneFrame.className = `phone-frame ${device}`;
      this.updateThumbReachOverlay();
    });

    this.dom.toggleThumbReach.addEventListener('change', (e) => {
      this.dom.thumbOverlay.style.display = e.target.checked ? 'block' : 'none';
      if (e.target.checked) this.updateThumbReachOverlay();
    });

    this.dom.selectLayoutManual.addEventListener('change', (e) => {
      this.studyEngine.setLayout(e.target.value);
      this.renderNavigationBars();
    });

    // Experiment Buttons
    this.dom.btnStartStudy.addEventListener('click', () => {
      const totalTrials = Number(this.dom.selectProtocolMode?.value || 60);
      const half = Math.floor(totalTrials / 2);
      this.swapIndex = half;
      this.studyEngine.startStudy({
        baselineTrials: half,
        adaptationTrials: totalTrials - half
      });
    });

    this.dom.btnStopStudy.addEventListener('click', () => {
      this.studyEngine.stopStudy();
    });

    this.dom.btnSimulateOne.addEventListener('click', () => {
      this.swapIndex = 30;
      this.simulator.simulateFullStudy(
        'P_SIM_' + Math.floor(100 + Math.random() * 900),
        this.dom.selectHandedness.value,
        true
      );
      this.updateMetricsUI();
      this.renderAllCharts();
      this.showToast('Simulated 1 complete human subject (60 trials) successfully!', 'info');
    });

    this.dom.btnSimulateCohort.addEventListener('click', () => {
      this.swapIndex = 30;
      this.telemetry.clearTrials();
      // Simulate 12 participants into telemetry (720 total trials)
      for (let p = 1; p <= 12; p++) {
        const pId = `P_COHORT_${p.toString().padStart(2, '0')}`;
        const handedness = p <= 10 ? 'right' : 'left'; // 10 right, 2 left (realistic 83/17 ratio)
        this.simulator.simulateFullStudy(pId, handedness, false);
      }
      this.updateMetricsUI();
      this.renderAllCharts();
      this.showToast('Simulated complete cohort (N=12 participants, 720 trials)!', 'info');
    });

    // Mobile Quick Start & Complete Overlay
    if (this.dom.btnMobileStart) {
      this.dom.btnMobileStart.addEventListener('click', () => {
        const customId = this.dom.mobilePidInput?.value.trim();
        if (customId) {
          this.telemetry.setParticipantInfo({ id: customId.replace(/[^a-zA-Z0-9_-]/g, '_') });
        }
        if (this.dom.selectProtocolMode) this.dom.selectProtocolMode.value = '20';
        this.swapIndex = 10;
        this.dom.mobileCompleteOverlay?.classList.remove('active');
        this.studyEngine.startStudy({ baselineTrials: 10, adaptationTrials: 10 });
      });
    }
    if (this.dom.btnMobileCsv) {
      this.dom.btnMobileCsv.addEventListener('click', () => this.dom.btnExportCSV.click());
    }
    if (this.dom.btnCompleteCsv) {
      this.dom.btnCompleteCsv.addEventListener('click', () => this.dom.btnExportCSV.click());
    }
    if (this.dom.btnCompleteClose) {
      this.dom.btnCompleteClose.addEventListener('click', () => {
        this.dom.mobileCompleteOverlay?.classList.remove('active');
      });
    }

    // Export & Clear
    this.dom.btnExportCSV.addEventListener('click', () => {
      const csv = this.telemetry.exportCSV();
      if (!csv) {
        alert('No trial data available to export yet. Run or simulate a study first!');
        return;
      }
      this.downloadFile(csv, `nav_reconfig_study_${Date.now()}.csv`, 'text/csv');
    });

    this.dom.btnExportJSON.addEventListener('click', () => {
      const json = this.telemetry.exportJSON();
      this.downloadFile(json, `nav_reconfig_study_${Date.now()}.json`, 'application/json');
    });

    this.dom.btnClearData.addEventListener('click', () => {
      if (confirm('Clear all stored trial telemetry?')) {
        this.telemetry.clearTrials();
        this.updateMetricsUI();
        this.renderAllCharts();
        this.showToast('All telemetry data cleared.', 'info');
      }
    });

    // Modal
    if (this.dom.btnOpenAnalytics) {
      this.dom.btnOpenAnalytics.addEventListener('click', () => {
        this.dom.analyticsModal.classList.add('active');
        this.renderAllCharts();
      });
    }
    if (this.dom.btnCloseAnalytics) {
      this.dom.btnCloseAnalytics.addEventListener('click', () => {
        this.dom.analyticsModal.classList.remove('active');
      });
    }

    // Window resize chart re-render
    window.addEventListener('resize', () => {
      this.renderAllCharts();
    });
  }

  handleStudyStateChange(state) {
    switch (state.type) {
      case 'STUDY_STARTED':
        this.dom.mobileCompleteOverlay?.classList.remove('active');
        this.dom.btnStartStudy.disabled = true;
        this.dom.btnStopStudy.disabled = false;
        this.dom.promptBanner.style.display = 'flex';
        this.dom.phaseBadge.textContent = 'Baseline Habituation';
        this.dom.phaseBadge.className = 'badge baseline';
        this.dom.trialCounter.textContent = `0 / ${state.totalTrials}`;
        this.dom.progressFill.style.width = '0%';
        break;

      case 'TRIAL_PROMPTED':
        this.dom.promptBanner.style.display = 'flex';
        this.dom.promptText.innerHTML = `Tap Target: <strong>${state.prompt.targetLabel}</strong>`;
        this.dom.trialCounter.textContent = `${state.progress.current} / ${state.progress.total}`;
        const pct = (state.progress.current / state.progress.total) * 100;
        this.dom.progressFill.style.width = `${pct}%`;

        if (state.prompt.block === 'baseline') {
          this.dom.phaseBadge.textContent = 'Baseline Habituation';
          this.dom.phaseBadge.className = 'badge baseline';
        } else if (state.prompt.block === 'reconfiguration') {
          this.dom.phaseBadge.textContent = 'Perturbation / Reconfiguration';
          this.dom.phaseBadge.className = 'badge reconfig';
        } else {
          this.dom.phaseBadge.textContent = 'Adaptation / Unlearning';
          this.dom.phaseBadge.className = 'badge adaptation';
        }
        break;

      case 'TRIAL_COMPLETED':
        this.showToast(state.feedback.message, state.trial.outcome === 'CORRECT' ? 'success' : 'error');
        this.updateMetricsUI();
        this.renderAllCharts();
        break;

      case 'LAYOUT_SWAPPED':
        this.renderNavigationBars();
        this.showToast(state.message, 'warning');
        break;

      case 'STUDY_COMPLETED':
        this.dom.btnStartStudy.disabled = false;
        this.dom.btnStopStudy.disabled = true;
        this.dom.promptBanner.style.display = 'none';
        this.showToast('Study Completed! Telemetry recorded and analyzed.', 'success');
        this.updateMetricsUI();
        this.renderAllCharts();
        if (this.dom.mobileCompleteOverlay && state.summary) {
          const s = state.summary;
          if (this.dom.completeSummaryText) {
            this.dom.completeSummaryText.innerHTML =
              `Baseline: <strong>${s.baseline.meanMT} ms</strong> &bull; ` +
              `Post-Swap: <strong>${s.reconfiguration.meanMT} ms</strong> &bull; ` +
              `Habit Slips: <strong>${s.reconfiguration.habitSlipRate}%</strong><br>` +
              `Download your CSV below and send it back.`;
          }
          this.dom.mobileCompleteOverlay.classList.add('active');
        }
        break;

      case 'STUDY_STOPPED':
        this.dom.btnStartStudy.disabled = false;
        this.dom.btnStopStudy.disabled = true;
        this.dom.promptBanner.style.display = 'none';
        this.showToast('Study Stopped.', 'info');
        break;

      case 'LAYOUT_CHANGED':
        this.renderNavigationBars();
        break;
    }
  }

  renderNavigationBars() {
    const layout = this.studyEngine.getCurrentLayout();

    // 1. Render Top Nav Bar
    let topHTML = `
      <div class="top-nav-logo">
        <span class="brand-font">Instagram</span>
      </div>
      <div class="top-nav-icons">
    `;

    layout.topNavItems.forEach(item => {
      if (item.type !== 'logo') {
        const isRelocated = item.id === 'search' || item.id === 'activity';
        topHTML += `
          <button class="top-icon-btn ${isRelocated ? 'reconfigured-top-search' : ''}"
                  data-target-id="${item.id}"
                  data-slot-id="${item.slot || 'top'}"
                  aria-label="${item.label}">
            ${this.getIconSVG(item.icon)}
            ${isRelocated ? `<span class="top-badge">${item.label}</span>` : ''}
          </button>
        `;
      }
    });
    topHTML += `</div>`;
    this.dom.topNavBar.innerHTML = topHTML;

    // 2. Render Bottom Nav Bar
    let bottomHTML = '';
    layout.bottomNavItems.forEach((item, index) => {
      bottomHTML += `
        <button class="nav-slot-btn ${item.highlight ? 'highlight-reconfig' : ''}"
                data-target-id="${item.id}"
                data-slot-index="${index}"
                aria-label="${item.label}">
          <div class="nav-icon-wrapper">
            ${this.getIconSVG(item.icon)}
            ${item.highlight ? '<span class="new-dot"></span>' : ''}
          </div>
          <span class="nav-label">${item.label}</span>
        </button>
      `;
    });
    this.dom.bottomNavBar.innerHTML = bottomHTML;

    // Bind touch / click events to both nav bars
    this.bindNavEvents();
  }

  bindNavEvents() {
    const handlePointerDown = (e, buttonEl, isTop) => {
      e.preventDefault();
      if (!this.studyEngine.activePrompt) {
        // Allow playful clicking when study isn't running
        buttonEl.classList.add('nav-tapped');
        setTimeout(() => buttonEl.classList.remove('nav-tapped'), 250);
        return;
      }

      const activePrompt = this.studyEngine.activePrompt;
      this.studyEngine.handleTouchStart();

      buttonEl.classList.add('nav-tapped');
      setTimeout(() => buttonEl.classList.remove('nav-tapped'), 250);

      const finishTap = (upEvent) => {
        window.removeEventListener('pointerup', finishTap);
        window.removeEventListener('pointercancel', finishTap);
        if (!this.studyEngine.activePrompt) return;

        const screenRect = this.dom.phoneScreen.getBoundingClientRect();
        const btnRect = buttonEl.getBoundingClientRect();

        // Compute coordinates normalized to the phoneScreen viewport (e.g. 390x776)
        const rawX = upEvent.clientX ?? e.clientX ?? (btnRect.left + btnRect.width / 2);
        const rawY = upEvent.clientY ?? e.clientY ?? (btnRect.top + btnRect.height / 2);
        const touchPoint = {
          x: Math.round(rawX - screenRect.left),
          y: Math.round(rawY - screenRect.top)
        };

        // Locate intended prompted target element for accurate Fitts's Law geometry
        const intendedBtn = this.dom.phoneScreen.querySelector(`[data-target-id="${activePrompt.targetId}"]`) || buttonEl;
        const intendedRect = intendedBtn.getBoundingClientRect();

        const targetId = buttonEl.dataset.targetId;
        const slotIndex = isTop ? ('top_' + targetId) : Number(buttonEl.dataset.slotIndex);
        const isAdjacentMiss = (
          typeof slotIndex === 'number' &&
          typeof activePrompt.targetSlot === 'number' &&
          Math.abs(slotIndex - activePrompt.targetSlot) === 1
        );

        const handedness = this.telemetry.participant.handedness;
        const hitResult = {
          tappedTargetId: targetId,
          tappedSlot: slotIndex,
          isAdjacentMiss,
          targetBounds: {
            x: Math.round(intendedRect.left - screenRect.left),
            y: Math.round(intendedRect.top - screenRect.top),
            width: Math.round(intendedRect.width),
            height: Math.round(intendedRect.height),
            viewportWidth: Math.round(screenRect.width),
            viewportHeight: Math.round(screenRect.height)
          },
          startPoint: {
            x: Math.round(screenRect.width * (handedness === 'left' ? 0.12 : 0.88)),
            y: Math.round(screenRect.height * 0.88)
          }
        };

        this.studyEngine.handleUserTouch(touchPoint, buttonEl, hitResult);
      };

      window.addEventListener('pointerup', finishTap, { once: true });
      window.addEventListener('pointercancel', finishTap, { once: true });
    };

    // Bottom nav slots
    this.dom.bottomNavBar.querySelectorAll('.nav-slot-btn').forEach(btn => {
      btn.addEventListener('pointerdown', (e) => handlePointerDown(e, btn, false));
    });

    // Top nav slots
    this.dom.topNavBar.querySelectorAll('.top-icon-btn').forEach(btn => {
      btn.addEventListener('pointerdown', (e) => handlePointerDown(e, btn, true));
    });
  }

  getIconSVG(iconName) {
    switch (iconName) {
      case 'home':
        return `<svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor"><path d="M10 20v-6h4v6h5v-8h3L12 3 2 12h3v8z"/></svg>`;
      case 'search':
        return `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>`;
      case 'plus':
        return `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><rect x="3" y="3" width="18" height="18" rx="5" ry="5"/><line x1="12" y1="8" x2="12" y2="16"/><line x1="8" y1="12" x2="16" y2="12"/></svg>`;
      case 'heart':
        return `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/></svg>`;
      case 'user':
        return `<svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor"><circle cx="12" cy="7" r="4"/><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/></svg>`;
      case 'reels':
        return `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="5 3 19 12 5 21 5 3"/></svg>`;
      case 'shop':
        return `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"/><line x1="3" y1="6" x2="21" y2="6"/><path d="M16 10a4 4 0 0 1-8 0"/></svg>`;
      case 'message':
        return `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>`;
      default:
        return `<svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor"><circle cx="12" cy="12" r="6"/></svg>`;
    }
  }

  updateThumbReachOverlay() {
    if (!this.dom.thumbOverlay || !this.dom.phoneScreen) return;
    const handedness = this.telemetry.participant.handedness;
    const screenRect = this.dom.phoneScreen.getBoundingClientRect();
    const w = screenRect.width || 390;
    const h = screenRect.height || 776;

    // SVG arc paths for Comfort (Green), Reach (Yellow), and Stretch (Red)
    const pivotX = handedness === 'right' ? w * 0.95 : (handedness === 'left' ? w * 0.05 : w / 2);
    const pivotY = h * 0.94;

    this.dom.thumbOverlay.innerHTML = `
      <svg width="100%" height="100%" viewBox="0 0 ${w} ${h}">
        <circle cx="${pivotX}" cy="${pivotY}" r="${w * 0.52}" fill="rgba(34, 197, 94, 0.10)" stroke="rgba(34, 197, 94, 0.48)" stroke-width="2" stroke-dasharray="5 4" />
        <circle cx="${pivotX}" cy="${pivotY}" r="${w * 0.84}" fill="rgba(234, 179, 8, 0.06)" stroke="rgba(234, 179, 8, 0.42)" stroke-width="2" stroke-dasharray="5 4" />
        <text x="${handedness === 'right' ? w - 68 : 16}" y="${h - 68}" fill="#4ade80" font-size="11" font-weight="bold">Comfort</text>
        <text x="${handedness === 'right' ? w - 165 : 85}" y="${h - 140}" fill="#facc15" font-size="11" font-weight="bold">Reach Zone</text>
        <text x="${handedness === 'right' ? 22 : w - 102}" y="${h - 235}" fill="#f87171" font-size="11" font-weight="bold">Stretch Zone</text>
      </svg>
    `;
  }

  updateMetricsUI() {
    const summary = this.telemetry.getMetricsSummary();
    if (!summary) {
      if (this.dom.valBaselineMT) this.dom.valBaselineMT.textContent = '--';
      if (this.dom.valReconfigMT) this.dom.valReconfigMT.textContent = '--';
      if (this.dom.valAdaptMT) this.dom.valAdaptMT.textContent = '--';
      if (this.dom.valSlipSpike) this.dom.valSlipSpike.textContent = '--';
      if (this.dom.valHalfLife) this.dom.valHalfLife.textContent = '--';
      if (this.dom.valThroughput) this.dom.valThroughput.textContent = '--';
      if (this.dom.valR2) this.dom.valR2.textContent = '--';
      if (this.dom.valPValue) this.dom.valPValue.textContent = 'Awaiting Data';
      return;
    }

    if (this.dom.valBaselineMT) this.dom.valBaselineMT.textContent = summary.baseline.meanMT ? `${summary.baseline.meanMT}ms` : '--';
    if (this.dom.valReconfigMT) this.dom.valReconfigMT.textContent = summary.reconfiguration.meanMT ? `${summary.reconfiguration.meanMT}ms` : '--';
    if (this.dom.valAdaptMT) this.dom.valAdaptMT.textContent = summary.adaptation.meanMT ? `${summary.adaptation.meanMT}ms` : '--';
    if (this.dom.valSlipSpike) this.dom.valSlipSpike.textContent = summary.reconfiguration.count ? `${summary.habitSlipSpike}%` : '--';

    // Adaptation kinetics
    const postSwapTrials = this.telemetry.trials
      .filter(t => t.block === 'reconfiguration' || t.block === 'adaptation');

    const adaptMetrics = HabituationModel.calculateAdaptationFromTrials(postSwapTrials);
    if (this.dom.valHalfLife) this.dom.valHalfLife.textContent = postSwapTrials.length >= 5 ? `${adaptMetrics.halfLifeTrials} trials` : '--';

    // Fitts regression
    const correctTrials = this.telemetry.trials.filter(t => t.outcome === 'CORRECT');
    const fitData = correctTrials.map(t => ({ id: t.indexOfDifficulty, mt: t.movementTime }));
    const model = FittsModel.fitLinearModel(fitData);

    if (this.dom.valThroughput) this.dom.valThroughput.textContent = correctTrials.length >= 2 ? `${model.throughput.toFixed(1)} bps` : '--';
    if (this.dom.valR2) this.dom.valR2.textContent = correctTrials.length >= 2 ? model.r2.toFixed(3) : '--';

    // Paired comparison: Baseline vs Reconfiguration
    const baselineMTs = this.telemetry.trials.filter(t => t.block === 'baseline' && t.outcome === 'CORRECT').map(t => t.movementTime);
    const reconfigMTs = this.telemetry.trials.filter(t => t.block === 'reconfiguration' && t.outcome === 'CORRECT').map(t => t.movementTime);
    const ttest = Statistics.pairedTTest(baselineMTs, reconfigMTs);

    if (this.dom.valPValue) {
      const nTrials = this.telemetry.trials.length;
      this.dom.valPValue.textContent = (baselineMTs.length >= 2 && reconfigMTs.length >= 2)
        ? `p ${ttest.p} (d=${ttest.cohenD})`
        : `${nTrials} ${nTrials === 1 ? 'trial' : 'trials'} logged`;
    }
  }

  renderAllCharts() {
    const trials = this.telemetry.trials;
    if (this.dom.canvasAdaptation) this.chartEngine.renderAdaptationCurve(this.dom.canvasAdaptation, trials, this.swapIndex);
    if (this.dom.canvasFitts) this.chartEngine.renderFittsRegression(this.dom.canvasFitts, trials);
    if (this.dom.canvasLanding) this.chartEngine.renderLandingHeatmap(this.dom.canvasLanding, trials, this.dom.bottomNavBar);
    if (this.dom.canvasErgonomics) this.chartEngine.renderZoneComparison(this.dom.canvasErgonomics, trials);
  }

  showToast(message, type = 'info') {
    if (!this.dom.feedbackToast) return;
    this.dom.feedbackToast.textContent = message;
    this.dom.feedbackToast.className = `feedback-toast show ${type}`;
    clearTimeout(this.toastTimer);
    this.toastTimer = setTimeout(() => {
      this.dom.feedbackToast.classList.remove('show');
    }, 2400);
  }

  downloadFile(content, fileName, mimeType) {
    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = fileName;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  }
}

// Instantiate on DOM load
window.addEventListener('DOMContentLoaded', () => {
  window.app = new App();
  window.app.init();
});
