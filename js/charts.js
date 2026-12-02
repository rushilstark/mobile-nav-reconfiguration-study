/**
 * High-Performance Visualization and Charting Engine
 * Renders Adaptation Curves, Fitts's Law Regressions, Spatial Heatmaps, and Ergonomic Bar Charts
 * directly to HTML5 Canvas and SVG.
 */

import { FittsModel, Statistics } from './models.js';

export class ChartEngine {
  constructor() {
    this.colors = {
      primary: '#0ea5e9',      // Sky blue
      baseline: '#3b82f6',     // Blue
      reconfig: '#ef4444',     // Red / Accent
      adaptation: '#10b981',   // Emerald green
      correct: '#22c55e',      // Green
      slip: '#f97316',         // Orange
      miss: '#eab308',         // Yellow
      wrong: '#a855f7',        // Purple
      text: '#e2e8f0',
      muted: '#64748b',
      grid: '#334155',
      background: '#0f172a'
    };
  }

  /**
   * Render Trial Adaptation Curve (Trial # vs MT with Swap Marker)
   * Automatically aggregates per-trial means across participants when cohort data is loaded.
   */
  renderAdaptationCurve(canvas, trials, swapIndex = 30) {
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const dpr = window.devicePixelRatio || 1;
    const width = canvas.clientWidth || 600;
    const height = canvas.clientHeight || 280;

    canvas.width = width * dpr;
    canvas.height = height * dpr;
    ctx.scale(dpr, dpr);
    ctx.clearRect(0, 0, width, height);

    if (!trials || trials.length === 0) {
      ctx.fillStyle = this.colors.muted;
      ctx.font = '13px sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('Start a study or simulate subjects to plot adaptation kinetics.', width / 2, height / 2);
      return;
    }

    const pad = { top: 35, right: 20, bottom: 40, left: 66 };
    const chartW = width - pad.left - pad.right;
    const chartH = height - pad.top - pad.bottom;

    // Group by trialNumber to handle both single-subject and cohort data cleanly
    const byTrial = new Map();
    for (const t of trials) {
      if (!byTrial.has(t.trialNumber)) byTrial.set(t.trialNumber, []);
      byTrial.get(t.trialNumber).push(t);
    }

    const trialNums = Array.from(byTrial.keys()).sort((a, b) => a - b);
    const maxTrial = Math.max(...trialNums, swapIndex * 2, 20);
    const aggregated = trialNums.map(num => {
      const group = byTrial.get(num);
      const meanMT = Statistics.mean(group.map(g => g.movementTime));
      const slipRatio = group.filter(g => g.outcome === 'HABITUATION_SLIP').length / group.length;
      const errRatio = group.filter(g => g.outcome !== 'CORRECT').length / group.length;
      return {
        trialNumber: num,
        movementTime: meanMT,
        slipRatio,
        errRatio,
        dominantOutcome: slipRatio > 0.2 ? 'HABITUATION_SLIP' : (errRatio > 0.2 ? 'ADJACENT_MISS' : 'CORRECT')
      };
    });

    const maxMT = Math.min(2500, Math.max(...aggregated.map(t => t.movementTime), 900));
    const minMT = 0;

    const getX = (trialNum) => pad.left + (trialNum / maxTrial) * chartW;
    const getY = (mt) => pad.top + chartH - ((mt - minMT) / (maxMT - minMT)) * chartH;

    // Background Grid
    ctx.strokeStyle = this.colors.grid;
    ctx.lineWidth = 1;
    ctx.setLineDash([4, 4]);

    const step = maxMT > 1400 ? 400 : 200;
    for (let mt = step; mt <= maxMT; mt += step) {
      const y = getY(mt);
      ctx.beginPath();
      ctx.moveTo(pad.left, y);
      ctx.lineTo(width - pad.right, y);
      ctx.stroke();

      ctx.fillStyle = this.colors.muted;
      ctx.font = '11px sans-serif';
      ctx.textAlign = 'right';
      ctx.fillText(`${mt}ms`, pad.left - 8, y + 4);
    }
    ctx.setLineDash([]);

    // Vertical Swap Point Line
    const swapX = getX(swapIndex + 0.5);
    ctx.strokeStyle = 'rgba(239, 68, 68, 0.75)';
    ctx.lineWidth = 2;
    ctx.setLineDash([6, 3]);
    ctx.beginPath();
    ctx.moveTo(swapX, pad.top);
    ctx.lineTo(swapX, height - pad.bottom);
    ctx.stroke();
    ctx.setLineDash([]);

    // Swap Annotation
    ctx.fillStyle = '#ef4444';
    ctx.font = 'bold 11px sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('⚡ RECONFIGURATION SWAP', swapX, pad.top - 12);

    // Plot Trials Line
    ctx.beginPath();
    let first = true;
    aggregated.forEach((t) => {
      const x = getX(t.trialNumber);
      const y = getY(t.movementTime);
      if (first) {
        ctx.moveTo(x, y);
        first = false;
      } else {
        ctx.lineTo(x, y);
      }
    });
    ctx.strokeStyle = 'rgba(56, 189, 248, 0.65)';
    ctx.lineWidth = 2;
    ctx.stroke();

    // Plot Data Points
    aggregated.forEach((t) => {
      const x = getX(t.trialNumber);
      const y = getY(t.movementTime);
      let pointColor = this.colors.correct;

      if (t.dominantOutcome === 'HABITUATION_SLIP') pointColor = this.colors.slip;
      else if (t.dominantOutcome === 'ADJACENT_MISS') pointColor = this.colors.miss;

      ctx.fillStyle = pointColor;
      ctx.beginPath();
      ctx.arc(x, y, t.dominantOutcome === 'HABITUATION_SLIP' ? 5.5 : 3.8, 0, Math.PI * 2);
      ctx.fill();

      if (t.dominantOutcome === 'HABITUATION_SLIP') {
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 1.5;
        ctx.stroke();
      }
    });

    // Axis Labels
    ctx.fillStyle = this.colors.text;
    ctx.font = '12px sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('Trial Number', pad.left + chartW / 2, height - 8);

    ctx.save();
    ctx.translate(12, pad.top + chartH / 2);
    ctx.rotate(-Math.PI / 2);
    ctx.fillText('Movement Time (ms)', 0, 0);
    ctx.restore();
  }

  /**
   * Render Fitts's Law Model: MT vs ID with Linear Regression Fit
   */
  renderFittsRegression(canvas, trials) {
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const dpr = window.devicePixelRatio || 1;
    const width = canvas.clientWidth || 600;
    const height = canvas.clientHeight || 280;

    canvas.width = width * dpr;
    canvas.height = height * dpr;
    ctx.scale(dpr, dpr);

    ctx.clearRect(0, 0, width, height);

    if (!trials || trials.length < 2) {
      ctx.fillStyle = this.colors.muted;
      ctx.font = '13px sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('Accumulating trial data for Fitts regression...', width / 2, height / 2);
      return;
    }

    const pad = { top: 35, right: 20, bottom: 40, left: 66 };
    const chartW = width - pad.left - pad.right;
    const chartH = height - pad.top - pad.bottom;

    // Filter correct trials
    const correctTrials = trials.filter(t => t.outcome === 'CORRECT' && t.indexOfDifficulty > 0);
    if (correctTrials.length < 2) {
      ctx.fillStyle = this.colors.muted;
      ctx.font = '13px sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('Accumulating trial data for Fitts regression...', width / 2, height / 2);
      return;
    }

    const maxID = Math.max(...correctTrials.map(t => t.indexOfDifficulty), 4.5);
    const minID = 1.0;
    const maxMT = Math.max(...correctTrials.map(t => t.movementTime), 800);
    const minMT = 0;

    const getX = (id) => pad.left + ((id - minID) / (maxID - minID)) * chartW;
    const getY = (mt) => pad.top + chartH - ((mt - minMT) / (maxMT - minMT)) * chartH;

    // Grid
    ctx.strokeStyle = this.colors.grid;
    ctx.lineWidth = 1;
    ctx.setLineDash([4, 4]);

    for (let id = 1.5; id <= maxID; id += 0.5) {
      const x = getX(id);
      ctx.beginPath();
      ctx.moveTo(x, pad.top);
      ctx.lineTo(x, height - pad.bottom);
      ctx.stroke();

      ctx.fillStyle = this.colors.muted;
      ctx.font = '11px sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText(id.toFixed(1), x, height - pad.bottom + 16);
    }
    ctx.setLineDash([]);

    // Fit model
    const fitData = correctTrials.map(t => ({ id: t.indexOfDifficulty, mt: t.movementTime }));
    const model = FittsModel.fitLinearModel(fitData);

    // Draw Regression Line
    const xStart = minID;
    const xEnd = maxID;
    const yStart = model.a + model.b * xStart;
    const yEnd = model.a + model.b * xEnd;

    ctx.strokeStyle = '#38bdf8';
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    ctx.moveTo(getX(xStart), getY(yStart));
    ctx.lineTo(getX(xEnd), getY(yEnd));
    ctx.stroke();

    // Draw Scatter points
    correctTrials.forEach(t => {
      const x = getX(t.indexOfDifficulty);
      const y = getY(t.movementTime);
      ctx.fillStyle = t.block === 'baseline' ? '#3b82f6' : '#10b981';
      ctx.beginPath();
      ctx.arc(x, y, 4, 0, Math.PI * 2);
      ctx.fill();
    });

    // Model Equation Legend Box
    const boxW = Math.min(220, chartW - 8);
    ctx.fillStyle = 'rgba(15, 23, 42, 0.88)';
    ctx.strokeStyle = '#334155';
    ctx.lineWidth = 1;
    ctx.fillRect(pad.left + 6, pad.top + 5, boxW, 48);
    ctx.strokeRect(pad.left + 6, pad.top + 5, boxW, 48);

    ctx.fillStyle = '#38bdf8';
    ctx.font = 'bold 11px sans-serif';
    ctx.textAlign = 'left';
    ctx.fillText(`MT = ${Math.round(model.a)} + ${Math.round(model.b)} · ID`, pad.left + 14, pad.top + 23);

    ctx.fillStyle = '#94a3b8';
    ctx.font = '10px sans-serif';
    ctx.fillText(`R² = ${model.r2.toFixed(3)} | TP = ${model.throughput.toFixed(1)} bits/s`, pad.left + 14, pad.top + 41);

    // Axis Labels
    ctx.fillStyle = this.colors.text;
    ctx.font = '12px sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('Index of Difficulty ID (bits)', pad.left + chartW / 2, height - 8);

    ctx.save();
    ctx.translate(12, pad.top + chartH / 2);
    ctx.rotate(-Math.PI / 2);
    ctx.fillText('Movement Time (ms)', 0, 0);
    ctx.restore();
  }

  /**
   * Render Spatial Landing Dispersion Heatmap across Bottom Bar Slots
   */
  renderLandingHeatmap(canvas, trials) {
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const dpr = window.devicePixelRatio || 1;
    const width = canvas.clientWidth || 360;
    const height = canvas.clientHeight || 120;

    canvas.width = width * dpr;
    canvas.height = height * dpr;
    ctx.scale(dpr, dpr);

    ctx.clearRect(0, 0, width, height);

    // Draw 5 navigation slots
    const slotW = width / 5;
    const slotLabels = ['Home', 'Slot 2', 'Create', 'Slot 4', 'Profile'];

    for (let i = 0; i < 5; i++) {
      const x = i * slotW;
      ctx.strokeStyle = '#334155';
      ctx.lineWidth = 1;
      ctx.strokeRect(x, 8, slotW, height - 16);

      ctx.fillStyle = '#94a3b8';
      ctx.font = '10px sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText(slotLabels[i], x + slotW / 2, height - 13);
    }

    if (!trials || trials.length === 0) return;

    // Plot touch points mapped onto phone viewport coordinate space (390px)
    trials.forEach((t, idx) => {
      if (!t.touchCoordinates) return;
      const phoneW = t.targetBounds?.viewportWidth || 390;
      const normX = t.touchCoordinates.x / phoneW;
      const canvasX = Math.min(width - 6, Math.max(6, normX * width));
      // Deterministic slight vertical scatter by trial index to avoid redraw flicker
      const jitter = (((idx * 37) % 100) / 100 - 0.5) * 34;
      const canvasY = (height - 10) / 2 + jitter;

      ctx.beginPath();
      ctx.arc(canvasX, canvasY, t.outcome === 'HABITUATION_SLIP' ? 5.5 : 3.5, 0, Math.PI * 2);

      if (t.outcome === 'CORRECT') {
        ctx.fillStyle = 'rgba(34, 197, 94, 0.55)';
      } else if (t.outcome === 'HABITUATION_SLIP') {
        ctx.fillStyle = 'rgba(239, 68, 68, 0.9)';
      } else {
        ctx.fillStyle = 'rgba(234, 179, 8, 0.75)';
      }
      ctx.fill();
    });
  }

  /**
   * Render Ergonomic Zone Comparison (Comfort vs Reach vs Stretch)
   */
  renderZoneComparison(canvas, trials) {
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const dpr = window.devicePixelRatio || 1;
    const width = canvas.clientWidth || 300;
    const height = canvas.clientHeight || 200;

    canvas.width = width * dpr;
    canvas.height = height * dpr;
    ctx.scale(dpr, dpr);

    ctx.clearRect(0, 0, width, height);

    if (!trials || trials.length === 0) {
      ctx.fillStyle = this.colors.muted;
      ctx.font = '12px sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('No zone telemetry yet.', width / 2, height / 2);
      return;
    }

    const zones = ['comfort', 'reach', 'stretch'];
    const zoneLabels = ['Comfort Zone', 'Reach Zone', 'Stretch Zone'];
    const zoneColors = ['#22c55e', '#eab308', '#ef4444'];

    const stats = zones.map(z => {
      const subset = trials.filter(t => t.thumbZone === z && t.outcome === 'CORRECT');
      const meanMT = subset.length > 0 ? Statistics.mean(subset.map(t => t.movementTime)) : 0;
      const allZoneTrials = trials.filter(t => t.thumbZone === z);
      const errors = allZoneTrials.filter(t => t.outcome !== 'CORRECT').length;
      const errorRate = allZoneTrials.length > 0 ? (errors / allZoneTrials.length) * 100 : 0;
      return { meanMT, errorRate, count: allZoneTrials.length };
    });

    const maxMT = Math.max(...stats.map(s => s.meanMT), 600);
    const barWidth = 55;
    const spacing = (width - 40 - barWidth * 3) / 2;

    stats.forEach((s, i) => {
      const x = 20 + i * (barWidth + spacing);
      const barH = Math.max(4, (s.meanMT / maxMT) * (height - 65));
      const y = height - 28 - barH;

      // Draw bar
      ctx.fillStyle = zoneColors[i];
      ctx.fillRect(x, y, barWidth, barH);

      // Value label
      ctx.fillStyle = this.colors.text;
      ctx.font = 'bold 11px sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText(s.count > 0 ? `${Math.round(s.meanMT)}ms` : 'N/A', x + barWidth / 2, y - 6);

      // Error label
      if (s.count > 0 && barH > 22) {
        ctx.fillStyle = '#0f172a';
        ctx.font = 'bold 10px sans-serif';
        ctx.fillText(`${Math.round(s.errorRate)}% err`, x + barWidth / 2, y + 14);
      }

      // Zone name
      ctx.fillStyle = this.colors.muted;
      ctx.font = '10px sans-serif';
      ctx.fillText(zoneLabels[i].split(' ')[0], x + barWidth / 2, height - 10);
    });
  }
}
