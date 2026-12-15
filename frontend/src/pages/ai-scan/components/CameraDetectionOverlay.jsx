import { useEffect, useRef, useState } from 'react';

import { boxToRect, clampToContainer, contentRect, normaliseBox } from '../utils/overlayGeometry';
import { boxDisplay, liveBoxStatus, statusInfo, TONE_CLASSES } from '../utils/scanStatus';

/**
 * Reusable detection overlay. Place it inside a `relative overflow-hidden`
 * wrapper that also contains the <video>/<img>; it measures that wrapper, so
 * boxes follow rotation, resizing, object-fit cropping and mirroring.
 *
 * detections: backend items (box_norm or bounding_box + imageSize).
 * imageSize:  { width, height } of the frame the boxes were computed on.
 */
export default function CameraDetectionOverlay({
  detections = [],
  imageSize,
  fit = 'cover',
  mirrored = false,
  showCounts = true,
  live = false,
}) {
  const wrapperRef = useRef(null);
  const [size, setSize] = useState({ w: 0, h: 0 });

  useEffect(() => {
    const el = wrapperRef.current;
    if (!el) return undefined;
    const measure = () => setSize({ w: el.clientWidth, h: el.clientHeight });
    measure();
    const observer = new ResizeObserver(measure);
    observer.observe(el);
    return () => observer.disconnect();
  }, []);

  const rect =
    imageSize && contentRect(size.w, size.h, imageSize.width, imageSize.height, fit);
  const valid = detections.filter((d) => d.valid).length;

  return (
    <div ref={wrapperRef} className="pointer-events-none absolute inset-0 z-[4] overflow-hidden">
      {rect &&
        detections.map((detection, index) => {
          const norm = normaliseBox(detection, imageSize.width, imageSize.height);
          const px = clampToContainer(boxToRect(norm, rect, mirrored), size.w, size.h);
          if (!px) return null;
          // Live boxes are candidates (neutral); a result box shows its own status. Scene-level framing problems are
          // not repeated on every box: the camera instruction says them once.
          const code = live ? liveBoxStatus(detection.validation_status) : detection.validation_status;
          const info = boxDisplay(code);
          const tone = TONE_CLASSES[info.tone];
          const id = detection.detection_id ?? detection.tracking_id ?? index + 1;
          const quiet = Boolean(info.quiet) || info.tone === 'ok';
          return (
            <div
              key={`${id}-${index}`}
              className={`absolute rounded-md border-2 ${tone.box}`}
              style={{ left: px.left, top: px.top, width: px.width, height: px.height }}
              role="img"
              aria-label={`${live ? 'Possible chicken' : 'Chicken'} ${id}: ${statusInfo(code).label}`}
            >
              <span
                className={`absolute left-0 max-w-full truncate px-1 py-px text-[10px] font-semibold leading-tight ${tone.chip} ${
                  px.top < 20 ? 'top-0 rounded-br' : 'top-0 -translate-y-full rounded-t'
                }`}
              >
                {info.glyph ? `${info.glyph} ` : ''}#{id}{quiet ? '' : ` ${info.label}`}
              </span>
            </div>
          );
        })}

      {showCounts && detections.length > 0 && (
        <p
          className="absolute bottom-2 left-2 rounded-md bg-ink/70 px-2 py-1 text-[11px] font-medium text-cream"
          aria-live="polite"
        >
          {live
            ? `${detections.length} possible ${detections.length === 1 ? 'chicken' : 'chickens'}`
            : `${detections.length} detected · ${valid} ready`}
        </p>
      )}
    </div>
  );
}
