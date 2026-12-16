import { useEffect, useState } from 'react';
import { MdPhotoCamera, MdUpload } from 'react-icons/md';

import { Button, Notice } from '../../../components/index';
import { PoultryScanLoader } from '../../../components/ui';
import AccuracyNotice from './AccuracyNotice';
import CameraDetectionOverlay from './CameraDetectionOverlay';

// Labels describe the request that is actually running; no percentages or time estimates.
const PHASE_LABELS = {
  preparing: 'Optimizing image…',
  detecting: 'Detecting chickens…',
  analyzing: 'Analyzing chickens…',
};
const SLOW_AFTER_MS = 20000;

export default function ScanningView({
  onCapture,
  onUpload,
  uploadInputRef,
  onFileSelected,
  isProcessing,
  phase = null,
  previewUrl,
  errorMsg,
  allowMultiple = false,
  validation = null,
  onRetry = null,
}) {
  const [slow, setSlow] = useState(false);
  useEffect(() => {
    if (!isProcessing) {
      setSlow(false);
      return undefined;
    }
    const timer = setTimeout(() => setSlow(true), SLOW_AFTER_MS);
    return () => clearTimeout(timer);
  }, [isProcessing]);

  return (
    <div className="mx-auto w-full max-w-3xl">
      <input
        ref={uploadInputRef}
        type="file"
        accept="image/*"
        multiple={allowMultiple}
        onChange={onFileSelected}
        className="sr-only"
        tabIndex={-1}
        aria-label="Choose a photo to upload"
      />

      <AccuracyNotice />

      <div className="relative aspect-video overflow-hidden rounded-xl border border-line bg-ink">
        {previewUrl ? (
          <img src={previewUrl} alt="Scan preview" className="h-full w-full object-cover" />
        ) : (
          <div className="flex h-full w-full flex-col items-center justify-center gap-2 px-6 text-center text-cream/70">
            <MdPhotoCamera className="text-3xl" aria-hidden="true" />
            <span className="max-w-xs text-[13px] leading-5">Take or upload a photo of your flock.</span>
          </div>
        )}

        {previewUrl && validation && (
          <CameraDetectionOverlay
            detections={validation.detections.filter((d) => d.box_source !== 'photo')}
            imageSize={{ width: validation.image_width, height: validation.image_height }}
            fit="cover"
          />
        )}

        {isProcessing && (
          <div className="absolute inset-0 z-10 flex items-center justify-center bg-ink/70">
            <PoultryScanLoader
              size={40}
              label={PHASE_LABELS[phase] ?? 'Preparing photo…'}
              labelClassName="text-cream text-center"
            />
            {slow && (
              <p className="absolute bottom-3 left-3 right-3 text-center text-xs text-cream/80">
                Still working. This takes longer with several chickens or a slow connection.
              </p>
            )}
          </div>
        )}
      </div>

      <p className="mt-3 text-xs leading-5 text-muted">
        Stand about 1 m from one chicken or about 2 m from a group. Scan up to 6 chickens at a time.
      </p>

      {errorMsg && (
        <Notice tone="error" title="Scan not completed" className="mt-4">
          {errorMsg}
          {onRetry && !isProcessing && (
            <button type="button" onClick={onRetry} className="mt-2 block text-[12px] font-semibold underline">
              Try again
            </button>
          )}
        </Notice>
      )}

      <div className="mt-5 grid grid-cols-1 gap-3 sm:grid-cols-2">
        <Button
          variant="secondary"
          className="w-full"
          onClick={onUpload}
        >
          <MdUpload className="text-lg" aria-hidden="true" />
          {allowMultiple ? 'Upload images' : 'Upload image'}
        </Button>
        <Button className="w-full" onClick={onCapture} disabled={isProcessing}>
          <MdPhotoCamera className="text-lg" aria-hidden="true" />
          Capture
        </Button>
      </div>
    </div>
  );
}
