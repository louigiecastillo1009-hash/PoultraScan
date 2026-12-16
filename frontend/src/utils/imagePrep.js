// Prepares a photo for upload: validates what the file really is, leaves acceptable photos untouched, and automatically re-encodes
// oversized or unsupported-format photos (in a Web Worker where supported) so people never have to resize anything by hand.
//
//   prepareUpload(file, { signal, onOptimizing }) -> Promise<File>
//
// * The same File is prepared once: concurrent and repeated callers share one job (no duplicate work, no duplicate uploads).
// * A job is cancelled when every caller that waits for it has aborted (page left, another photo chosen).
// * The decoded image is never kept; the optimized File replaces the original only for the upload.
import { IMAGE_LIMITS, PREP_MESSAGES, optimizationReason, pixelsOf, readImageSize, sniffFormat } from './imagePlan.js';
import { optimize } from './imageCodec.js';

const HEADER_STEPS = [256 * 1024, 2 * 1024 * 1024];
const BACKEND_FORMATS = ['jpeg', 'png', 'webp'];
const jobs = new WeakMap(); // File -> { promise, waiters, controller }
const infos = new WeakMap(); // prepared File -> what was done (for tests and diagnostics; never shown to people)

export class ImagePrepError extends Error {
  constructor(message, code) {
    super(message);
    this.name = 'ImagePrepError';
    this.code = code;
    this.userMessage = message;
  }
}

export function getPrepInfo(file) {
  return infos.get(file) || null;
}

const abortError = () => Object.assign(new Error('aborted'), { name: 'AbortError' });

async function inspect(file) {
  let bytes = new Uint8Array(await file.slice(0, HEADER_STEPS[0]).arrayBuffer());
  const format = sniffFormat(bytes);
  let size = readImageSize(bytes);
  if (!size && format === 'jpeg' && file.size > HEADER_STEPS[0]) {
    bytes = new Uint8Array(await file.slice(0, HEADER_STEPS[1]).arrayBuffer());
    size = readImageSize(bytes);
  }
  return { format, size };
}

function runInWorker(file, limits, job) {
  return new Promise((resolve, reject) => {
    let worker;
    try {
      worker = new Worker(new URL('./imagePrep.worker.js', import.meta.url), { type: 'module' });
    } catch {
      reject(new Error('worker unavailable'));
      return;
    }
    const finish = (fn, value) => {
      job.controller.signal.removeEventListener('abort', onAbort);
      worker.terminate(); // frees the worker's decoded bitmap and canvases
      fn(value);
    };
    const onAbort = () => finish(reject, abortError());
    job.controller.signal.addEventListener('abort', onAbort);
    worker.onmessage = (e) => (e.data.ok ? finish(resolve, e.data.result) : finish(reject, new Error(e.data.message)));
    worker.onerror = () => finish(reject, new Error('worker failed'));
    worker.postMessage({ blob: file, limits });
  });
}

async function encodeOptimized(file, limits, job) {
  if (typeof Worker !== 'undefined' && typeof OffscreenCanvas !== 'undefined') {
    try {
      return { ...(await runInWorker(file, limits, job)), via: 'worker' };
    } catch (error) {
      if (error.name === 'AbortError') throw error;
      // fall through to the main thread: still correct, only less smooth on a slow phone
    }
  }
  return { ...(await optimize(file, limits, { signal: job.controller.signal })), via: 'main' };
}

async function prepare(file, limits, job, onOptimizing) {
  if (!file || typeof file.size !== 'number' || file.size === 0) throw new ImagePrepError(PREP_MESSAGES.failed, 'empty');
  const { format, size } = await inspect(file);
  if (!format) throw new ImagePrepError(PREP_MESSAGES.failed, 'unsupported_format');
  if (size && pixelsOf(size) > limits.maxPixels) throw new ImagePrepError(PREP_MESSAGES.tooLarge, 'dimensions');
  const reason = optimizationReason({ size: file.size, format, ...(size || { width: 0, height: 0 }) }, limits);
  if (!reason) {
    infos.set(file, { optimized: false, reason: null, originalBytes: file.size, bytes: file.size, format });
    return file;
  }
  if (job.controller.signal.aborted) throw abortError();
  onOptimizing?.(reason);
  try {
    const out = await encodeOptimized(file, limits, job);
    const name = (file.name || 'photo').replace(/\.[^.]+$/, '') + '.jpg';
    const prepared = new File([out.blob], name, { type: 'image/jpeg', lastModified: Date.now() });
    infos.set(prepared, {
      optimized: true, reason, originalBytes: file.size, bytes: prepared.size, format,
      originalWidth: out.sourceWidth, originalHeight: out.sourceHeight, width: out.width, height: out.height,
      quality: out.quality, attempts: out.attempts.length, via: out.via,
    });
    return prepared;
  } catch (error) {
    if (error.name === 'AbortError') throw error;
    // The browser could not decode or encode it. A supported format that is already within our own cap can still go as it is;
    // the backend validates it independently. Anything else is reported plainly.
    if (reason === 'oversize' && BACKEND_FORMATS.includes(format) && file.size <= limits.maxBytes) {
      infos.set(file, { optimized: false, reason: 'passthrough_after_failure', originalBytes: file.size, bytes: file.size, format });
      return file;
    }
    throw new ImagePrepError(PREP_MESSAGES.failed, 'optimize_failed');
  }
}

export function prepareUpload(file, { signal, onOptimizing, limits = IMAGE_LIMITS } = {}) {
  if (signal?.aborted) return Promise.reject(abortError());
  let job = jobs.get(file);
  if (!job) {
    job = { controller: new AbortController(), waiters: 0, promise: null };
    job.promise = prepare(file, limits, job, onOptimizing).catch((error) => {
      jobs.delete(file); // a failed or cancelled job is never cached: the next try starts fresh
      throw error;
    });
    jobs.set(file, job);
  }
  job.waiters += 1;
  return new Promise((resolve, reject) => {
    let done = false;
    const release = () => {
      if (done) return;
      done = true;
      signal?.removeEventListener('abort', onAbort);
      job.waiters -= 1;
    };
    const onAbort = () => {
      release();
      if (job.waiters <= 0) job.controller.abort(); // nobody is waiting any more: stop the work
      reject(abortError());
    };
    signal?.addEventListener('abort', onAbort);
    job.promise.then(
      (value) => { release(); if (!signal?.aborted) resolve(value); },
      (error) => { release(); reject(error); },
    );
  });
}
