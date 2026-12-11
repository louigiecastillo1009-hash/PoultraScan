import { useEffect, useMemo, useRef, useState } from 'react';
import { MdPhotoCamera, MdUpload } from 'react-icons/md';

import { Button, Notice } from '../../../components/index';
import { validateScanImage } from '../api/scanValidation';
import {
  canStart, confirmSame, currentStep, initialState, retake, setPhoto, STEP_TEXT,
} from '../utils/enhancedSteps';
import CameraCaptureModal from './CameraCaptureModal';

function PhotoSlot({ label, preview, checking, hasPhoto, busy, onRetake, onReplace }) {
  return (
    <div className="flex flex-col gap-2">
      <p className="text-[11px] font-semibold text-ink">{label}</p>
      <div className="relative aspect-video overflow-hidden rounded-xl border border-ink/10 bg-cream-deep/45">
        {preview ? (
          <img src={preview} alt={`${label} preview`} className="h-full w-full object-cover" />
        ) : (
          <span className="flex h-full items-center justify-center text-[11px] text-muted">
            {checking ? 'Checking photo…' : 'Not added yet'}
          </span>
        )}
      </div>
      {hasPhoto && (
        <div className="flex gap-3 text-[11px] font-semibold text-sage-dark">
          <button type="button" disabled={busy} className="underline" onClick={onRetake}>Retake</button>
          <button type="button" disabled={busy} className="underline" onClick={onReplace}>Replace photo</button>
        </div>
      )}
    </div>
  );
}

/**
 * Enhanced Scan: guided side + top photos of ONE chicken. Each photo is checked on its own before it is
 * accepted (camera or upload); the person confirms both show the same chicken before the scan starts.
 * Nothing here talks to the scan API: onStart({ side, top, sameChicken }) does that.
 */
export default function EnhancedScanFlow({ onStart, onCancel, busy = false }) {
  const [photos, setPhotos] = useState(initialState);
  const [cameraFor, setCameraFor] = useState(null);     // 'side' | 'top' | null
  const [checking, setChecking] = useState(null);
  const [message, setMessage] = useState(null);
  const inputRef = useRef(null);
  const targetRef = useRef('side');
  const step = currentStep(photos);

  const previews = useMemo(() => ({
    side: photos.side ? URL.createObjectURL(photos.side) : null,
    top: photos.top ? URL.createObjectURL(photos.top) : null,
  }), [photos.side, photos.top]);
  useEffect(() => () => Object.values(previews).forEach((url) => url && URL.revokeObjectURL(url)), [previews]);

  const accept = (which, file) => {
    setMessage(null);
    setPhotos((state) => setPhoto(state, which, file));
  };

  const chooseFile = (which) => {
    targetRef.current = which;
    inputRef.current?.click();
  };

  const onFile = async (event) => {
    const file = event.target.files?.[0];
    event.target.value = '';
    const which = targetRef.current;
    if (!file) return;
    setMessage(null);
    setChecking(which);
    try {
      const verdict = await validateScanImage({ image: file, mode: 'single', final: true });
      if (!verdict.accepted) {
        setMessage(verdict.guidance?.message || 'Please take a clearer photo.');
        return;
      }
      accept(which, file);
    } catch (error) {
      setMessage(error.message || 'Could not check the photo. Please try again.');
    } finally {
      setChecking(null);
    }
  };

  const text = STEP_TEXT[step];
  const number = step === 'side' ? 1 : 2;

  return (
    <div className="mx-auto w-full max-w-3xl rounded-[1.75rem] border border-ink/10 bg-paper p-4 shadow-card sm:p-5">
      <input
        ref={inputRef}
        type="file"
        accept="image/*"
        onChange={onFile}
        className="sr-only"
        tabIndex={-1}
        aria-label="Choose a photo to upload"
      />

      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="text-[9px] font-bold uppercase tracking-[0.14em] text-olive">Enhanced Scan</p>
          <h2 className="mt-1 text-base font-semibold text-ink">{text.title}</h2>
          <p className="text-[12.5px] text-soft">{text.help}</p>
        </div>
        <div className="flex gap-1" role="img" aria-label={`Photo ${number} of 2`}>
          {['side', 'top'].map((key) => (
            <span
              key={key}
              className={`h-2 w-8 rounded-full ${photos[key] ? 'bg-sage-dark' : step === key ? 'bg-gold' : 'bg-ink/15'}`}
            />
          ))}
        </div>
      </div>

      <div className="mt-4 grid grid-cols-2 gap-3">
        {[['side', 'Side view'], ['top', 'Top view']].map(([which, label]) => (
          <PhotoSlot
            key={which}
            label={label}
            preview={previews[which]}
            checking={checking === which}
            hasPhoto={Boolean(photos[which])}
            busy={busy}
            onRetake={() => { setPhotos((state) => retake(state, which)); setCameraFor(which); }}
            onReplace={() => chooseFile(which)}
          />
        ))}
      </div>

      {message && <Notice tone="error" title="Photo not accepted" className="mt-4">{message}</Notice>}

      {step !== 'review' ? (
        <div className="mt-5 grid grid-cols-2 gap-3">
          <Button variant="secondary" className="h-12 w-full" disabled={busy || checking != null} onClick={() => chooseFile(step)}>
            <MdUpload className="text-lg text-sage-dark" aria-hidden="true" />
            Upload photo
          </Button>
          <Button className="h-12 w-full" disabled={busy || checking != null} onClick={() => setCameraFor(step)}>
            <MdPhotoCamera className="text-lg" aria-hidden="true" />
            Capture
          </Button>
        </div>
      ) : (
        <div className="mt-5">
          <label className="flex items-start gap-2 text-[13px] text-ink">
            <input
              type="checkbox"
              className="mt-1"
              checked={photos.sameChicken}
              disabled={busy}
              onChange={(event) => setPhotos((state) => confirmSame(state, event.target.checked))}
            />
            Both photos show the same chicken.
          </label>
          <Button
            className="mt-4 h-12 w-full"
            disabled={busy || !canStart(photos)}
            onClick={() => onStart({ side: photos.side, top: photos.top, sameChicken: true })}
          >
            {busy ? 'Scanning…' : 'Start scan'}
          </Button>
        </div>
      )}

      <div className="mt-4 flex flex-wrap justify-between gap-3 text-[12px] font-semibold text-sage-dark">
        <button type="button" disabled={busy} className="underline" onClick={onCancel}>Back to Quick Scan</button>
        {(photos.side || photos.top) && (
          <button
            type="button"
            disabled={busy}
            className="underline"
            onClick={() => { setPhotos(initialState()); setMessage(null); }}
          >
            Start over
          </button>
        )}
      </div>

      {cameraFor && (
        <CameraCaptureModal
          mode="single"
          onCapture={(file) => { accept(cameraFor, file); setCameraFor(null); }}
          onUpload={() => { const which = cameraFor; setCameraFor(null); chooseFile(which); }}
          onClose={() => setCameraFor(null)}
        />
      )}
    </div>
  );
}
