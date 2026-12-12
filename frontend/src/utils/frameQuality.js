// Cheap, dependency-free frame-quality scoring for live multi-frame capture.
//
// The score means "how suitable is this frame to hand to the scanner" (sharp, well exposed, steady).
// It is NOT a prediction of weight accuracy and is only ever used to RANK frames of the same scene.
// Frames are compared with each other, so no absolute "good enough" threshold is invented here;
// the backend still validates the chosen photo with its own, configurable limits.

/** Downscale target for scoring. Large enough to see blur, small enough to cost ~1 ms per frame. */
export const ANALYSIS_WIDTH = 160;

/** RGBA ImageData-like object -> Uint8ClampedArray luma (BT.601). */
export function toGray({ data, width, height }) {
  const gray = new Uint8ClampedArray(width * height);
  for (let i = 0, p = 0; i < gray.length; i += 1, p += 4) {
    gray[i] = (data[p] * 299 + data[p + 1] * 587 + data[p + 2] * 114) / 1000;
  }
  return gray;
}

/** Variance of the 4-neighbour Laplacian (same blur measure the backend uses). Higher = sharper. */
export function laplacianVariance(gray, width, height) {
  if (width < 3 || height < 3) return 0;
  let sum = 0;
  let sumSq = 0;
  let n = 0;
  for (let y = 1; y < height - 1; y += 1) {
    for (let x = 1; x < width - 1; x += 1) {
      const i = y * width + x;
      const v = 4 * gray[i] - gray[i - 1] - gray[i + 1] - gray[i - width] - gray[i + width];
      sum += v;
      sumSq += v * v;
      n += 1;
    }
  }
  const mean = sum / n;
  return sumSq / n - mean * mean;
}

/** Mean brightness and the share of pixels at the clipped extremes. */
export function exposureStats(gray) {
  let total = 0;
  let dark = 0;
  let bright = 0;
  for (let i = 0; i < gray.length; i += 1) {
    total += gray[i];
    if (gray[i] <= 8) dark += 1;
    else if (gray[i] >= 247) bright += 1;
  }
  const n = gray.length || 1;
  return { mean: total / n, clippedFraction: (dark + bright) / n };
}

/** Mean absolute difference (0..255) between two same-size gray frames: how much the scene moved. */
export function motionBetween(a, b) {
  if (!a || !b || a.length !== b.length || a.length === 0) return null;
  let diff = 0;
  for (let i = 0; i < a.length; i += 1) diff += Math.abs(a[i] - b[i]);
  return diff / a.length;
}

/** Raw metrics for one frame. `previousGray` (same size) adds motion; omit for the first frame. */
export function measureFrame(imageData, previousGray = null) {
  const gray = toGray(imageData);
  const { mean, clippedFraction } = exposureStats(gray);
  return {
    gray,
    sharpness: laplacianVariance(gray, imageData.width, imageData.height),
    brightness: mean,
    clippedFraction,
    motion: motionBetween(gray, previousGray),
  };
}

/**
 * Rank frames from one capture window. `metrics` is an array of {sharpness, brightness, clippedFraction,
 * motion|null}. Returns {index, scores} where index is the best frame or -1 when nothing usable exists.
 *
 * Sharpness is judged relative to the sharpest frame of the SAME window (a lower-detail scene does not
 * make every frame "bad"); heavy clipping and scene motion subtract from the score. Frames that are
 * essentially black/white are dropped outright.
 */
export function pickBestFrame(metrics) {
  if (!Array.isArray(metrics) || metrics.length === 0) return { index: -1, scores: [] };
  const maxSharp = Math.max(...metrics.map((m) => m.sharpness || 0), 1e-9);
  const scores = metrics.map((m) => {
    if (m.brightness < 15 || m.brightness > 240 || m.clippedFraction > 0.6) return 0;
    const sharp = (m.sharpness || 0) / maxSharp; // 0..1 within the window
    const clipPenalty = Math.min(1, m.clippedFraction / 0.3);
    const motionPenalty = m.motion == null ? 0 : Math.min(1, m.motion / 40);
    return Math.max(0, 0.7 * sharp + 0.15 * (1 - clipPenalty) + 0.15 * (1 - motionPenalty));
  });
  let best = -1;
  let bestScore = 0;
  scores.forEach((s, i) => {
    if (s > bestScore) {
      best = i;
      bestScore = s;
    }
  });
  return { index: best, scores };
}

/**
 * Capture a bounded burst from a <video>, keep only the best frame's JPEG and drop every other buffer.
 * `grab()` returns a small ImageData of the current video frame; `encode()` resolves a full-size JPEG Blob
 * and is only called when the frame is the best so far. Resolves {blob, frames, chosen, scores}.
 */
export async function captureBestFrame({ grab, encode, frames = 4, intervalMs = 300, signal }) {
  let previousGray = null;
  let best = { blob: null, score: -1, index: -1 };
  const metrics = [];
  for (let i = 0; i < frames; i += 1) {
    if (signal?.aborted) throw new DOMException('aborted', 'AbortError');
    const small = grab(); // ImageData at ANALYSIS_WIDTH
    const m = measureFrame(small, previousGray);
    previousGray = m.gray;
    metrics.push({ sharpness: m.sharpness, brightness: m.brightness, clippedFraction: m.clippedFraction, motion: m.motion });
    // Re-rank incrementally and encode only when this frame is the current best (discarded frames cost nothing).
    const { index, scores } = pickBestFrame(metrics);
    if (index === i) { // ordering between frames does not depend on the window's max sharpness
      const blob = await encode();
      best = { blob, score: scores[i], index: i };
    }
    if (i < frames - 1) await new Promise((resolve) => setTimeout(resolve, intervalMs));
  }
  const final = pickBestFrame(metrics);
  return { blob: best.blob, frames: metrics.length, chosen: best.index, scores: final.scores };
}
