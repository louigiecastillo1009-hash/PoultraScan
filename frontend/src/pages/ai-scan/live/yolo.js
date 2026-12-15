// Pure YOLO helpers (no DOM, no onnxruntime): letterbox geometry, output decoding, NMS.
// They mirror backend/scan_cv/detector.py so a frame produces comparable boxes on both sides.

/** Geometry for fitting a srcW x srcH frame into a size x size square, centred, aspect preserved. */
export function letterboxParams(srcW, srcH, size) {
  const scale = Math.min(size / srcH, size / srcW);
  const newW = Math.round(srcW * scale);
  const newH = Math.round(srcH * scale);
  return {
    size,
    scale,
    newW,
    newH,
    padX: Math.round((size - newW) / 2 - 0.1) || 0, // `|| 0` turns -0 into 0
    padY: Math.round((size - newH) / 2 - 0.1) || 0,
  };
}

export function iou(a, b) {
  const iw = Math.min(a.x2, b.x2) - Math.max(a.x1, b.x1);
  const ih = Math.min(a.y2, b.y2) - Math.max(a.y1, b.y1);
  if (iw <= 0 || ih <= 0) return 0;
  const inter = iw * ih;
  const union = (a.x2 - a.x1) * (a.y2 - a.y1) + (b.x2 - b.x1) * (b.y2 - b.y1) - inter;
  return union > 0 ? inter / union : 0;
}

/** Share of the SMALLER box covered by the other (catches a small box inside a big one, which IoU misses). */
export function overlapShare(a, b) {
  const iw = Math.min(a.x2, b.x2) - Math.max(a.x1, b.x1);
  const ih = Math.min(a.y2, b.y2) - Math.max(a.y1, b.y1);
  if (iw <= 0 || ih <= 0) return 0;
  const small = Math.min((a.x2 - a.x1) * (a.y2 - a.y1), (b.x2 - b.x1) * (b.y2 - b.y1));
  return small > 0 ? (iw * ih) / small : 0;
}

/** Greedy NMS. `boxes` must be sorted best-first. */
export function nms(boxes, iouThreshold) {
  const kept = [];
  for (const box of boxes) {
    if (kept.every((k) => iou(k, box) <= iouThreshold)) kept.push(box);
  }
  return kept;
}

/** Drop boxes that cannot be a whole chicken (tiny, odd aspect, mostly inside a stronger box). Best-first input. */
export function filterFalseBoxes(boxes, width, height, cfg) {
  const minSide = cfg.minBoxSideFraction * Math.min(width, height);
  const kept = [];
  for (const b of boxes) {
    const w = b.x2 - b.x1;
    const h = b.y2 - b.y1;
    if (w < minSide || h < minSide) continue;
    const aspect = w / h;
    if (aspect < cfg.minAspect || aspect > cfg.maxAspect) continue;
    if (kept.some((k) => overlapShare(k, b) >= cfg.containmentSuppress)) continue;
    kept.push(b);
  }
  return kept;
}

/**
 * Decode a (1, 5, N) output laid out as rows cx, cy, w, h, score (row-major), in letterboxed pixels,
 * into boxes in SOURCE-frame pixels plus normalised 0..1 coordinates.
 */
export function decodeOutput(output, count, lb, srcW, srcH, cfg) {
  const candidates = [];
  const score = 4 * count;
  for (let i = 0; i < count; i += 1) {
    const s = output[score + i];
    if (s < cfg.minConfidence) continue;
    const cx = output[i];
    const cy = output[count + i];
    const w = output[2 * count + i];
    const h = output[3 * count + i];
    const clamp = (v, max) => Math.min(max, Math.max(0, v));
    candidates.push({
      x1: clamp((cx - w / 2 - lb.padX) / lb.scale, srcW),
      y1: clamp((cy - h / 2 - lb.padY) / lb.scale, srcH),
      x2: clamp((cx + w / 2 - lb.padX) / lb.scale, srcW),
      y2: clamp((cy + h / 2 - lb.padY) / lb.scale, srcH),
      confidence: s,
    });
  }
  candidates.sort((a, b) => b.confidence - a.confidence);
  const kept = filterFalseBoxes(nms(candidates, cfg.nmsIou), srcW, srcH, cfg).slice(0, cfg.maxDetections);
  return kept.map((b) => ({
    ...b,
    nx1: b.x1 / srcW, ny1: b.y1 / srcH, nx2: b.x2 / srcW, ny2: b.y2 / srcH,
  }));
}

/** RGBA pixels (already letterboxed to size x size) -> planar RGB float in [0,1], written INTO `target` (reused). */
export function rgbaToTensor(rgba, size, target) {
  const plane = size * size;
  for (let i = 0, p = 0; i < plane; i += 1, p += 4) {
    target[i] = rgba[p] / 255;
    target[plane + i] = rgba[p + 1] / 255;
    target[2 * plane + i] = rgba[p + 2] / 255;
  }
  return target;
}
