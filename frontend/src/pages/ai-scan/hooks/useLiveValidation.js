import { useCallback, useEffect, useState } from 'react';

import { validateScanImage } from '../api/scanValidation';
import { createState, deriveGuidance, stabilize } from '../utils/detectionStabilizer';

const FRAME_WIDTH = 640; // enough for detection; keeps uploads small
const INTERVAL_MS = 1500; // throttle: ~0.7 frames/s, never overlapping
const FRESH_MS = 4000; // a result older than this cannot enable capture
const MAX_FAILURES = 3; // then polling STOPS until the user presses retry
const FRAME_TIMEOUT_MS = 10000;
const MAX_BACKOFF_MS = 12000;
const MOTION_THRESHOLD = 14; // mean gray diff (0-255) between frames; experimental
const SAMPLE_W = 32;
const SAMPLE_H = 24;

function frameToBlob(video, canvas) {
  const scale = Math.min(1, FRAME_WIDTH / video.videoWidth);
  canvas.width = Math.round(video.videoWidth * scale);
  canvas.height = Math.round(video.videoHeight * scale);
  canvas.getContext('2d').drawImage(video, 0, 0, canvas.width, canvas.height);
  return new Promise((resolve) => canvas.toBlob(resolve, 'image/jpeg', 0.7));
}

function sampleGray(video, canvas) {
  canvas.width = SAMPLE_W;
  canvas.height = SAMPLE_H;
  const ctx = canvas.getContext('2d', { willReadFrequently: true });
  ctx.drawImage(video, 0, 0, SAMPLE_W, SAMPLE_H);
  const { data } = ctx.getImageData(0, 0, SAMPLE_W, SAMPLE_H);
  const gray = new Uint8Array(SAMPLE_W * SAMPLE_H);
  for (let i = 0; i < gray.length; i += 1) {
    gray[i] = (data[i * 4] + data[i * 4 + 1] + data[i * 4 + 2]) / 3;
  }
  return gray;
}

/**
 * Samples the live <video> at a low rate, asks the backend to validate each
 * frame (one request in flight, aborted on mode change/unmount), and exposes
 * the latest result. State: 'starting' | 'checking' | 'ok' | 'unavailable'.
 *
 * `stable` / `guidance` come from temporal stabilisation: a chicken counts (and can block capture)
 * only after it has been seen in consecutive frames, so one noisy frame cannot flip 1 -> 2 chickens
 * or make boxes flicker. `result` is still the raw latest verdict.
 */
export function useLiveValidation({ videoRef, mode, enabled }) {
  const [result, setResult] = useState(null);
  const [stableInfo, setStableInfo] = useState({ stable: [], pending: 0 });
  const [state, setState] = useState('starting');
  const [moving, setMoving] = useState(false);
  const [receivedAt, setReceivedAt] = useState(0);
  const [now, setNow] = useState(() => Date.now());
  const [attempt, setAttempt] = useState(0);
  const retry = useCallback(() => setAttempt((n) => n + 1), []);

  // Re-render once a second so a stale result stops enabling capture.
  useEffect(() => {
    if (!enabled) return undefined;
    const id = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(id);
  }, [enabled]);

  useEffect(() => {
    setResult(null);
    setStableInfo({ stable: [], pending: 0 });
    setState('starting');
    setMoving(false);
    if (!enabled) return undefined;

    let tracking = createState(); // reset with every mode change / restart
    let stopped = false;
    let timer = null;
    let failures = 0;
    let previous = null;
    const controller = new AbortController();
    const frameCanvas = document.createElement('canvas');
    const sampleCanvas = document.createElement('canvas');

    const tick = async () => {
      const video = videoRef.current;
      const ready = video && video.videoWidth > 0 && !video.paused && !document.hidden;
      let delay = INTERVAL_MS;
      if (ready) {
        try {
          const gray = sampleGray(video, sampleCanvas);
          if (previous) {
            let diff = 0;
            for (let i = 0; i < gray.length; i += 1) diff += Math.abs(gray[i] - previous[i]);
            if (!stopped) setMoving(diff / gray.length > MOTION_THRESHOLD);
          }
          previous = gray;

          setState((s) => (s === 'ok' ? s : 'checking'));
          const blob = await frameToBlob(video, frameCanvas);
          if (blob && !stopped) {
            const data = await validateScanImage({
              image: new File([blob], 'frame.jpg', { type: 'image/jpeg' }),
              mode,
              signal: controller.signal,
              timeoutMs: FRAME_TIMEOUT_MS,
            });
            if (stopped) return;
            failures = 0;
            const tracked = stabilize(tracking, data.detections);
            tracking = tracked.state;
            setStableInfo({ stable: tracked.stable, pending: tracked.pending });
            setResult(data);
            setReceivedAt(Date.now());
            setState('ok');
          }
        } catch (error) {
          if (stopped || error?.name === 'AbortError') return;
          if (error?.status === 429) {
            delay = INTERVAL_MS * 2; // back off, not a failure
          } else {
            failures += 1;
            if (failures >= MAX_FAILURES) {
              setState('unavailable');
              return; // no unlimited automatic retries: the user decides
            }
            delay = Math.min(INTERVAL_MS * 2 ** failures, MAX_BACKOFF_MS);
          }
        }
      }
      if (!stopped) timer = setTimeout(tick, delay);
    };

    timer = setTimeout(tick, 400);
    return () => {
      stopped = true;
      clearTimeout(timer);
      controller.abort();
    };
  }, [videoRef, mode, enabled, attempt]);

  const fresh = result != null && now - receivedAt < FRESH_MS;
  const guidance = result ? deriveGuidance(mode, result, stableInfo.stable, stableInfo.pending) : null;
  return { result, state, moving, fresh, receivedAt, retry, stable: stableInfo.stable, guidance };
}
