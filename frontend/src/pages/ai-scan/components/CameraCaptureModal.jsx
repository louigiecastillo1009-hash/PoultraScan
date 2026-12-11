import { useEffect, useRef, useState } from 'react';
import {
  MdCameraAlt,
  MdClose,
  MdStayCurrentLandscape,
  MdStayCurrentPortrait,
} from 'react-icons/md';

import { Button } from '../../../components/index';
import { validateScanImage } from '../api/scanValidation';
import { useLiveValidation } from '../hooks/useLiveValidation';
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

export default function CameraCaptureModal({ onCapture, onClose, mode = 'multiple' }) {
  const videoRef = useRef(null);
  const streamRef = useRef(null);
  const capturing = useRef(false);
  const [error, setError] = useState(null);
  const [ready, setReady] = useState(false);
  const [capturing_, setCapturing] = useState(false);
  const [captureError, setCaptureError] = useState(null);
  const [orientation, setOrientation] = useState('landscape'); // 'landscape' | 'portrait'

  useEffect(() => {
    let cancelled = false;

    async function startCamera() {
      try {
        if (!navigator.mediaDevices?.getUserMedia) throw new Error('unsupported');
        const stream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: 'environment' },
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
  }, []);

  // Paused while the final frame is being validated so the two requests never compete.
  const live = useLiveValidation({ videoRef, mode, enabled: ready && !error && !capturing_ });
  const guidance = live.guidance; // from stabilised detections, not a single frame

  // Capture is only enabled from a FRESH backend verdict; if validation is
  // unavailable we never fall back to "allow".
  let instruction;
  let canCapture = false;
  if (error) {
    instruction = null;
  } else if (live.state === 'unavailable') {
    instruction = 'Scan checking is unavailable right now. Tap Try again, or upload a photo instead.';
  } else if (!live.result) {
    instruction = 'Checking the view…';
  } else if (live.moving) {
    instruction = 'Hold your camera steady.';
  } else if (!live.fresh) {
    instruction = 'Updating…';
  } else {
    instruction = guidance.message;
    canCapture = guidance.can_capture;
  }
  const calibrationNote = live.result && !live.result.calibration?.available
    ? 'No calibration marker in view: weight will be an unverified legacy estimate.'
    : null;
  const disabled = !ready || Boolean(error) || !canCapture || capturing_;

  const handleSnap = async () => {
    const video = videoRef.current;
    if (!video || capturing.current || disabled) return;
    capturing.current = true; // block rapid repeated submissions
    setCapturing(true);
    setCaptureError(null);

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
          verdict = await validateScanImage({ image: file, mode, timeoutMs: 30000 });
          break;
        } catch (validationError) {
          // The validator handles one frame at a time; a short wait clears a "busy" answer.
          if (attemptNo >= 2 || validationError.status !== 429) throw validationError;
          await new Promise((resolve) => setTimeout(resolve, 800));
        }
      }
      if (!verdict.accepted) {
        setCaptureError(verdict.guidance?.message || 'This photo did not pass validation. Try again.');
        return;
      }
      streamRef.current?.getTracks().forEach((track) => track.stop());
      onCapture(file, verdict);
    } catch (err) {
      setCaptureError(err?.message || 'Could not validate the photo. Please try again.');
    } finally {
      capturing.current = false;
      setCapturing(false);
    }
  };

  const handleClose = () => {
    streamRef.current?.getTracks().forEach((track) => track.stop());
    onClose();
  };

  const toggleOrientation = () => {
    setOrientation((previous) => (previous === 'landscape' ? 'portrait' : 'landscape'));
  };

  const isPortrait = orientation === 'portrait';
  const imageSize = live.result
    ? { width: live.result.image_width, height: live.result.image_height }
    : null;

  return (
    <div className="fixed inset-0 z-[90] flex items-center justify-center bg-ink/85 p-3 backdrop-blur-md sm:p-6">
      <div className="relative flex max-h-full w-full max-w-3xl flex-col overflow-y-auto rounded-[1.75rem] border border-cream/10 bg-[#0B0C04] shadow-modal">
        <header className="flex shrink-0 items-center justify-between gap-3 border-b border-cream/10 px-4 py-3 sm:px-5">
          <button
            type="button"
            onClick={toggleOrientation}
            aria-label="Toggle camera orientation"
            className="inline-flex h-9 items-center gap-1.5 rounded-full border border-cream/15 bg-cream/10 px-3 text-[10.5px] font-semibold text-cream transition-colors hover:bg-cream/15"
          >
            {isPortrait ? (
              <MdStayCurrentLandscape className="text-lg" aria-hidden="true" />
            ) : (
              <MdStayCurrentPortrait className="text-lg" aria-hidden="true" />
            )}
            {isPortrait ? 'Landscape' : 'Portrait'}
          </button>

          <p className="text-[9px] font-bold uppercase tracking-[0.16em] text-cream/50">
            {SCAN_MODES[mode]?.short ?? 'Camera'} · camera capture
          </p>

          <button
            type="button"
            onClick={handleClose}
            aria-label="Close camera"
            className="flex h-9 w-9 items-center justify-center rounded-full border border-cream/15 bg-cream/10 text-cream transition-colors hover:bg-cream/15"
          >
            <MdClose className="text-lg" aria-hidden="true" />
          </button>
        </header>

        <div className="flex items-center justify-center px-4 py-5 sm:px-6">
          <div
            className={`relative flex items-center justify-center overflow-hidden rounded-xl bg-black transition-all duration-300 ease-out ${
              isPortrait
                ? 'aspect-[3/4] h-[52dvh] max-h-[560px] w-auto'
                : 'aspect-video max-h-[58dvh] w-full'
            }`}
          >
            {error ? (
              <p className="px-6 text-center text-[12.5px] text-[#F3B4AE]">{error}</p>
            ) : (
              <video
                ref={videoRef}
                autoPlay
                playsInline
                muted
                className="h-full w-full object-cover"
              />
            )}

            {!error && live.fresh && !live.moving && (
              <CameraDetectionOverlay
                detections={live.stable}
                imageSize={imageSize}
                fit="cover"
              />
            )}

            <span className="pointer-events-none absolute left-3 top-3 z-[6] inline-flex items-center gap-1.5 rounded-full border border-cream/15 bg-ink/45 px-2.5 py-1 text-[9px] font-bold uppercase tracking-[0.14em] text-cream backdrop-blur-sm">
              <span className="h-1.5 w-1.5 rounded-full bg-gold" aria-hidden="true" />
              Live
            </span>

            <div className="pointer-events-none absolute inset-4">
              <span className="absolute left-0 top-0 h-5 w-5 rounded-tl border-l-2 border-t-2 border-gold/85" />
              <span className="absolute right-0 top-0 h-5 w-5 rounded-tr border-r-2 border-t-2 border-gold/85" />
              <span className="absolute bottom-0 left-0 h-5 w-5 rounded-bl border-b-2 border-l-2 border-gold/85" />
              <span className="absolute bottom-0 right-0 h-5 w-5 rounded-br border-b-2 border-r-2 border-gold/85" />
            </div>

            <button
              type="button"
              onClick={handleSnap}
              disabled={disabled}
              aria-label="Capture photo"
              className="absolute bottom-3 left-1/2 z-10 flex h-14 w-14 -translate-x-1/2 items-center justify-center rounded-full border-4 border-cream/80 bg-gold text-ink shadow-lg transition-colors hover:bg-cream disabled:cursor-not-allowed disabled:opacity-50"
            >
              <MdCameraAlt className="text-2xl" aria-hidden="true" />
            </button>
          </div>
        </div>

        <div className="px-4 pb-2 text-center sm:px-6" aria-live="polite">
          {instruction && (
            <p
              className={`inline-block rounded-full px-3 py-1.5 text-[12.5px] font-semibold ${
                canCapture ? 'bg-success text-white' : 'bg-cream/10 text-cream'
              }`}
            >
              {canCapture ? '✓ ' : ''}
              {instruction}
            </p>
          )}
          {live.state === 'unavailable' && !error && (
            <button
              type="button"
              onClick={live.retry}
              className="mt-2 rounded-full border border-cream/30 px-4 py-1.5 text-[12px] font-semibold text-cream"
            >
              Try again
            </button>
          )}
          {calibrationNote && !captureError && (
            <p className="mt-2 text-[11px] text-cream/60">{calibrationNote}</p>
          )}
          {captureError && (
            <p role="alert" className="mt-2 text-[12px] font-medium text-[#F3B4AE]">
              {captureError}
            </p>
          )}
        </div>

        <div className="flex shrink-0 justify-center border-t border-cream/10 px-4 py-4">
          <Button
            type="button"
            onClick={handleSnap}
            disabled={disabled}
            className="h-12 w-full bg-gold text-ink hover:bg-cream sm:w-auto sm:px-10"
          >
            <MdCameraAlt className="text-xl" aria-hidden="true" />
            {capturing_ ? 'Checking…' : 'Take Photo'}
          </Button>
        </div>
      </div>
    </div>
  );
}
