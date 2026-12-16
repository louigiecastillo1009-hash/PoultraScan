// Executes an encoding plan in whichever context supports it: a Web Worker (off the main thread) or, as a fallback, the page itself.
// Uses only standard browser APIs (createImageBitmap, OffscreenCanvas / <canvas>); no dependency. Decodes ONCE, encodes every attempt
// from those original pixels, and releases the bitmap and canvases as it goes.
import { IMAGE_LIMITS, buildAttempts } from './imagePlan.js';

const abortError = () => Object.assign(new Error('aborted'), { name: 'AbortError' });

async function decode(blob) {
  if (typeof createImageBitmap === 'function') {
    // 'from-image' applies the EXIF orientation, so the pixels are the way the person sees the photo (portrait stays portrait).
    return createImageBitmap(blob, { imageOrientation: 'from-image' });
  }
  if (typeof document === 'undefined') throw new Error('no decoder');
  const url = URL.createObjectURL(blob);
  try {
    const img = new Image();
    img.decoding = 'async';
    img.src = url;
    await img.decode(); // browsers apply EXIF orientation to <img> by default
    return img;
  } finally {
    URL.revokeObjectURL(url);
  }
}

function makeCanvas(width, height) {
  if (typeof OffscreenCanvas !== 'undefined') return new OffscreenCanvas(width, height);
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  return canvas;
}

async function encode(source, width, height, quality) {
  const canvas = makeCanvas(width, height);
  try {
    const ctx = canvas.getContext('2d', { alpha: false });
    ctx.fillStyle = '#ffffff'; // transparency (PNG/WebP) flattens onto white, as the backend does
    ctx.fillRect(0, 0, width, height);
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(source, 0, 0, width, height); // no sharpening, no enhancement: only resampling when the size changes
    if (typeof canvas.convertToBlob === 'function') return await canvas.convertToBlob({ type: 'image/jpeg', quality });
    return await new Promise((resolve, reject) => canvas.toBlob((b) => (b ? resolve(b) : reject(new Error('encode failed'))), 'image/jpeg', quality));
  } finally {
    canvas.width = 0; // release the canvas memory now, not at garbage collection
    canvas.height = 0;
  }
}

// Returns { blob, width, height, quality, scale, attempts } where attempts lists every size tried. Throws when nothing fits maxBytes.
export async function optimize(blob, limits = IMAGE_LIMITS, { signal, isCancelled } = {}) {
  const cancelled = () => signal?.aborted || (isCancelled && isCancelled());
  if (cancelled()) throw abortError();
  const source = await decode(blob);
  try {
    const plan = buildAttempts(source.width, source.height, limits);
    const tried = [];
    let best = null;
    for (const attempt of plan) {
      if (cancelled()) throw abortError();
      const out = await encode(source, attempt.width, attempt.height, attempt.quality);
      tried.push({ width: attempt.width, height: attempt.height, quality: attempt.quality, bytes: out.size });
      if (out.size <= limits.maxBytes && (!best || out.size < best.blob.size)) best = { blob: out, ...attempt };
      if (out.size <= limits.preferredBytes) {
        best = { blob: out, ...attempt };
        break; // best quality first: the first attempt that fits is the one to keep
      }
    }
    if (!best) throw new Error('could not fit the size limit');
    return { ...best, attempts: tried, sourceWidth: source.width, sourceHeight: source.height };
  } finally {
    if (typeof source.close === 'function') source.close(); // ImageBitmap: free the decoded pixels
  }
}
