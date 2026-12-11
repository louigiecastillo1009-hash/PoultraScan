// Pure geometry for drawing detection boxes over a <video>/<img>.
// Boxes are stored normalised (0-1) against the ORIGINAL image/frame so they
// survive resizing, rotation, cropping and mirroring.

/**
 * Rect (in container pixels) that the image content actually occupies once
 * object-fit is applied. For "cover" it may extend past the container (the
 * cropped part); for "contain" it is letterboxed inside it.
 */
export function contentRect(containerW, containerH, imageW, imageH, fit = 'cover') {
  if (!containerW || !containerH || !imageW || !imageH) return null;
  const imageAspect = imageW / imageH;
  const containerAspect = containerW / containerH;
  const fillWidth = fit === 'cover' ? imageAspect < containerAspect : imageAspect > containerAspect;
  const w = fillWidth ? containerW : containerH * imageAspect;
  const h = fillWidth ? containerW / imageAspect : containerH;
  return { x: (containerW - w) / 2, y: (containerH - h) / 2, w, h };
}

/** Normalised box ({x,y,width,height} 0-1) -> container-pixel box. */
export function boxToRect(box, rect, mirrored = false) {
  if (!box || !rect) return null;
  const x = mirrored ? 1 - box.x - box.width : box.x;
  return {
    left: rect.x + x * rect.w,
    top: rect.y + box.y * rect.h,
    width: box.width * rect.w,
    height: box.height * rect.h,
  };
}

/** Accepts backend detections with either box_norm or pixel bounding_box. */
export function normaliseBox(detection, imageW, imageH) {
  // Prefer the padded display box (visual only); fall back to the model box.
  if (detection.display_box_norm) return detection.display_box_norm;
  if (detection.box_norm) return detection.box_norm;
  const b = detection.bounding_box;
  if (!b || !imageW || !imageH) return null;
  return { x: b.x / imageW, y: b.y / imageH, width: b.width / imageW, height: b.height / imageH };
}

/**
 * Stored detections use CENTRE x/y + width/height in pixels of the analysed image. Prefer the
 * normalised top-left box the backend sends (independent of resizing/EXIF); otherwise convert the
 * centre box using the image's own pixel size.
 */
export function detectionToNorm(detection, imageW, imageH) {
  if (detection?.box_norm) return detection.box_norm;
  const b = detection?.bounding_box ?? detection;
  if (!b || !imageW || !imageH || !(b.width > 0) || !(b.height > 0)) return null;
  return {
    x: (b.x - b.width / 2) / imageW,
    y: (b.y - b.height / 2) / imageH,
    width: b.width / imageW,
    height: b.height / imageH,
  };
}

/** Clamp a container-pixel box to the picture rectangle itself (never the empty letterbox area). */
export function clampToRect(box, rect) {
  if (!box || !rect) return null;
  const left = Math.max(rect.x, box.left);
  const top = Math.max(rect.y, box.top);
  const right = Math.min(rect.x + rect.w, box.left + box.width);
  const bottom = Math.min(rect.y + rect.h, box.top + box.height);
  if (right <= left || bottom <= top) return null;
  return { left, top, width: right - left, height: bottom - top };
}

/** Clamp a pixel box to the container so labels never cause overflow. */
export function clampToContainer(rect, containerW, containerH) {
  if (!rect) return null;
  const left = Math.max(0, rect.left);
  const top = Math.max(0, rect.top);
  const right = Math.min(containerW, rect.left + rect.width);
  const bottom = Math.min(containerH, rect.top + rect.height);
  if (right <= left || bottom <= top) return null; // fully cropped out
  return { left, top, width: right - left, height: bottom - top };
}
