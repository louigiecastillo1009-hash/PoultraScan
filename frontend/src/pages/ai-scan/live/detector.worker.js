// Web Worker: runs the YOLO model with onnxruntime-web OFF the main thread so the camera preview stays smooth.
//
// Protocol (all messages are plain objects):
//   main -> worker  {type:'init', model, runtime}                    -> {type:'ready', provider} | {type:'error', reason}
//   main -> worker  {type:'detect', id, rgba, lb, srcW, srcH, detect} -> {type:'result', id, boxes, ms} | {type:'error', id, reason}
// `rgba` is an already-letterboxed size x size RGBA frame (transferred, not copied). The input tensor and its
// Float32Array are allocated ONCE and rewritten for every frame (no per-frame allocation of the 4.9 MB tensor).
// Inference runs on WebGPU only when asked for AND available; otherwise on WASM. No network call is made per frame.
import { decodeOutput, rgbaToTensor } from './yolo.js';

let ort = null;
let session = null;
let tensor = null;
let input = null;
let inputName = 'images';
let outputName = 'output0';
let busy = false;

async function init({ model, runtime }) {
  const wantGpu = Boolean(runtime.tryWebGpu) && typeof navigator !== 'undefined' && 'gpu' in navigator;
  ort = await import(/* @vite-ignore */ wantGpu ? 'onnxruntime-web/webgpu' : 'onnxruntime-web/wasm');
  ort.env.wasm.wasmPaths = runtime.wasmPath;
  // Threads need cross-origin isolation (SharedArrayBuffer); without it onnxruntime-web safely runs single-threaded.
  ort.env.wasm.numThreads = self.crossOriginIsolated ? Math.max(1, Math.min(4, (navigator.hardwareConcurrency || 2) >> 1)) : 1;

  const response = await fetch(model.url, { cache: 'force-cache' });
  if (!response.ok) throw new Error(`model not available (${response.status})`);
  const bytes = new Uint8Array(await response.arrayBuffer());

  const providers = wantGpu ? ['webgpu', 'wasm'] : ['wasm'];
  session = await ort.InferenceSession.create(bytes, { executionProviders: providers, graphOptimizationLevel: 'all' });
  inputName = session.inputNames[0] ?? inputName;
  outputName = session.outputNames[0] ?? outputName;

  input = new Float32Array(3 * model.inputSize * model.inputSize);
  tensor = new ort.Tensor('float32', input, [1, 3, model.inputSize, model.inputSize]);
  return wantGpu ? 'webgpu-or-wasm' : 'wasm';
}

async function detect({ id, rgba, lb, srcW, srcH, detect: cfg, size }) {
  if (!session) throw new Error('detector not ready');
  rgbaToTensor(new Uint8ClampedArray(rgba), size, input);
  const started = performance.now();
  const outputs = await session.run({ [inputName]: tensor });
  const out = outputs[outputName];
  const count = out.dims[2];
  const boxes = decodeOutput(out.data, count, lb, srcW, srcH, cfg);
  return { id, boxes, ms: performance.now() - started };
}

self.onmessage = async (event) => {
  const msg = event.data;
  try {
    if (msg.type === 'init') {
      const provider = await init(msg);
      self.postMessage({ type: 'ready', provider });
    } else if (msg.type === 'detect') {
      if (busy) { // the caller already skips frames; this is a second line of defence, never a queue
        self.postMessage({ type: 'skipped', id: msg.id });
        return;
      }
      busy = true;
      try {
        self.postMessage({ type: 'result', ...(await detect(msg)) });
      } finally {
        busy = false;
      }
    } else if (msg.type === 'dispose') {
      await session?.release?.();
      session = null;
      tensor = null;
      input = null;
    }
  } catch (err) {
    self.postMessage({ type: 'error', id: msg.id, reason: String(err?.message || err) });
  }
};
