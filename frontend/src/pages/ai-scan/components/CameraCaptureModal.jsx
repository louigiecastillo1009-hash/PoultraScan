import { useEffect, useRef, useState } from 'react';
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
  return 'Could not start the camera. Close other apps using it, or upload a photo instead.';
}

const TONE_STYLE = {
  [TONE.NEUTRAL]: { corner: 'border-cream/80', pill: 'bg-ink/70 text-cream', glyph: '' },
  [TONE.WARN]: { corner: 'border-[#E8B93C]', pill: 'bg-[#E8B93C] text-ink', glyph: '! ' },
  [TONE.OK]: { corner: 'border-[#3FBF6B]', pill: 'bg-success text-white', glyph: '✓ ' },
  [TONE.BAD]: { corner: 'border-[#E5574B]', pill: 'bg-[#C8372D] text-white', glyph: '✕ ' },
};

export default function CameraCaptureModal({ onCapture, onClose, onUpload = null, mode = 'multiple' }) {
  const videoRef = useRef(null);
  const streamRef = useRef(null);
  const capturing = useRef(false);
  const [error, setError] = useState(null);
  const [ready, setReady] = useState(false);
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
    setReady(false);

    async function startCamera() {
      try {
        if (!navigator.mediaDevices?.getUserMedia) throw new Error('unsupported');
        const stream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: facing },
          audio: false,
        });
        if (cancelled) {
          stream.getTracks().forEach((track) => track.stop());
          return;
        }
        streamRef.current = stream;
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
          setReady(true);
        }
        // Only offer "switch camera" when the device really has more than one.
        navigator.mediaDevices.enumerateDevices?.().then((devices) => {
          if (!cancelled) setCanSwitch(devices.filter((d) => d.kind === 'videoinput').length > 1);
        }).catch(() => {});
      } catch (err) {
        if (!cancelled) setError(cameraErrorMessage(err));
      }
    }

    startCamera();

    return () => {
      cancelled = true;
      streamRef.current?.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
    };
  }, [facing]);   // fullscreen/fit changes never restart the camera: only switching cameras does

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

  // Paused while the final frame is being validated so the two requests never compete.
  const live = useLiveValidation({ videoRef, mode, enabled: ready && !error && !capturing_ });
  const guidance = live.guidance; // from stabilised detections, not a single frame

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
  const shown = present(view, {
    capturing: capturing_,
    captureError,
    liveDown: live.state === 'unavailable',
    cameraError: Boolean(error),
  });
  const instruction = shown.text;
  const tone = TONE_STYLE[shown.tone] ?? TONE_STYLE[TONE.NEUTRAL];
  const canCapture = shown.canCapture && (live.state === 'unavailable' || live.fresh);
  const disabled = !ready || Boolean(error) || !canCapture || capturing_;

  const handleSnap = async () => {
    const video = videoRef.current;
    if (!video || capturing.current || disabled) return;
    capturing.current = true; // block rapid repeated submissions
    setCapturing(true);
    setCaptureError(null);
    const controller = new AbortController();
    snapAbort.current = controller;

    try {
      const canvas = document.createElement('canvas');
      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      canvas.getContext('2d').drawImage(video, 0, 0, canvas.width, canvas.height);
      const blob = await new Promise((resolve) => canvas.toBlob(resolve, 'image/jpeg', 0.92));
      if (!blob) throw new Error('Could not read the camera image.');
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
  const detected = live.fresh && !live.moving ? live.stable.length : 0;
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

  return (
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
          <p className="flex h-full items-center justify-center px-8 text-center text-[13px] text-[#F3B4AE]">
            {error}
          </p>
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

        {!error && live.fresh && !live.moving && (
          <CameraDetectionOverlay
            detections={live.stable}
            imageSize={imageSize}
            fit={fill ? 'cover' : 'contain'}
            mirrored={mirrored}
            showCounts={false}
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
          <span className={chip}>
            <span className="h-1.5 w-1.5 rounded-full bg-gold" aria-hidden="true" />
            Live{!immersive && ` · ${SCAN_MODES[mode]?.short ?? 'Camera'}`}
          </span>
          {!error && live.result && (
            <span className={chip} aria-live="polite">
              {detected} {detected === 1 ? 'chicken' : 'chickens'}
            </span>
          )}
          {showMarker && (
            <span
              className={`${chip} ${markerOk ? '' : 'text-cream/75'}`}
              title={markerOk ? 'Calibration marker found' : 'Without the marker, weight is an unverified legacy estimate'}
            >
              {markerOk ? '✓ Marker' : 'Marker not found'}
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
        {live.state === 'unavailable' && !error && (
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
          onClick={handleSnap}
          disabled={disabled}
          aria-label="Capture photo"
          aria-busy={capturing_}
          className={`pointer-events-auto flex h-[4.5rem] w-[4.5rem] shrink-0 items-center justify-center rounded-full border-4 border-cream bg-gold text-ink shadow-lg transition-colors hover:bg-cream focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-cream disabled:cursor-not-allowed disabled:opacity-45 [@media(max-height:480px)]:fixed [@media(max-height:480px)]:right-5 [@media(max-height:480px)]:top-1/2 [@media(max-height:480px)]:-translate-y-1/2`}
          style={{ marginRight: 'env(safe-area-inset-right)' }}
        >
          <MdCameraAlt className="text-3xl" aria-hidden="true" />
        </button>
          <span className="min-w-[7.5rem]" aria-hidden="true" />
        </div>
      </div>
    </div>
  );
}
