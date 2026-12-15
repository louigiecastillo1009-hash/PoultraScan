// Copies the files browser-side live detection needs into public/ (git-ignored, regenerated on dev/build):
//   * onnxruntime-web WASM runtime  -> public/ort/
//   * a COPY of the existing detector -> public/models/chicken_counter.onnx   (the original is never modified)
// If the model is missing the app still works: live detection reports "unsupported" and the camera falls back to
// the previous backend-polling guidance. Set LIVE_MODEL_SOURCE to copy a different file.
import { copyFileSync, existsSync, mkdirSync, readdirSync, statSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const ortDist = join(root, 'node_modules', 'onnxruntime-web', 'dist');
const ortOut = join(root, 'public', 'ort');
const modelSource = process.env.LIVE_MODEL_SOURCE || resolve(root, '..', 'backend', 'models', 'chicken_counter.onnx');
const modelOut = join(root, 'public', 'models', 'chicken_counter.onnx');
const withGpu = process.env.VITE_LIVE_WEBGPU === 'true';

function copy(from, to) {
  mkdirSync(dirname(to), { recursive: true });
  if (existsSync(to) && statSync(to).size === statSync(from).size) return false;
  copyFileSync(from, to);
  return true;
}

if (existsSync(ortDist)) {
  const wanted = readdirSync(ortDist).filter((f) =>
    f === 'ort-wasm-simd-threaded.wasm' || f === 'ort-wasm-simd-threaded.mjs' ||
    (withGpu && /^ort-wasm-simd-threaded\.jsep\.(wasm|mjs)$/.test(f)));
  const copied = wanted.filter((f) => copy(join(ortDist, f), join(ortOut, f)));
  console.log(`[live-assets] onnxruntime-web runtime: ${wanted.length} file(s), ${copied.length} updated`);
} else {
  console.warn('[live-assets] onnxruntime-web is not installed; run `npm install`. Live detection will be unavailable.');
}

if (existsSync(modelSource)) {
  console.log(`[live-assets] detector model copy: ${copy(modelSource, modelOut) ? 'updated' : 'up to date'}`);
} else {
  console.warn(`[live-assets] ${modelSource} not found; live detection will fall back to server checks.`);
}
