import { useEffect, useMemo, useState } from 'react';
import { MdAdd, MdOutlineImageNotSupported, MdRemove, MdRestartAlt } from 'react-icons/md';

import { Button, ModalShell } from '../../../components/index';
import { useProtectedImage } from '../../../hooks/useProtectedImage';
import { formatDateTime } from '../../../utils/formatDateTime';
import { detectionToNorm } from '../../ai-scan/utils/overlayGeometry';
import { getScanPhotos } from '../api/scanPhotoApi';
import StatusBadge from './StatusBadge';
import { sourceLabel } from './ScanRow';

const ZOOMS = [1, 1.5, 2, 3];

const TOGGLE =
  'border border-line text-soft transition-colors hover:bg-cream-deep aria-pressed:border-sage aria-pressed:bg-sage-soft aria-pressed:text-sage-dark';

function IconButton({ label, onClick, disabled, children }) {
  return (
    <button
      type="button"
      onClick={onClick}
      disabled={disabled}
      aria-label={label}
      title={label}
      className="flex h-10 w-10 items-center justify-center rounded-lg border border-line bg-paper text-soft transition-colors hover:bg-cream-deep hover:text-ink disabled:cursor-not-allowed disabled:opacity-40 sm:h-9 sm:w-9"
    >
      {children}
    </button>
  );
}

function Fact({ label, children }) {
  return (
    <div className="min-w-0">
      <dt className="text-xs text-muted">{label}</dt>
      <dd className="mt-0.5 text-[13px] font-semibold text-ink">{children}</dd>
    </div>
  );
}

const NOT_RECORDED = <span className="font-normal text-muted">Not recorded</span>;

// Full photograph of one scan. The whole picture is always visible (never cropped); zoom only enlarges it.
// Boxes are drawn from the detections saved with the scan: nothing is analysed again here.
export default function ScanPhotoPreview({ scan, onClose, onViewDetails }) {
  const [photos, setPhotos] = useState(null);
  const [activeId, setActiveId] = useState(null);
  const [zoomIndex, setZoomIndex] = useState(0);
  const [showBoxes, setShowBoxes] = useState(false);

  useEffect(() => {
    let active = true;
    getScanPhotos(scan.scan_session_id)
      .then((list) => active && setPhotos(list))
      .catch(() => active && setPhotos([]));
    return () => {
      active = false;
    };
  }, [scan.scan_session_id]);

  // Until the list arrives, show the photo the history row already knows about.
  const known = useMemo(
    () =>
      scan.photo_id
        ? [{ photo_id: scan.photo_id, url: scan.photo_url, label: null, detections: [], available: true }]
        : [],
    [scan.photo_id, scan.photo_url],
  );
  const list = photos ?? known;
  const photo = list.find((item) => item.photo_id === activeId) ?? list.find((item) => item.available) ?? list[0] ?? null;
  const { status, url } = useProtectedImage(photo?.available ? photo.url : null);

  const zoom = ZOOMS[zoomIndex];
  const canBoxes = Boolean(photo?.width && photo?.height && photo.detections?.length);
  const boxes = useMemo(() => {
    if (!showBoxes || !canBoxes) return [];
    return photo.detections
      .map((detection) => ({ detection, box: detectionToNorm(detection, photo.width, photo.height) }))
      .filter((item) => item.box);
  }, [showBoxes, canBoxes, photo]);

  const { date, time } = formatDateTime(scan.started_at);
  const source = sourceLabel(scan);
  const unavailable = status === 'error' || status === 'empty';
  const imageAlt = `Photo from ${scan.farm_name} scan on ${date}, ${time}`;

  const selectPhoto = (id) => {
    setActiveId(id);
    setZoomIndex(0);
    setShowBoxes(false);
  };

  return (
    <ModalShell
      open
      onClose={onClose}
      title="Scan photo"
      description={`${scan.farm_name} · ${date}, ${time}`}
      size="xl"
      footer={
        <div className="flex justify-end gap-2">
          <Button variant="secondary" onClick={onClose}>
            Close
          </Button>
          <Button onClick={() => onViewDetails(scan)} disabled={scan.status === 'PROCESSING'}>
            View scan details
          </Button>
        </div>
      }
    >
      <div className="flex flex-col gap-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          {list.length > 1 ? (
            <div role="group" aria-label="Photos in this scan" className="flex flex-wrap gap-1.5">
              {list.map((item, index) => (
                <button
                  key={item.photo_id}
                  type="button"
                  onClick={() => selectPhoto(item.photo_id)}
                  aria-pressed={item.photo_id === photo?.photo_id}
                  className={`min-h-10 rounded-lg px-3 text-xs font-semibold sm:min-h-9 ${TOGGLE}`}
                >
                  {item.label || `Photo ${index + 1}`}
                </button>
              ))}
            </div>
          ) : (
            <span />
          )}

          <div className="flex items-center gap-1.5">
            {canBoxes && (
              <button
                type="button"
                onClick={() => setShowBoxes((value) => !value)}
                aria-pressed={showBoxes}
                className={`min-h-10 rounded-lg px-3 text-xs font-semibold sm:min-h-9 ${TOGGLE}`}
              >
                Detected chickens
              </button>
            )}
            <IconButton label="Zoom out" onClick={() => setZoomIndex((i) => Math.max(0, i - 1))} disabled={zoomIndex === 0 || unavailable}>
              <MdRemove className="text-lg" aria-hidden="true" />
            </IconButton>
            <span className="w-10 text-center text-xs tabular-nums text-muted" aria-live="polite">
              {Math.round(zoom * 100)}%
            </span>
            <IconButton
              label="Zoom in"
              onClick={() => setZoomIndex((i) => Math.min(ZOOMS.length - 1, i + 1))}
              disabled={zoomIndex === ZOOMS.length - 1 || unavailable}
            >
              <MdAdd className="text-lg" aria-hidden="true" />
            </IconButton>
            <IconButton label="Reset zoom" onClick={() => setZoomIndex(0)} disabled={zoomIndex === 0 || unavailable}>
              <MdRestartAlt className="text-lg" aria-hidden="true" />
            </IconButton>
          </div>
        </div>

        <div className="max-h-[50vh] overflow-auto rounded-lg border border-line bg-cream-deep text-center">
          {unavailable ? (
            <div
              className="flex min-h-48 flex-col items-center justify-center gap-2 px-4 py-10 text-muted"
              role="img"
              aria-label="Photo unavailable"
            >
              <MdOutlineImageNotSupported className="text-4xl" aria-hidden="true" />
              <p className="text-[13px]">This photo is no longer available.</p>
            </div>
          ) : status !== 'ready' ? (
            <div className="aspect-video animate-pulse bg-line/50" role="status" aria-label="Loading photo" />
          ) : (
            <div
              className={`relative ${zoom === 1 ? 'inline-block max-w-full align-top' : 'block text-left'}`}
              style={zoom === 1 ? undefined : { width: `${zoom * 100}%` }}
            >
              <img
                src={url}
                alt={imageAlt}
                draggable={false}
                className={zoom === 1 ? 'block h-auto max-h-[50vh] w-auto max-w-full' : 'block h-auto w-full max-w-none'}
              />
              {boxes.map(({ detection, box }) => (
                <span
                  key={detection.detected_chicken_id}
                  className="pointer-events-none absolute border-2 border-sage-dark"
                  style={{
                    left: `${box.x * 100}%`,
                    top: `${box.y * 100}%`,
                    width: `${box.width * 100}%`,
                    height: `${box.height * 100}%`,
                  }}
                >
                  <span className="absolute left-0 top-0 -translate-y-full whitespace-nowrap rounded-sm bg-sage-dark px-1 text-[11px] font-semibold leading-4 text-white">
                    {detection.tracking_id != null ? `Chicken ${detection.tracking_id}` : 'Chicken'}
                  </span>
                </span>
              ))}
            </div>
          )}
        </div>

        <dl className="grid grid-cols-2 gap-x-4 gap-y-3 sm:grid-cols-5">
          <Fact label="Date">
            {date}, {time}
          </Fact>
          <Fact label="Farm">{scan.farm_name}</Fact>
          <Fact label="Chickens">{scan.total_detected ?? NOT_RECORDED}</Fact>
          <Fact label="Captured by">{source ?? NOT_RECORDED}</Fact>
          <Fact label="Status">
            <StatusBadge status={scan.status} />
          </Fact>
        </dl>
      </div>
    </ModalShell>
  );
}
