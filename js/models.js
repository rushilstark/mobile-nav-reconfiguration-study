/**
 * Motor Performance, Fitts's Law, and Ergonomic Models
 * Reference: ISO 9241-9, MacKenzie (1992), Hoober (2013), Norman (1981)
 */

export const FittsModel = {
  /**
   * Calculates Shannon formulation of Index of Difficulty (ID)
   * ID = log2(D / W + 1) [bits]
   * @param {number} distance - Distance to target center in px
   * @param {number} width - Target width in px
   * @returns {number} ID in bits
   */
  calculateID(distance, width) {
    if (width <= 0) width = 1;
    if (distance <= 0) distance = 1;
    return Math.log2((distance / width) + 1);
  },

  /**
   * Calculates Effective Target Width (We) from touch endpoint dispersion
   * We = 4.133 * SD
   * @param {number[]} coordinates - Touch coordinate distribution along approach axis
   * @returns {number} We in px
   */
  calculateWe(coordinates) {
    if (!coordinates || coordinates.length < 2) return 0;
    const mean = coordinates.reduce((a, b) => a + b, 0) / coordinates.length;
    const variance = coordinates.reduce((sum, val) => sum + Math.pow(val - mean, 2), 0) / (coordinates.length - 1);
    const sd = Math.sqrt(variance);
    return 4.133 * sd;
  },

  /**
   * Fits Fitts's Law: MT = a + b * ID via Ordinary Least Squares
   * @param {Array<{id: number, mt: number}>} dataPoints
   * @returns {{a: number, b: number, r2: number, throughput: number}}
   */
  fitLinearModel(dataPoints) {
    if (!dataPoints || dataPoints.length < 2) {
      return { a: 0, b: 0, r2: 0, throughput: 0 };
    }

    const n = dataPoints.length;
    let sumX = 0, sumY = 0, sumXY = 0, sumX2 = 0, sumY2 = 0;

    for (const pt of dataPoints) {
      sumX += pt.id;
      sumY += pt.mt;
      sumXY += pt.id * pt.mt;
      sumX2 += pt.id * pt.id;
      sumY2 += pt.mt * pt.mt;
    }

    const denom = (n * sumX2 - sumX * sumX);
    if (Math.abs(denom) < 1e-10) {
      return { a: sumY / n, b: 0, r2: 0, throughput: 0 };
    }

    const b = (n * sumXY - sumX * sumY) / denom;
    const a = (sumY - b * sumX) / n;

    // Pearson r and R^2
    const numR = (n * sumXY - sumX * sumY);
    const denR = Math.sqrt((n * sumX2 - sumX * sumX) * (n * sumY2 - sumY * sumY));
    const r = denR > 0 ? numR / denR : 0;
    const r2 = Math.min(1, Math.max(0, r * r));

    // Throughput TP = 1 / b [bits / second] (if MT in seconds)
    // If MT in milliseconds: TP = 1000 / b [bits/s]
    const throughput = b > 0 ? 1000 / b : 0;

    return { a, b, r2, throughput };
  }
};

export const ErgonomicModel = {
  /**
   * Determine thumb reach zone based on hand grip and screen coordinate
   * Following Hoober's 49% thumb zone and Bergstrom-Lehtovirta reach model
   * @param {number} x - Target center X
   * @param {number} y - Target center Y
   * @param {number} screenWidth - Viewport width
   * @param {number} screenHeight - Viewport height
   * @param {'right'|'left'|'both'} handedness
   * @returns {'comfort'|'reach'|'stretch'}
   */
  getThumbZone(x, y, screenWidth, screenHeight, handedness = 'right') {
    if (handedness === 'both') {
      // Two-handed index or two thumbs: central slots are comfortable, far corners reach
      const normX = x / screenWidth;
      return (normX >= 0.2 && normX <= 0.8) ? 'comfort' : 'reach';
    }

    // Pivot anchor (resting thumb joint)
    const pivotX = handedness === 'right' ? screenWidth * 0.95 : screenWidth * 0.05;
    const pivotY = screenHeight * 0.92;

    const dx = x - pivotX;
    const dy = y - pivotY;
    const radius = Math.sqrt(dx * dx + dy * dy);

    // Normalized radius relative to screen diagonal
    const diag = Math.sqrt(screenWidth * screenWidth + screenHeight * screenHeight);
    const normR = radius / diag;

    if (normR < 0.22) {
      return 'comfort'; // Natural thumb sweep arc
    } else if (normR < 0.36) {
      return 'reach';   // Requires slight thumb extension
    } else {
      return 'stretch'; // Corner opposite to hand grip (high motor penalty)
    }
  },

  /**
   * Returns biomechanical reach difficulty penalty factor (1.0 = comfort, 1.25 = reach, 1.6 = stretch)
   */
  getReachPenalty(zone) {
    switch (zone) {
      case 'comfort': return 1.0;
      case 'reach': return 1.28;
      case 'stretch': return 1.65;
      default: return 1.0;
    }
  }
};

export const HabituationModel = {
  /**
   * Computes unlearning half-life directly from post-swap trial records,
   * properly aggregating by trialNumber across participants when cohort data is present.
   * @param {Array} postSwapTrials
   */
  calculateAdaptationFromTrials(postSwapTrials) {
    if (!postSwapTrials || postSwapTrials.length < 5) {
      return { halfLifeTrials: 0, peakErrorRate: 0, asymptoticError: 0, decayConstant: 0 };
    }

    // Group by trialNumber across all subjects
    const byTrial = new Map();
    for (const t of postSwapTrials) {
      if (!byTrial.has(t.trialNumber)) byTrial.set(t.trialNumber, []);
      byTrial.get(t.trialNumber).push(t);
    }

    const sortedNums = Array.from(byTrial.keys()).sort((a, b) => a - b);
    // Single-subject fallback uses moving average; multi-subject uses per-trial displaced slip rates
    const isCohort = postSwapTrials.length > sortedNums.length;

    if (!isCohort) {
      const errArr = sortedNums.map(n => byTrial.get(n)[0].outcome === 'CORRECT' ? 0 : 1);
      return this.calculateAdaptationRate(errArr, 5);
    }

    const series = [];
    sortedNums.forEach((num, idx) => {
      const group = byTrial.get(num);
      const displaced = group.filter(t => t.targetId === 'search' || t.targetId === 'activity');
      const subset = displaced.length > 0 ? displaced : group;
      const slipRate = subset.filter(t => t.outcome === 'HABITUATION_SLIP').length / subset.length;
      if (displaced.length > 0) {
        series.push({ t: idx, errorRate: slipRate });
      }
    });

    if (series.length < 3) {
      return { halfLifeTrials: 3, peakErrorRate: 0, asymptoticError: 0, decayConstant: 0.23 };
    }

    const peak = series[0].errorRate;
    const tail = series.slice(-Math.min(4, series.length));
    const asymptotic = tail.reduce((a, b) => a + b.errorRate, 0) / tail.length;
    const deltaE = peak - asymptotic;

    let lambdaSum = 0;
    let validCount = 0;
    if (deltaE > 0.05) {
      for (const pt of series.slice(1, 10)) {
        const diff = pt.errorRate - asymptotic;
        if (diff > 0.02 && pt.t > 0) {
          const ratio = diff / deltaE;
          if (ratio > 0 && ratio < 1) {
            const lam = -Math.log(ratio) / pt.t;
            if (!isNaN(lam) && lam > 0.02 && lam < 1.5) {
              lambdaSum += lam;
              validCount++;
            }
          }
        }
      }
    }

    const decayConstant = validCount > 0 ? lambdaSum / validCount : 0.22;
    const halfLifeTrials = Math.max(1, Math.round(Math.log(2) / decayConstant));

    return {
      halfLifeTrials,
      peakErrorRate: Math.round(peak * 100),
      asymptoticError: Math.round(asymptotic * 100),
      decayConstant: Number(decayConstant.toFixed(3))
    };
  },

  /**
   * Fits exponential decay to adaptation error rates post-reconfiguration:
   * E(t) = E_inf + (E_0 - E_inf) * exp(-lambda * t)
   * @param {number[]} postSwapErrors - Array of 0 or 1 for each post-swap trial
   * @param {number} windowSize - Moving average window
   */
  calculateAdaptationRate(postSwapErrors, windowSize = 5) {
    if (!postSwapErrors || postSwapErrors.length < 5) {
      return { halfLifeTrials: 0, peakErrorRate: 0, asymptoticError: 0, decayConstant: 0 };
    }

    // Moving average of error rates
    const smoothed = [];
    for (let i = 0; i <= postSwapErrors.length - windowSize; i++) {
      const window = postSwapErrors.slice(i, i + windowSize);
      const avg = window.reduce((a, b) => a + b, 0) / window.length;
      smoothed.push({ t: i + windowSize / 2, errorRate: avg });
    }

    const peak = smoothed[0]?.errorRate || 0;
    const tail = smoothed.slice(-Math.min(5, smoothed.length));
    const asymptotic = tail.reduce((a, b) => a + b.errorRate, 0) / tail.length;

    // Linearized estimation of lambda: ln((E(t) - E_inf) / (E_0 - E_inf)) = -lambda * t
    let lambdaSum = 0;
    let validCount = 0;
    const deltaE = peak - asymptotic;

    if (deltaE > 0.05) {
      for (const pt of smoothed) {
        const diff = pt.errorRate - asymptotic;
        if (diff > 0.02) {
          const ratio = diff / deltaE;
          const lambda = -Math.log(ratio) / pt.t;
          if (!isNaN(lambda) && lambda > 0) {
            lambdaSum += lambda;
            validCount++;
          }
        }
      }
    }

    const decayConstant = validCount > 0 ? lambdaSum / validCount : 0.12;
    const halfLifeTrials = decayConstant > 0 ? Math.round(Math.log(2) / decayConstant) : 8;

    return {
      halfLifeTrials: Math.max(1, Math.min(postSwapErrors.length, halfLifeTrials)),
      peakErrorRate: Math.round(peak * 100),
      asymptoticError: Math.round(asymptotic * 100),
      decayConstant: Number(decayConstant.toFixed(3))
    };
  }
};

export const Statistics = {
  mean(arr) {
    if (!arr || arr.length === 0) return 0;
    return arr.reduce((a, b) => a + b, 0) / arr.length;
  },

  stdDev(arr) {
    if (!arr || arr.length < 2) return 0;
    const m = this.mean(arr);
    const variance = arr.reduce((s, v) => s + Math.pow(v - m, 2), 0) / (arr.length - 1);
    return Math.sqrt(variance);
  },

  /**
   * Paired Student's t-test comparing two conditions
   */
  pairedTTest(arr1, arr2) {
    const n = Math.min(arr1.length, arr2.length);
    if (n < 2) return { t: 0, p: 1, df: 0, cohenD: 0, significant: false };

    const diffs = [];
    for (let i = 0; i < n; i++) {
      diffs.push(arr2[i] - arr1[i]);
    }

    const meanDiff = this.mean(diffs);
    const sdDiff = this.stdDev(diffs);
    const seDiff = sdDiff / Math.sqrt(n);

    if (seDiff === 0) return { t: 0, p: 1, df: n - 1, cohenD: 0, significant: false };

    const t = meanDiff / seDiff;
    const df = n - 1;
    const cohenD = sdDiff > 0 ? meanDiff / sdDiff : 0;

    // Approximate two-tailed p-value using standard normal approximation for t-dist
    const absT = Math.abs(t);
    const p = Math.max(0.0001, Number((2 * (1 - this.normalCDF(absT))).toFixed(4)));

    return {
      t: Number(t.toFixed(3)),
      p: p < 0.001 ? '< 0.001' : p,
      df,
      cohenD: Number(cohenD.toFixed(3)),
      significant: p < 0.05
    };
  },

  normalCDF(x) {
    // Abramowitz and Stegun approximation
    const b1 = 0.319381530;
    const b2 = -0.356563782;
    const b3 = 1.781477937;
    const b4 = -1.821255978;
    const b5 = 1.330274429;
    const p = 0.2316419;
    const c = 0.39894228;

    if (x >= 0.0) {
      const t = 1.0 / (1.0 + p * x);
      return (1.0 - c * Math.exp(-x * x / 2.0) * t *
        (t * (t * (t * (t * b5 + b4) + b3) + b2) + b1));
    } else {
      const t = 1.0 / (1.0 - p * x);
      return (c * Math.exp(-x * x / 2.0) * t *
        (t * (t * (t * (t * b5 + b4) + b3) + b2) + b1));
    }
  }
};
