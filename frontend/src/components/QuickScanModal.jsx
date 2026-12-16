import { useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  MdArrowForward,
  MdCameraAlt,
  MdCheckCircle,
  MdUpload,
} from 'react-icons/md';

import { Button, ModalShell, Notice } from './app/index';
import { PoultryScanLoader } from './ui';
import { useQuickScan } from '../hooks/useQuickScan';
import { CameraCaptureModal } from '../pages/ai-scan/components/index';
import { SEVERITY_STYLES } from '../constant/severity';

export default function QuickScanModal({ isOpen, onClose, farmId }) {
  const navigate = useNavigate();
  const fileInputRef = useRef(null);
  const [cameraOpen, setCameraOpen] = useState(false);

  const { status, summary, error, runQuickScan, reset } = useQuickScan(farmId);

  if (!isOpen) return null;

  // Guard: no active/valid farm selected
  const hasFarm = farmId !== null && farmId !== undefined && farmId !== '';

  const handleClose = () => {
    setCameraOpen(false);
    reset();
    onClose();
  };

  const handleUploadClick = () => {
    if (!hasFarm) return;
    fileInputRef.current?.click();
  };

  const handleFileSelected = (event) => {
    const file = event.target.files?.[0];
    event.target.value = '';
    if (!hasFarm) return;
    if (file) runQuickScan(file, 'UPLOAD');
  };

  const handleCaptureClick = () => {
    if (!hasFarm) return;
    setCameraOpen(true);
  };

  const handleCameraCapture = (file) => {
    setCameraOpen(false);
    if (!hasFarm) return;
    runQuickScan(file, 'WEBCAM');
  };

  const handleMoreInfo = () => {
    handleClose();
    navigate('/scan');
  };

  const handleGoToFarms = () => {
    handleClose();
    navigate('/farm');
  };

  const severity =
    SEVERITY_STYLES[summary?.topSeverity?.toUpperCase()] || SEVERITY_STYLES.UNKNOWN;
  const severityText =
    !summary?.topSeverity || summary.topSeverity.toUpperCase() === 'UNKNOWN'
      ? 'Retake photo for a health check'
      : summary.topSeverity.toUpperCase() === 'NONE'
        ? 'No visible warning signs'
        : severity.label;

  // While the camera is open, render ONLY the camera modal — hide the
  // sheet + backdrop entirely instead of stacking both overlays, which
  // was causing the blur bleed-through and squeezed-camera-view bug.
  if (cameraOpen) {
    return (
      <CameraCaptureModal
        onCapture={handleCameraCapture}
        onClose={() => setCameraOpen(false)}
      />
    );
  }

  return (
    <ModalShell
      open
      onClose={handleClose}
      title="Quick Scan"
      description="Take or upload one photo."
      size="sm"
    >
      <input
        ref={fileInputRef}
        type="file"
        accept="image/*"
        onChange={handleFileSelected}
        className="hidden"
      />

      {!hasFarm && (
        <div className="flex flex-col gap-3">
          <Notice tone="warning" title="Select a farm first.">
            Add a farm before scanning.
          </Notice>
          <Button className="w-full" onClick={handleGoToFarms}>
            Add farm
          </Button>
        </div>
      )}

      {hasFarm && status === 'idle' && (
        <div className="grid grid-cols-2 gap-3">
          <Button variant="secondary" onClick={handleUploadClick}>
            <MdUpload className="text-lg" aria-hidden="true" />
            Upload
          </Button>
          <Button onClick={handleCaptureClick}>
            <MdCameraAlt className="text-lg" aria-hidden="true" />
            Capture
          </Button>
        </div>
      )}

      {hasFarm && status === 'processing' && (
        <div className="py-10">
          <PoultryScanLoader size={40} label="Analyzing…" />
        </div>
      )}

      {hasFarm && status === 'error' && (
        <div className="flex flex-col gap-3">
          <Notice tone="error" title="Scan not completed.">
            {error}
          </Notice>
          <Button variant="secondary" className="w-full" onClick={reset}>
            Try again
          </Button>
        </div>
      )}

      {hasFarm && status === 'done' && summary && (
        <div className="flex flex-col gap-4">
          {summary.unavailableMessage && <Notice tone="warning" title="Analysis unavailable.">{summary.unavailableMessage}</Notice>}
          <p className="flex items-center gap-2 text-[13px] font-medium text-ink">
            <MdCheckCircle className="shrink-0 text-lg text-sage-dark" aria-hidden="true" />
            {summary.chickenCount} {summary.chickenCount === 1 ? 'chicken' : 'chickens'} scanned ·{' '}
            {summary.flaggedCount > 0 ? `${summary.flaggedCount} not healthy` : 'none flagged'}
          </p>

          {summary.topDisease && (
            <p className={`flex items-center justify-between gap-3 rounded-lg px-3 py-2 text-[13px] ${severity.bg}`}>
              <span className={`min-w-0 font-medium ${severity.text}`}>Observed: {summary.topDisease}</span>
              <span className={`shrink-0 text-xs ${severity.text}`}>{severityText}</span>
            </p>
          )}

          <Button className="w-full" onClick={handleMoreInfo}>
            View details
            <MdArrowForward className="text-lg" aria-hidden="true" />
          </Button>
        </div>
      )}
    </ModalShell>
  );
}
