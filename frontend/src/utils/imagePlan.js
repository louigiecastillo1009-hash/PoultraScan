// Pure decisions for preparing a photo before upload: what to measure, when to leave a file alone, and the bounded ladder of
// encoding attempts. No browser APIs here, so every rule is unit-tested in Node. The codec (imageCodec.js) only executes a plan.

export const IMAGE_LIMITS = Object.freeze({
  backendMaxBytes: 10 * 1024 * 1024, // the backend's own security limit (unchanged)
  preferredBytes: 6 * 1024 * 1024, // at or under this a supported photo is uploaded untouched
  maxBytes: 8 * 1024 * 1024, // the most we will ever send: leaves 2 MiB for multipart framing and form fields
  maxPixels: 60_000_000, // mirrors the backend's JPEG decoded-pixel limit; refused before any decoding
  maxFullDecodePixels: 25_000_000, // the backend decodes PNG/WebP in full, so larger ones are re-encoded here first
  maxSide: 2560, // client cap on the long side; the backend analyses at <= 1920 px, so nothing it uses is lost
  minSide: 1280, // never shrink below this long side
  // Quality floor 0.88: on the failure photos detection lost a chicken at q0.85 and q0.80 (see the evaluation report), so quality is
  // never pushed lower; resolution is reduced instead.
  qualities: Object.freeze([0.92, 0.9, 0.88]), // tried first, at full (capped) resolution
  scales: Object.freeze([0.85, 0.7, 0.55]), // only if quality alone is not enough
  scaleQuality: 0.9,
  maxAttempts: 8, // hard bound: no loop can run away
});

export const PREP_MESSAGES = Object.freeze({
  failed: "We couldn't prepare this photo. Please try another image.",
  tooLarge: 'That photo is too large. Please use a smaller photo.',
});

// What the file REALLY is, from its first bytes (never the extension or the browser's MIME type).
export function sniffFormat(bytes) {
  const b = bytes;
  if (b.length >= 3 && b[0] === 0xff && b[1] === 0xd8 && b[2] === 0xff) return 'jpeg';
  if (b.length >= 8 && b[0] === 0x89 && b[1] === 0x50 && b[2] === 0x4e && b[3] === 0x47) return 'png';
  if (b.length >= 12 && ascii(b, 0, 4) === 'RIFF' && ascii(b, 8, 12) === 'WEBP') return 'webp';
  if (b.length >= 12 && ascii(b, 4, 8) === 'ftyp' && /^(heic|heix|hevc|hevx|mif1|msf1|heim|heis)$/.test(ascii(b, 8, 12))) return 'heic';
  if (b.length >= 6 && /^GIF8[79]a$/.test(ascii(b, 0, 6))) return 'gif';
  if (b.length >= 2 && b[0] === 0x42 && b[1] === 0x4d) return 'bmp';
  return null;
}

function ascii(b, from, to) {
  let s = '';
  for (let i = from; i < to && i < b.length; i += 1) s += String.fromCharCode(b[i]);
  return s;
}

// Pixel dimensions from the file header (JPEG, PNG, WebP), as {width, height}, or null when the header is not in `bytes`.
// This is how a decompression bomb is spotted BEFORE the browser decodes it. Dimensions are as stored (EXIF rotation not applied).
export function readImageSize(bytes) {
  const format = sniffFormat(bytes);
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  if (format === 'png' && bytes.length >= 24) return { width: view.getUint32(16), height: view.getUint32(20) };
  if (format === 'webp') return webpSize(bytes, view);
  if (format !== 'jpeg') return null;
  let i = 2;
  while (i + 9 < bytes.length) {
    if (bytes[i] !== 0xff) return null;
    const marker = bytes[i + 1];
    if (marker === 0xff) { i += 1; continue; }
    if (marker === 0xd8 || (marker >= 0xd0 && marker <= 0xd7) || marker === 0x01) { i += 2; continue; }
    const length = view.getUint16(i + 2);
    if (marker >= 0xc0 && marker <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(marker)) {
      return { height: view.getUint16(i + 5), width: view.getUint16(i + 7) };
    }
    if (length < 2) return null;
    i += 2 + length;
  }
  return null;
}

function webpSize(b, view) {
  const kind = ascii(b, 12, 16);
  if (kind === 'VP8X' && b.length >= 30) {
    return { width: 1 + (b[24] | (b[25] << 8) | (b[26] << 16)), height: 1 + (b[27] | (b[28] << 8) | (b[29] << 16)) };
  }
  if (kind === 'VP8 ' && b.length >= 30) return { width: view.getUint16(26, true) & 0x3fff, height: view.getUint16(28, true) & 0x3fff };
  if (kind === 'VP8L' && b.length >= 25) {
    const bits = view.getUint32(21, true);
    return { width: (bits & 0x3fff) + 1, height: ((bits >> 14) & 0x3fff) + 1 };
  }
  return null;
}

// Why (if at all) this file must be re-encoded. null = upload it exactly as it is (no needless lossy step).
export function optimizationReason({ size, format, width, height }, limits = IMAGE_LIMITS) {
  if (size > limits.preferredBytes) return 'oversize';
  if (format !== 'jpeg' && width * height > limits.maxFullDecodePixels) return 'pixels'; // small file, huge picture: shrink it here
  if (format === 'heic') return 'format'; // the backend cannot read HEIC; a browser that can decode it converts it
  return null;
}

// Ordered encoding attempts for a decoded image of (width x height): quality is reduced first at full (capped) resolution,
// resolution only afterwards, never below minSide, never more than maxAttempts. Every attempt is produced from the ORIGINAL
// decoded pixels, never from an earlier attempt, so quality loss does not compound.
export function buildAttempts(width, height, limits = IMAGE_LIMITS) {
  const long = Math.max(width, height);
  const base = Math.min(1, limits.maxSide / long);
  const dims = (scale) => ({ width: Math.max(1, Math.round(width * scale)), height: Math.max(1, Math.round(height * scale)) });
  const attempts = limits.qualities.map((quality) => ({ scale: base, quality, ...dims(base) }));
  for (const s of limits.scales) {
    const scale = base * s;
    if (long * scale < limits.minSide) break;
    attempts.push({ scale, quality: limits.scaleQuality, ...dims(scale) });
  }
  return attempts.slice(0, limits.maxAttempts);
}

// First attempt (best quality first) that fits the preferred size; otherwise the smallest that still fits the hard cap; else null.
export function chooseAttempt(results, limits = IMAGE_LIMITS) {
  const fits = results.filter((r) => r.bytes <= limits.maxBytes);
  const preferred = fits.find((r) => r.bytes <= limits.preferredBytes);
  if (preferred) return preferred;
  return fits.length ? fits.reduce((a, b) => (b.bytes < a.bytes ? b : a)) : null;
}

export function pixelsOf({ width, height }) {
  return width * height;
}
