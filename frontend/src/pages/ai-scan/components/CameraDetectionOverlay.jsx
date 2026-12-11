import { useEffect, useRef, useState } from 'react';

import { boxToRect, clampToContainer, contentRect, normaliseBox } from '../utils/overlayGeometry';
import { statusInfo, TONE_CLASSES } from '../utils/scanStatus';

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
          const info = statusInfo(detection.validation_status);
          const tone = TONE_CLASSES[info.tone];
          const id = detection.detection_id ?? detection.tracking_id ?? index + 1;
          return (
            <div
              key={`${id}-${index}`}
              className={`absolute rounded-md border-2 ${tone.box}`}
              style={{ left: px.left, top: px.top, width: px.width, height: px.height }}
              role="img"
              aria-label={`Chicken ${id}: ${info.label}`}
            >
              <span
                className={`absolute left-0 max-w-full truncate px-1.5 py-0.5 text-[10px] font-bold leading-tight ${tone.chip} ${
                  px.top < 20 ? 'top-0 rounded-br' : 'top-0 -translate-y-full rounded-t'
                }`}
              >
                {info.glyph} #{id} {info.label}
              </span>
            </div>
          );
        })}

      {showCounts && detections.length > 0 && (
        <p
          className="absolute bottom-2 left-2 rounded-full bg-ink/70 px-2.5 py-1 text-[10px] font-semibold text-cream"
          aria-live="polite"
        >
          {detections.length} detected · {valid} ready · {detections.length - valid} to rescan
        </p>
      )}
    </div>
  );
}
