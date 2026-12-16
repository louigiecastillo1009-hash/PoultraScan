import assert from 'node:assert/strict';
import { test } from 'node:test';

import { IMAGE_LIMITS, buildAttempts, chooseAttempt, optimizationReason, readImageSize, sniffFormat } from './imagePlan.js';
import { ImagePrepError, getPrepInfo, prepareUpload } from './imagePrep.js';

const MB = 1024 * 1024;

// A header-only JPEG: SOI, a JFIF APP0, an APP1 of `exifLen` bytes (EXIF/thumbnail), then SOF0 with the size.
function jpegHeader(width, height, exifLen = 0) {
  const out = [0xff, 0xd8, 0xff, 0xe0, 0x00, 0x10, 0x4a, 0x46, 0x49, 0x46, 0x00, 1, 1, 0, 0, 1, 0, 1, 0, 0];
  if (exifLen) out.push(0xff, 0xe1, (exifLen + 2) >> 8, (exifLen + 2) & 255, ...new Array(exifLen).fill(0));
  out.push(0xff, 0xc0, 0x00, 0x11, 8, height >> 8, height & 255, width >> 8, width & 255, 3, 1, 0x22, 0, 2, 0x11, 1, 3, 0x11, 1);
  return Uint8Array.from(out);
}

function pngHeader(width, height) {
  const b = new Uint8Array(33);
  b.set([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a, 0, 0, 0, 13, 0x49, 0x48, 0x44, 0x52]);
  new DataView(b.buffer).setUint32(16, width);
  new DataView(b.buffer).setUint32(20, height);
  return b;
}

function fileOf(header, size, name = 'photo.jpg') {
  const body = new Uint8Array(Math.max(size, header.length));
  body.set(header);
  return new File([body], name, { type: 'image/jpeg' });
}

test('format is read from the bytes, not the name or declared type', () => {
  assert.equal(sniffFormat(jpegHeader(10, 10)), 'jpeg');
  assert.equal(sniffFormat(pngHeader(10, 10)), 'png');
  assert.equal(sniffFormat(Uint8Array.from([...'RIFF', 0, 0, 0, 0, ...'WEBP'].map((c) => (typeof c === 'string' ? c.charCodeAt(0) : c)))), 'webp');
  assert.equal(sniffFormat(new TextEncoder().encode('<html>not an image</html>')), null);
  const heic = new Uint8Array(16);
  heic.set([0, 0, 0, 24, ...'ftypheic'.split('').map((c) => c.charCodeAt(0))]);
  assert.equal(sniffFormat(heic), 'heic');
});

test('dimensions come from the header, including past a large EXIF segment', () => {
  assert.deepEqual(readImageSize(jpegHeader(4032, 3024)), { width: 4032, height: 3024 });
  assert.deepEqual(readImageSize(jpegHeader(4000, 3000, 40000)), { width: 4000, height: 3000 });
  assert.deepEqual(readImageSize(pngHeader(30000, 30000)), { width: 30000, height: 30000 });
  assert.equal(readImageSize(Uint8Array.from([0xff, 0xd8, 0xff, 0xe0, 0, 4, 0, 0])), null);
});

test('an acceptable photo is left alone; only oversize or unreadable formats are re-encoded', () => {
  const small = { size: 500 * 1024, format: 'jpeg', width: 2000, height: 1500 };
  assert.equal(optimizationReason(small), null);
  assert.equal(optimizationReason({ ...small, size: 5.9 * MB }), null);
  assert.equal(optimizationReason({ ...small, size: 6.1 * MB }), 'oversize');
  assert.equal(optimizationReason({ ...small, size: 9.9 * MB }), 'oversize');       // never trust "just under 10 MB"
  assert.equal(optimizationReason({ ...small, format: 'heic' }), 'format');
  assert.equal(optimizationReason({ ...small, format: 'png', width: 6000, height: 5000 }), 'pixels');   // 30 MP PNG, tiny file
  assert.equal(optimizationReason({ ...small, format: 'jpeg', width: 8000, height: 6000 }), null);     // JPEG is decoded at reduced scale server-side
});

test('the attempt ladder lowers quality first, then size, in a bounded number of steps, never below the minimum side', () => {
  const a = buildAttempts(4032, 3024);
  assert.ok(a.length <= IMAGE_LIMITS.maxAttempts);
  assert.deepEqual(a.slice(0, 3).map((x) => x.quality), [0.92, 0.9, 0.88]);
  assert.ok(a.every((x) => x.quality >= 0.88));                          // quality never goes below the evaluated floor
  assert.equal(a[0].width, 2560);                                       // capped long side, aspect kept
  assert.equal(a[0].height, Math.round(3024 * (2560 / 4032)));
  assert.ok(a.slice(0, 3).every((x) => x.width === a[0].width));        // quality attempts keep the resolution
  assert.ok(a.slice(3).every((x) => x.width < a[0].width && Math.max(x.width, x.height) >= IMAGE_LIMITS.minSide));
  assert.ok(Math.abs(a[0].width / a[0].height - 4032 / 3024) < 0.01);
  const small = buildAttempts(1000, 800);                               // already below the minimum: quality only, no upscaling
  assert.ok(small.every((x) => x.width === 1000 && x.height === 800) && small.length === 3);
  const portrait = buildAttempts(3024, 4032);
  assert.equal(portrait[0].height, 2560);
});

test('the chosen attempt is the best-quality one that fits, else the smallest under the hard cap, else none', () => {
  const r = (bytes, quality) => ({ bytes, quality });
  assert.equal(chooseAttempt([r(7 * MB, 0.92), r(5 * MB, 0.88), r(4 * MB, 0.84)]).quality, 0.88);
  assert.equal(chooseAttempt([r(9 * MB, 0.92), r(7.5 * MB, 0.88), r(7 * MB, 0.84)]).quality, 0.84);
  assert.equal(chooseAttempt([r(9 * MB, 0.92), r(8.5 * MB, 0.88)]), null);
});

test('a hard cap leaves room for multipart framing below the backend limit', () => {
  assert.ok(IMAGE_LIMITS.maxBytes + 1024 * 1024 <= IMAGE_LIMITS.backendMaxBytes);
  assert.ok(IMAGE_LIMITS.preferredBytes < IMAGE_LIMITS.maxBytes);
  assert.equal(IMAGE_LIMITS.backendMaxBytes, 10 * MB);
});

// ---- orchestration (Node has no image decoder, which makes the failure paths testable here; real encoding is browser-tested) ----
test('an ordinary photo is returned as the very same file, untouched', async () => {
  const file = fileOf(jpegHeader(3000, 2000), 500 * 1024);
  assert.equal(await prepareUpload(file), file);
  assert.equal(getPrepInfo(file).optimized, false);
});

test('a non-image is refused with a plain message that exposes nothing technical', async () => {
  const file = new File([new TextEncoder().encode('MZ definitely not a photo')], 'virus.jpg', { type: 'image/jpeg' });
  await assert.rejects(prepareUpload(file), (e) => e instanceof ImagePrepError && /couldn't prepare this photo/i.test(e.message) && !/jpeg|mime|exception|decode/i.test(e.message));
});

test('absurd decoded dimensions are refused before anything is decoded, however small the file is', async () => {
  const file = new File([pngHeader(30000, 30000)], 'bomb.png', { type: 'image/png' });
  await assert.rejects(prepareUpload(file), (e) => e.code === 'dimensions' && /too large/i.test(e.message));
});

test('an empty file is refused', async () => {
  await assert.rejects(prepareUpload(new File([], 'x.jpg')), (e) => e.code === 'empty');
});

test('an oversized photo the browser cannot re-encode is never uploaded if it exceeds the hard cap, and passes only within it', async () => {
  const tooBig = fileOf(jpegHeader(4000, 3000), 9 * MB);
  await assert.rejects(prepareUpload(tooBig), (e) => e.code === 'optimize_failed');
  const fits = fileOf(jpegHeader(4000, 3000), 7 * MB);                 // between preferred and the hard cap: still within the limit
  assert.equal(await prepareUpload(fits), fits);
  assert.equal(getPrepInfo(fits).reason, 'passthrough_after_failure');
});

test('HEIC that the browser cannot decode is reported, not uploaded to a server that cannot read it', async () => {
  const header = new Uint8Array(32);
  header.set([0, 0, 0, 24, ...'ftypheic'.split('').map((c) => c.charCodeAt(0))]);
  await assert.rejects(prepareUpload(new File([header], 'IMG_1.HEIC')), (e) => e.code === 'optimize_failed');
});

test('the same file is prepared once: concurrent calls share one job', async () => {
  const file = fileOf(jpegHeader(3000, 2000), 100 * 1024);
  const [a, b] = await Promise.all([prepareUpload(file), prepareUpload(file)]);
  assert.equal(a, b);
});

test('a caller that has already aborted never starts work, and aborting stops waiting without poisoning the cache', async () => {
  const file = fileOf(jpegHeader(3000, 2000), 100 * 1024);
  const early = new AbortController();
  early.abort();
  await assert.rejects(prepareUpload(file, { signal: early.signal }), { name: 'AbortError' });
  assert.equal(await prepareUpload(file), file);                       // a later call still works
});
