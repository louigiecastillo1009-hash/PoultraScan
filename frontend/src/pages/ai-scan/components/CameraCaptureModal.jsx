import { useEffect, useMemo, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import {
  MdCameraAlt,
  MdCameraswitch,
  MdClose,
  MdCropFree,
  MdFitScreen,
  MdFullscreen,
  MdFullscreenExit,
  MdUpload,
} from 'react-icons/md';

import { validateScanImage } from '../api/scanValidation';
import { useFullscreen } from '../hooks/useFullscreen';
import { useLiveValidation } from '../hooks/useLiveValidation';
import { useVerificationView } from '../hooks/useVerificationView';
import { PHASE, present, TONE } from '../utils/verificationMachine';
import { defaultFill } from '../utils/cropInfo';
import { acquireScrollLock } from '../../../utils/scrollLock';
import { SCAN_MODES } from '../utils/scanStatus';
import CameraDetectionOverlay from './CameraDetectionOverlay';
import { ANALYSIS_WIDTH, captureBestFrame } from '../../../utils/frameQuality.js';
import { AUTO_CAPTURE, MAX_GROUP, SINGLE_VERIFY_LIMIT, VERIFY_LIMIT } from '../live/liveConfig.js';
import { createAutoCapture, step as autoStep } from '../live/autoCapture.js';
import { createShown, smooth } from '../live/guidance.js';
import { useLocalDetection } from '../live/useLocalDetection.js';

function cameraErrorMessage(err) {
  if (!navigator.mediaDevices?.getUserMedia) {
    return 'This device or browser does not support camera access. Upload a photo instead.';
  }
  if (err?.name === 'NotAllowedError' || err?.name === 'SecurityError') {
    return 'Camera permission was denied. Allow camera access in your browser settings, or upload a photo instead.';
  }
  if (err?.name === 'NotFoundError' || err?.name === 'OverconstrainedError') {
    return 'No usable camera was found on this device. Upload a photo instead.';
  }
  return "Couldn't open the camera. Try again or upload a photo.";
}

const START_TIMEOUT_MS = 12000;

// Resolves only when the <video> really has frames (valid size, enough data, playing).
// A granted permission or a returned stream is NOT proof of a picture (installed PWAs can stay black).
function waitForFrames(video, isCancelled) {
  return new Promise((resolve, reject) => {
    let finished = false;
    let timer = null;
    let poll = null;
    const events = ['loadeddata', 'playing', 'resize'];
    const finish = (err) => {
      if (finished) return;
      finished = true;
      clearTimeout(timer);
      clearInterval(poll);
      events.forEach((name) => video.removeEventListener(name, check));
      if (err) reject(err); else resolve();
    };
    function check() {
      if (isCancelled()) return finish(new Error('cancelled'));
      if (video.videoWidth > 0 && video.videoHeight > 0 && video.readyState >= 2 && !video.paused) finish();
    }
    timer = setTimeout(() => finish(Object.assign(new Error('no frames'), { name: 'StartTimeout' })), START_TIMEOUT_MS);
    poll = setInterval(check, 250);
    events.forEach((name) => video.addEventListener(name, check));
    video.play().catch((err) => finish(err));
    check();
  });
}

// Preferred constraints first, then simpler ones the device is more likely to support.
function constraintLadder(facing) {
  return [
    { video: { facingMode: { ideal: facing }, width: { ideal: 1920 }, height: { ideal: 1080 } }, audio: false },
    { video: { facingMode: { ideal: facing } }, audio: false },
    { video: true, audio: false },
  ];
}

const TONE_STYLE = {
  [TONE.NEUTRAL]: { corner: 'border-cream/80', pill: 'bg-ink/70 text-cream', glyph: '' },
  [TONE.WARN]: { corner: 'border-[#E8B93C]', pill: 'bg-[#E8B93C] text-ink', glyph: '! ' },
  [TONE.OK]: { corner: 'border-[#3FBF6B]', pill: 'bg-success text-white', glyph: '✓ ' },
  [TONE.BAD]: { corner: 'border-[#E5574B]', pill: 'bg-[#C8372D] text-white', glyph: '✕ ' },
};

// Multi-frame capture (best of a short burst). Off unless VITE_MULTI_FRAME_SCAN=true; Photo Upload never uses it.
const MULTI_FRAME_SCAN = import.meta.env.VITE_MULTI_FRAME_SCAN === 'true';
const MULTI_FRAME_COUNT = Math.min(6, Math.max(2, Number(import.meta.env.VITE_MULTI_FRAME_COUNT) || 4));
const MULTI_FRAME_INTERVAL_MS = Math.min(600, Math.max(100, Number(import.meta.env.VITE_MULTI_FRAME_INTERVAL_MS) || 300));

export default function CameraCaptureModal({ onCapture, onClose, onUpload = null, mode = 'multiple' }) {
  const videoRef = useRef(null);
  const streamRef = useRef(null);
  const capturing = useRef(false);
  const [error, setError] = useState(null);
  const [ready, setReady] = useState(false);
  const [attempt, setAttempt] = useState(0); // bump to restart the camera
  const [capturing_, setCapturing] = useState(false);
  const [captureError, setCaptureError] = useState(null);
  const rootRef = useRef(null);
  const stageRef = useRef(null);
  const [facing, setFacing] = useState('environment'); // 'environment' | 'user'
  const [canSwitch, setCanSwitch] = useState(false);
  const [fillPref, setFillPref] = useState(null);       // null = automatic, true = fill, false = fit
  const [stageSize, setStageSize] = useState({ w: 0, h: 0 });
  const [videoSize, setVideoSize] = useState({ w: 0, h: 0 });
  const [portraitViewport, setPortraitViewport] = useState(false);
  const { immersive, toggle: toggleFullscreen } = useFullscreen(rootRef);

  // The page behind the camera must not scroll or show through while it is open.
  useEffect(() => {
    return acquireScrollLock();
  }, []);

  // Cancelling or leaving mid-validation must stop the request and never deliver a late photo.
  const snapAbort = useRef(null);
  useEffect(() => () => snapAbort.current?.abort(), []);

  // Follows the real viewport (rotation, split screen), never forces an orientation.
  useEffect(() => {
    const query = window.matchMedia('(orientation: portrait)');
    const update = () => setPortraitViewport(query.matches);
    update();
    query.addEventListener('change', update);
    return () => query.removeEventListener('change', update);
  }, []);

  useEffect(() => {
    const el = stageRef.current;
    if (!el) return undefined;
    const measure = () => setStageSize({ w: el.clientWidth, h: el.clientHeight });
    measure();
    const observer = new ResizeObserver(measure);
    observer.observe(el);
    return () => observer.disconnect();
  }, []);

  useEffect(() => {
    let cancelled = false;
    let stream = null;
    const videoEl = videoRef.current;
    setReady(false);
    setError(null);

    async function startCamera() {
      try {
        if (!navigator.mediaDevices?.getUserMedia) throw new Error('unsupported');
        let lastError;
        for (const constraints of constraintLadder(facing)) {
          try {
            stream = await navigator.mediaDevices.getUserMedia(constraints);
            break;
          } catch (err) {
            lastError = err;
            // Permission problems will not be fixed by simpler constraints.
            if (err?.name === 'NotAllowedError' || err?.name === 'SecurityError' || err?.name === 'NotFoundError') break;
          }
        }
        if (!stream) throw lastError ?? new Error('no stream');
        if (cancelled) {
          stream.getTracks().forEach((track) => track.stop());
          return;
        }
        streamRef.current = stream;
        const video = videoRef.current;
        if (!video) throw new Error('no video element');
        video.srcObject = stream;
        // If the camera is taken away (another app, system), restart instead of freezing on a still frame.
        stream.getVideoTracks().forEach((track) => {
          track.onended = () => { if (!cancelled) setAttempt((n) => n + 1); };
        });
        await waitForFrames(video, () => cancelled);
        if (cancelled) return;
        setReady(true);
        // Only offer "switch camera" when the device really has more than one.
        navigator.mediaDevices.enumerateDevices?.().then((devices) => {
          if (!cancelled) setCanSwitch(devices.filter((d) => d.kind === 'videoinput').length > 1);
        }).catch(() => {});
      } catch (err) {
        if (cancelled || err?.message === 'cancelled') return;
        stream?.getTracks().forEach((track) => track.stop());
        streamRef.current = null;
        setError(cameraErrorMessage(err));
      }
    }

    startCamera();

    return () => {
      cancelled = true;
      if (videoEl) videoEl.srcObject = null;
      (streamRef.current ?? stream)?.getTracks().forEach((track) => { track.onended = null; track.stop(); });
      streamRef.current = null;
    };
  }, [facing, attempt]);   // fullscreen/fit changes never restart the camera: only switching cameras does

  // Coming back to the app (PWA backgrounded, screen locked): resume the picture or restart the camera.
  useEffect(() => {
    const onVisible = () => {
      if (document.hidden) return;
      const live = streamRef.current?.getVideoTracks().some((track) => track.readyState === 'live');
      if (!live) setAttempt((n) => n + 1);
      else videoRef.current?.play().catch(() => setAttempt((n) => n + 1));
    };
    document.addEventListener('visibilitychange', onVisible);
    return () => document.removeEventListener('visibilitychange', onVisible);
  }, []);

  // Native size of the video frame (also changes when the device rotates).
  useEffect(() => {
    const video = videoRef.current;
    if (!video) return undefined;
    const read = () => setVideoSize({ w: video.videoWidth, h: video.videoHeight });
    read();
    video.addEventListener('loadedmetadata', read);
    video.addEventListener('resize', read);
    return () => {
      video.removeEventListener('loadedmetadata', read);
      video.removeEventListener('resize', read);
    };
  }, [ready, facing]);

  // Primary path: on-device detection (Web Worker + onnxruntime-web). No server call per frame.
  // Fallback: the previous server polling, used ONLY when the device/browser cannot run the local detector.
  const local = useLocalDetection({ videoRef, enabled: ready && !error, maxGroup: mode === 'single' ? 1 : MAX_GROUP });
  const localActive = local.status === 'ready';
  const fallback = local.status === 'unsupported';
  // Paused while the final frame is being validated so the two requests never compete.
  const live = useLiveValidation({ videoRef, mode, enabled: ready && !error && !capturing_ && fallback });
  const guidance = live.guidance; // from stabilised detections, not a single frame

  // Instruction shown for local detection: debounced so the text does not flicker between checks.
  const [shownGuide, setShownGuide] = useState(createShown);
  useEffect(() => {
    if (!localActive || !local.guidance) { setShownGuide(createShown()); return; }
    setShownGuide((s) => smooth(s, local.guidance));
  }, [localActive, local.guidance]);
  const localReady = localActive && shownGuide.shown?.ready === true;

  // Automatic capture: OFF until the person turns it on; fires once after a steady "ready" window.
  const [auto, setAuto] = useState(false);
  const [autoProgress, setAutoProgress] = useState(0);
  const autoState = useRef(createAutoCapture());
  const snapRef = useRef(null);
  useEffect(() => {
    if (!localActive) { autoState.current = createAutoCapture(); setAutoProgress(0); return; }
    const out = autoStep(autoState.current, {
      auto, ready: localReady, count: local.tracks.length, busy: capturing.current || capturing_, now: Date.now(),
    }, AUTO_CAPTURE);
    autoState.current = out.state;
    setAutoProgress(out.progress);
    if (out.fire) snapRef.current?.({ burst: true });
  }, [localActive, localReady, local.receivedAt, local.tracks.length, auto, capturing_]);

  // A rejected capture message stays long enough to read, then clears (server polling clears it on its own).
  useEffect(() => {
    if (!captureError || !localActive) return undefined;
    const timer = setTimeout(() => setCaptureError(null), 4000);
    return () => clearTimeout(timer);
  }, [captureError, localActive]);

  // A rejected capture message clears as soon as a new live check arrives (it must not stay stuck).
  useEffect(() => {
    setCaptureError(null);
  }, [live.receivedAt]);

  // The state machine smooths one live check at a time (no flicker, no blinking capture button).
  // Capture needs a FRESH, stable "ready"; if live checking itself is down the person can still
  // capture, because the final photo is re-checked on its own before it is used.
  const view = useVerificationView({
    guidance, moving: live.moving, receivedAt: live.receivedAt, enabled: ready && !error && !capturing_,
  });
  const localView = localActive && shownGuide.shown
    ? {
      phase: shownGuide.shown.ready ? PHASE.READY : PHASE.POSITIONING,
      tone: shownGuide.shown.tone,
      text: shownGuide.shown.message,
      canCapture: true,
    }
    : null;
  const shown = present(localView ?? view, {
    capturing: capturing_,
    captureError,
    liveDown: fallback && live.state === 'unavailable',
    cameraError: Boolean(error),
  });
  const instruction = shown.text;
  const tone = TONE_STYLE[shown.tone] ?? TONE_STYLE[TONE.NEUTRAL];
  // With local detection the manual button is always the fallback: the final photo is still checked by the server.
  const canCapture = localActive ? shown.canCapture : shown.canCapture && (live.state === 'unavailable' || live.fresh);
  const disabled = !ready || Boolean(error) || !canCapture || capturing_;

  const handleSnap = async ({ burst = false } = {}) => {
    const video = videoRef.current;
    if (!video || capturing.current || disabled) return;
    capturing.current = true; // block rapid repeated submissions
    setCapturing(true);
    setCaptureError(null);
    const controller = new AbortController();
    snapAbort.current = controller;

    try {
      if (!video.videoWidth || !video.videoHeight || video.readyState < 2) throw new Error("Couldn't capture the photo. Please try again.");
      const canvas = document.createElement('canvas');
      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      const ctx = canvas.getContext('2d');
      const encodeFull = () => {
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        return new Promise((resolve) => canvas.toBlob(resolve, 'image/jpeg', 0.92));
      };
      let blob;
      if (MULTI_FRAME_SCAN || burst) {
        // A short, bounded burst: score small frames, keep only the best full-size JPEG, then re-validate it below.
        const small = document.createElement('canvas');
        small.width = ANALYSIS_WIDTH;
        small.height = Math.max(1, Math.round((ANALYSIS_WIDTH * video.videoHeight) / video.videoWidth));
        const sctx = small.getContext('2d', { willReadFrequently: true });
        const burst = await captureBestFrame({
          grab: () => {
            sctx.drawImage(video, 0, 0, small.width, small.height);
            return sctx.getImageData(0, 0, small.width, small.height);
          },
          encode: encodeFull,
          frames: burst ? AUTO_CAPTURE.burstFrames : MULTI_FRAME_COUNT,
          intervalMs: burst ? AUTO_CAPTURE.burstIntervalMs : MULTI_FRAME_INTERVAL_MS,
          signal: controller.signal,
        });
        blob = burst.blob;
        small.width = 0; // release the scoring canvas
      } else {
        blob = await encodeFull();
      }
      if (controller.signal.aborted) return;
      if (!blob) throw new Error("Couldn't capture the photo. Please try again.");
      const file = new File([blob], `capture-${Date.now()}.jpg`, { type: 'image/jpeg' });

      // Re-validate the exact image that will be submitted.
      let verdict;
      for (let attemptNo = 0; ; attemptNo += 1) {
        try {
          verdict = await validateScanImage({ image: file, mode, timeoutMs: 30000, final: true, signal: controller.signal });
          break;
        } catch (validationError) {
          // The validator handles one frame at a time; a short wait clears a "busy" answer.
          if (controller.signal.aborted || attemptNo >= 2 || validationError.status !== 429) throw validationError;
          await new Promise((resolve) => setTimeout(resolve, 800));
        }
      }
      if (controller.signal.aborted) return; // closed while checking: drop the photo
      if (!verdict.accepted) {
        setCaptureError(verdict.guidance?.message || 'Please take a clearer photo.');
        return;
      }
      streamRef.current?.getTracks().forEach((track) => track.stop());
      onCapture(file, verdict);
    } catch (err) {
      if (controller.signal.aborted) return;
      setCaptureError(err?.kind === 'timeout' ? 'The check is taking too long. Please try again.' : err?.message || "Couldn't capture the photo. Please try again.");
    } finally {
      capturing.current = false;
      if (snapAbort.current === controller) snapAbort.current = null;
      if (!controller.signal.aborted) setCapturing(false);
    }
  };

  snapRef.current = handleSnap;

  const handleClose = () => {
    snapAbort.current?.abort();
    streamRef.current?.getTracks().forEach((track) => track.stop());
    onClose();
  };

  const imageSize = live.result
    ? { width: live.result.image_width, height: live.result.image_height }
    : null;
  // "Fill" crops the picture to fill the screen; "fit" shows the whole frame. The captured and
  // validated image is always the FULL frame either way: this only changes what the user sees.
  const srcW = videoSize.w || imageSize?.width || 0;
  const srcH = videoSize.h || imageSize?.height || 0;
  const fill = fillPref ?? defaultFill(stageSize.w, stageSize.h, srcW, srcH);
  const mirrored = facing === 'user';
  const localDetections = useMemo(
    () => local.tracks.map((t) => ({
      detection_id: t.label,
      box_norm: { x: t.box.nx1, y: t.box.ny1, width: t.box.nx2 - t.box.nx1, height: t.box.ny2 - t.box.ny1 },
      // A live box is a CANDIDATE, never "ready" or "detected": only an individual problem is shown on it.
      validation_status: ({ cut: 'PARTIALLY_VISIBLE', crowded: 'CROWDED' })[local.guidance?.boxProblems?.[t.label]] ?? 'PROVISIONAL',
      valid: false,
    })),
    [local.tracks, local.guidance]
  );
  const overlayOn = localActive ? Boolean(local.frame) : live.fresh && !live.moving;
  const overlayDetections = localActive ? localDetections : live.stable;
  const overlaySize = localActive ? local.frame : imageSize;
  const detected = localActive ? local.tracks.length : live.fresh && !live.moving ? live.stable.length : 0;
  const showMarker = live.result && !error;
  const markerOk = Boolean(live.result?.calibration?.available);
  const safe = {
    paddingTop: 'max(0.75rem, env(safe-area-inset-top))',
    paddingLeft: 'max(0.75rem, env(safe-area-inset-left))',
    paddingRight: 'max(0.75rem, env(safe-area-inset-right))',
  };
  const iconButton =
    'pointer-events-auto flex h-10 w-10 items-center justify-center rounded-full border border-cream/20 bg-ink/55 text-cream backdrop-blur-sm transition-colors hover:bg-ink/75 focus-visible:outline focus-visible:outline-2 focus-visible:outline-gold';
  const chip =
    'inline-flex items-center gap-1.5 rounded-full border border-cream/15 bg-ink/55 px-2.5 py-1 text-[10.5px] font-semibold text-cream backdrop-blur-sm';

  // Portaled to <body>: a transformed page ancestor must never become the 'fixed' containing block.
  return createPortal(
    <div
      ref={rootRef}
      role="dialog"
      aria-modal="true"
      aria-label="Camera"
      className="fixed inset-x-0 top-0 z-[90] bg-black/90 backdrop-blur-sm"
      style={{ height: '100dvh' }}
    >
      {/* Stage: the picture. Edge to edge on phones and in fullscreen; a thin frame on large screens. */}
      <div
        ref={stageRef}
        className={`absolute overflow-hidden bg-black ${
          immersive ? 'inset-0' : 'inset-0 sm:inset-3 sm:rounded-2xl'
        }`}
      >
        {error ? (
          <div className="flex h-full flex-col items-center justify-center gap-3 px-8 text-center">
            <p className="text-[13px] text-[#F3B4AE]">{error}</p>
            <button
              type="button"
              onClick={() => setAttempt((n) => n + 1)}
              className="rounded-full border border-cream/30 bg-ink/60 px-4 py-1.5 text-[12px] font-semibold text-cream"
            >
              Try again
            </button>
          </div>
        ) : (
          <video
            ref={videoRef}
            autoPlay
            playsInline
            muted
            className={`absolute inset-0 h-full w-full ${fill ? 'object-cover' : 'object-contain'} ${
              mirrored ? '-scale-x-100' : ''
            }`}
          />
        )}

        {!error && overlayOn && (
          <CameraDetectionOverlay
            detections={overlayDetections}
            imageSize={overlaySize}
            fit={fill ? 'cover' : 'contain'}
            mirrored={mirrored}
            showCounts={false}
            live
          />
        )}

        {!error && (
          <div className="pointer-events-none absolute inset-4" aria-hidden="true">
            {['left-0 top-0 rounded-tl border-l-[3px] border-t-[3px]', 'right-0 top-0 rounded-tr border-r-[3px] border-t-[3px]',
              'bottom-0 left-0 rounded-bl border-b-[3px] border-l-[3px]', 'bottom-0 right-0 rounded-br border-b-[3px] border-r-[3px]']
              .map((position) => (
                <span key={position} className={`absolute h-7 w-7 transition-colors duration-300 ${position} ${tone.corner}`} />
              ))}
          </div>
        )}
      </div>

      {/* Top bar: floating, never boxes the picture in. */}
      <div
        className="pointer-events-none absolute inset-x-0 top-0 z-20 flex items-start justify-between gap-2 bg-gradient-to-b from-black/60 to-transparent pb-6"
        style={safe}
      >
        <button type="button" onClick={handleClose} aria-label="Close camera" className={`${iconButton} shrink-0`}>
          <MdClose className="text-xl" aria-hidden="true" />
        </button>

        <div className="flex min-w-0 flex-1 flex-wrap items-center justify-center gap-1.5 pt-1">
          {!error && (live.result || localActive) && (
            <span
              className={`inline-flex items-center gap-1.5 rounded-full border px-3 py-1.5 text-[13px] font-semibold backdrop-blur-sm ${
                detected > MAX_GROUP
                  ? 'border-[#E8B93C] bg-[#E8B93C] text-ink'
                  : 'border-cream/20 bg-ink/65 text-cream'
              }`}
              aria-live="polite"
            >
              {detected > (mode === 'single' ? SINGLE_VERIFY_LIMIT : VERIFY_LIMIT)
                ? 'Scan up to 6 chickens at a time.'
                : `${detected} possible ${detected === 1 ? 'chicken' : 'chickens'}`}
            </span>
          )}
          <span className={`${chip} text-cream/85`}>
            {SCAN_MODES[mode]?.short ?? 'Camera'}
            {SCAN_MODES[mode]?.distance && ` · about ${SCAN_MODES[mode].distance}`}
          </span>
          {showMarker && markerOk && (
            <span className={chip} title="Calibration marker found">
              ✓ Marker
            </span>
          )}
          {!error && portraitViewport && mode === 'multiple' && ready && detected === 0 && (
            <span className={`${chip} text-cream/75`}>Rotate for a wider view</span>
          )}
        </div>

        <div className="flex shrink-0 items-center gap-1.5">
          {!error && (
            <button
              type="button"
              onClick={() => setFillPref(!fill)}
              aria-label={fill ? 'Show the whole frame' : 'Fill the screen'}
              aria-pressed={!fill}
              title={fill ? 'Show the whole frame (nothing hidden)' : 'Fill the screen (edges may be hidden)'}
              className={iconButton}
            >
              {fill ? (
                <MdFitScreen className="text-xl" aria-hidden="true" />
              ) : (
                <MdCropFree className="text-xl" aria-hidden="true" />
              )}
            </button>
          )}
          {canSwitch && !error && (
            <button
              type="button"
              onClick={() => setFacing((f) => (f === 'environment' ? 'user' : 'environment'))}
              aria-label="Switch camera"
              className={iconButton}
            >
              <MdCameraswitch className="text-xl" aria-hidden="true" />
            </button>
          )}
          <button
            type="button"
            onClick={toggleFullscreen}
            aria-label={immersive ? 'Exit full screen' : 'Full screen'}
            aria-pressed={immersive}
            className={iconButton}
          >
            {immersive ? (
              <MdFullscreenExit className="text-xl" aria-hidden="true" />
            ) : (
              <MdFullscreen className="text-xl" aria-hidden="true" />
            )}
          </button>
        </div>
      </div>

      {/* Bottom: one compact instruction and the capture button. */}
      <div
        className={`pointer-events-none absolute inset-x-0 bottom-0 z-20 flex flex-col items-center gap-2 bg-gradient-to-t from-black/70 to-transparent px-3 pt-8 [@media(max-height:480px)]:pr-28`}
        style={{
          paddingBottom: 'max(1rem, env(safe-area-inset-bottom))',
          paddingLeft: 'max(0.75rem, env(safe-area-inset-left))',
        }}
        aria-live="polite"
      >
        {instruction && (
          <p
            role={shown.phase === PHASE.FAILED && shown.tone === TONE.BAD ? 'alert' : undefined}
            className={`max-w-[min(92vw,30rem)] rounded-full px-3.5 py-1.5 text-center text-[12.5px] font-semibold backdrop-blur-sm transition-colors duration-300 ${tone.pill}`}
          >
            {shown.phase === PHASE.PROCESSING ? '' : tone.glyph}{instruction}
          </p>
        )}
        {auto && autoProgress > 0 && !capturing_ && (
          <div className="h-1 w-40 overflow-hidden rounded-full bg-cream/25" role="progressbar" aria-label="Capturing soon"
            aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.round(autoProgress * 100)}>
            <div className="h-full bg-gold transition-[width] duration-300" style={{ width: `${autoProgress * 100}%` }} />
          </div>
        )}
        {fallback && live.state === 'unavailable' && !error && (
          <button
            type="button"
            onClick={live.retry}
            className="pointer-events-auto rounded-full border border-cream/30 bg-ink/60 px-4 py-1.5 text-[12px] font-semibold text-cream"
          >
            Try again
          </button>
        )}
        <div className="pointer-events-auto flex w-full max-w-md items-center justify-between gap-3">
          {onUpload ? (
            <button
              type="button"
              onClick={onUpload}
              className="flex h-11 min-w-[7.5rem] items-center justify-center gap-1.5 rounded-full border border-cream/30 bg-ink/60 px-4 text-[12.5px] font-semibold text-cream backdrop-blur-sm focus-visible:outline focus-visible:outline-2 focus-visible:outline-gold"
            >
              <MdUpload className="text-lg" aria-hidden="true" />
              Upload photo
            </button>
          ) : <span className="min-w-[7.5rem]" />}
        <button
          type="button"
          onClick={() => handleSnap()}
          disabled={disabled}
          aria-label="Capture photo"
          aria-busy={capturing_}
          className={`pointer-events-auto flex h-[4.5rem] w-[4.5rem] shrink-0 items-center justify-center rounded-full border-4 border-cream bg-gold text-ink shadow-lg transition-colors hover:bg-cream focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-cream disabled:cursor-not-allowed disabled:opacity-45 [@media(max-height:480px)]:fixed [@media(max-height:480px)]:right-5 [@media(max-height:480px)]:top-1/2 [@media(max-height:480px)]:-translate-y-1/2`}
          style={{ marginRight: 'env(safe-area-inset-right)' }}
        >
          <MdCameraAlt className="text-3xl" aria-hidden="true" />
        </button>
          {localActive ? (
            <button
              type="button"
              onClick={() => setAuto((on) => !on)}
              aria-pressed={auto}
              disabled={capturing_}
              title="Capture automatically when the chickens are ready and steady"
              className={`flex h-11 min-w-[7.5rem] items-center justify-center rounded-full border px-4 text-[12.5px] font-semibold backdrop-blur-sm focus-visible:outline focus-visible:outline-2 focus-visible:outline-gold ${
                auto ? 'border-gold bg-gold text-ink' : 'border-cream/30 bg-ink/60 text-cream'
              }`}
            >
              {auto ? 'Auto: on' : 'Auto capture'}
            </button>
          ) : (
            <span className="min-w-[7.5rem]" aria-hidden="true" />
          )}
        </div>
      </div>
    </div>,
    document.body
  );
}
