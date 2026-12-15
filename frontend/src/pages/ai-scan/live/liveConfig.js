// Configuration for browser-side live detection. Everything tunable lives here (or in VITE_LIVE_* env vars),
// so guidance wording, thresholds and the model can change without touching logic.
//
// HONESTY NOTE: every number below is an EXPERIMENTAL default. None is a validated physical constant. In
// particular the "size bands" are image-space proxies for the PROPOSED distance targets (1 chicken ~1 m,
// 2-3 chickens ~1.5 m, 4-6 chickens ~2 m); the app never measures or claims a real distance.

const env = import.meta.env ?? {};
const num = (value, fallback) => {
  const n = Number(value);
  return value !== undefined && value !== '' && Number.isFinite(n) ? n : fallback;
};

export const MAX_GROUP = 6;

/** The detector. Swapping in another model (e.g. a future one) means changing this block only. */
export const MODEL = {
  id: 'chicken_counter',
  version: 'yolo-single-class-640',
  url: env.VITE_LIVE_MODEL_URL || '/models/chicken_counter.onnx',
  inputSize: 640,
  padValue: 114,          // grey letterbox padding, same as the backend detector
  outputLayout: 'cx,cy,w,h,score x N', // (1, 5, N)
  classNames: ['chicken'],
};

export const RUNTIME = {
  wasmPath: env.VITE_LIVE_ORT_PATH || '/ort/',
  // WebGPU is optional and OFF by default (it needs a much larger runtime file). WASM is always the fallback.
  tryWebGpu: env.VITE_LIVE_WEBGPU === 'true',
  initTimeoutMs: 30000,
};

export const ENABLED = env.VITE_LIVE_DETECTION !== 'false';

export const DETECT = {
  minConfidence: 0.5,
  nmsIou: 0.5,
  minBoxSideFraction: 0.03,
  minAspect: 0.25,
  maxAspect: 4.0,
  containmentSuppress: 0.85,
  maxDetections: 20,
};

export const LOOP = {
  intervalMs: num(env.VITE_LIVE_INTERVAL_MS, 400), // ~2.5 inferences/s; later frames are SKIPPED while one is running
  maxIntervalMs: 2000,                              // slows itself down when the device is slow
  qualityWidth: 160,                                // downscaled frame used for brightness / motion
};

export const TRACK = {
  iouMin: 0.3,
  centroidMaxDiagFraction: 0.5, // fallback match: centres closer than this x the box diagonal
  confirmHits: 2,               // a chicken counts only after being seen in this many inferences
  maxMisses: 3,                 // ...and is dropped after this many missed inferences
  smoothing: 0.6,               // weight of the newest box when smoothing (1 = no smoothing)
};

export const QUALITY = {
  minBrightness: 55,
  maxBrightness: 215,
  maxFrameMotion: 9,        // mean absolute grey difference between consecutive checks
  maxTrackDrift: 0.04,      // box centre drift per check, as a fraction of the frame diagonal
  maxOverlapIou: 0.2,
  maxOverlapShare: 0.3,     // share of the smaller box covered by another
  edgeMargin: 0.012,        // box this close to the frame edge counts as cut off
  // Long side of the typical box as a share of the frame's SHORT side, by group size (proxy for distance).
  sizeBands: [
    { upTo: 1, min: 0.35, max: 0.9 },
    { upTo: 3, min: 0.22, max: 0.65 },
    { upTo: 6, min: 0.14, max: 0.5 },
  ],
};

export const AUTO_CAPTURE = {
  holdMs: Math.min(2000, Math.max(1000, num(env.VITE_LIVE_HOLD_MS, 1500))), // steady "Ready" window before capture
  rearmAfterMs: 1000,                                                    // scene must stop being ready this long to re-arm
  burstFrames: 3,                                                        // best-of-N local frame choice at capture
  burstIntervalMs: 150,
};

/** Wording shown to the farmer. Codes are stable; text is editable here. */
/** How many consecutive checks must agree before the shown instruction changes (stops text flicker). */
export const MESSAGE_HOLD = 2;

export const GUIDANCE = {
  NO_CHICKEN: { text: 'Point your camera at the chickens', tone: 'neutral' },
  LOW_LIGHT: { text: 'Find better lighting', tone: 'warn' },
  HOLD_STEADY: { text: 'Hold camera steady', tone: 'warn' },
  TOO_MANY: { text: `Scan up to ${MAX_GROUP} chickens at a time.`, tone: 'bad' },
  TOO_MANY_SINGLE: { text: 'Keep only one chicken in the frame', tone: 'bad' },
  MOVE_CLOSER: { text: 'Move closer', tone: 'warn' },
  MOVE_BACK: { text: 'Move back', tone: 'warn' },
  KEEP_SEPARATED: { text: 'Keep chickens separated', tone: 'warn' },
  READY: { text: 'Ready to scan', tone: 'ok' },
};
