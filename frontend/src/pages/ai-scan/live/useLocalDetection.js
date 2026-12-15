import { useEffect, useState } from 'react';

import { ANALYSIS_WIDTH, measureFrame } from '../../../utils/frameQuality.js';
import { DETECT, ENABLED, LOOP, MAX_GROUP, MODEL, QUALITY, RUNTIME, TRACK } from './liveConfig.js';
import { evaluate } from './guidance.js';
import { createTracker, update } from './tracker.js';
import { letterboxParams } from './yolo.js';

/** Can this browser run the worker + WebAssembly path at all? (Cheap synchronous check, no model download.) */
export function localDetectionSupported() {
  return ENABLED && typeof Worker !== 'undefined' && typeof WebAssembly !== 'undefined' && typeof document !== 'undefined';
}

const IDLE = { status: 'off', provider: null, tracks: [], guidance: null, frame: null, latencyMs: null, receivedAt: 0 };

/**
 * Low-frequency, on-device detection of the live <video>.
 *   status: 'off' | 'loading' | 'ready' | 'unsupported'   ('unsupported' = caller should use its fallback)
 * One inference at a time; frames that arrive while one is running are SKIPPED (never queued). The model input
 * canvas, the tensor and the quality canvas are all created once and reused. Nothing is sent over the network
 * per frame. Everything (worker, canvases, timers) is released when `enabled` turns false or the component unmounts.
 */
export function useLocalDetection({ videoRef, enabled, maxGroup = MAX_GROUP }) {
  const [state, setState] = useState(IDLE);
  const supported = localDetectionSupported();

  useEffect(() => {
    if (!enabled || !supported) {
      setState(IDLE);
      return undefined;
    }
    let disposed = false;
    let timer = null;
    let inFlight = false;
    let seq = 0;
    let interval = LOOP.intervalMs;
    let tracker = createTracker();
    let previousGray = null;
    const size = MODEL.inputSize;

    const model = document.createElement('canvas');           // letterboxed model input, reused for every frame
    model.width = size;
    model.height = size;
    const mctx = model.getContext('2d', { willReadFrequently: true });
    const quality = document.createElement('canvas');         // small canvas for brightness / motion
    const qctx = quality.getContext('2d', { willReadFrequently: true });

    setState({ ...IDLE, status: 'loading' });
    let worker;
    try {
      worker = new Worker(new URL('./detector.worker.js', import.meta.url), { type: 'module' });
    } catch {
      setState({ ...IDLE, status: 'unsupported' });
      return undefined;
    }

    const fail = () => {
      if (disposed) return;
      clearTimeout(timer);
      worker.terminate();
      setState({ ...IDLE, status: 'unsupported' }); // the camera keeps working with its server-check fallback
    };
    const initTimer = setTimeout(fail, RUNTIME.initTimeoutMs);
    let meta = null;

    const schedule = () => {
      if (disposed) return;
      timer = setTimeout(tick, interval);
    };

    function tick() {
      const video = videoRef.current;
      if (disposed) return;
      if (!video || inFlight || document.hidden || video.readyState < 2 || !video.videoWidth) {
        schedule();
        return;
      }
      const srcW = video.videoWidth;
      const srcH = video.videoHeight;
      const lb = letterboxParams(srcW, srcH, size);
      mctx.fillStyle = `rgb(${MODEL.padValue},${MODEL.padValue},${MODEL.padValue})`;
      mctx.fillRect(0, 0, size, size);
      mctx.drawImage(video, lb.padX, lb.padY, lb.newW, lb.newH);
      const rgba = mctx.getImageData(0, 0, size, size).data.buffer;

      quality.width = ANALYSIS_WIDTH;
      quality.height = Math.max(1, Math.round((ANALYSIS_WIDTH * srcH) / srcW));
      qctx.drawImage(video, 0, 0, quality.width, quality.height);
      const measured = measureFrame(qctx.getImageData(0, 0, quality.width, quality.height), previousGray);
      previousGray = measured.gray;
      meta = { srcW, srcH, brightness: measured.brightness, motion: measured.motion };

      inFlight = true;
      seq += 1;
      worker.postMessage({ type: 'detect', id: seq, rgba, lb, srcW, srcH, size, detect: DETECT }, [rgba]);
    }

    worker.onmessage = (event) => {
      const msg = event.data;
      if (disposed) return;
      if (msg.type === 'ready') {
        clearTimeout(initTimer);
        setState((s) => ({ ...s, status: 'ready', provider: msg.provider }));
        schedule();
      } else if (msg.type === 'result' || msg.type === 'skipped') {
        inFlight = false;
        if (msg.type === 'result' && meta) {
          const out = update(tracker, msg.boxes, TRACK);
          tracker = out.state;
          const frame = { width: meta.srcW, height: meta.srcH };
          const guidance = evaluate({ confirmed: out.confirmed, frame, metrics: { brightness: meta.brightness, motion: meta.motion }, maxGroup, quality: QUALITY });
          // A slow device lowers its own rate instead of piling up work.
          interval = Math.min(LOOP.maxIntervalMs, Math.max(LOOP.intervalMs, Math.round(msg.ms * 1.5)));
          setState((s) => ({ ...s, tracks: out.confirmed, guidance, frame, latencyMs: Math.round(msg.ms), receivedAt: Date.now() }));
        }
        schedule();
      } else if (msg.type === 'error') {
        if (msg.id == null) fail();      // init failure: model or runtime could not load
        else { inFlight = false; schedule(); } // a single bad frame is skipped, the loop continues
      }
    };
    worker.onerror = fail;
    worker.postMessage({ type: 'init', model: MODEL, runtime: RUNTIME });

    return () => {
      disposed = true;
      clearTimeout(timer);
      clearTimeout(initTimer);
      try { worker.postMessage({ type: 'dispose' }); } catch { /* worker already gone */ }
      worker.terminate();
      model.width = 0;
      quality.width = 0;
    };
  }, [enabled, supported, videoRef, maxGroup]);

  return supported ? state : { ...IDLE, status: 'unsupported' };
}
