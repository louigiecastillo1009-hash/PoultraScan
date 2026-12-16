import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { boxToRect, clampToRect, contentRect, detectionToNorm } from '../utils/overlayGeometry';
import { MdCheckCircle, MdRefresh } from 'react-icons/md';
import { Link } from 'react-router-dom';

import { Button, Notice } from '../../../components/index';
import {
  ChickenTable,
  ResearchApproval,
  ScanValidationSummary,
  SingleChickenResult,
  TotalsFooter,
} from './index';
import { presentChicken } from './resultPresentation';
import { HEALTH_NOTE, totalOil } from '../../../utils/scanPresentation';

const MAX_CHICKENS = 6;

export default function ResultsView({ onScanAgain, detectionData, predictionData, previewUrl, framingAdvisory = null }) {
  const detections = detectionData?.detections ?? [];
  const [chickens, setChickens] = useState(() => (predictionData?.chickens ?? []).map(presentChicken));

  // Keep local rows in sync when a new scan result arrives.
  useEffect(() => {
    setChickens((predictionData?.chickens ?? []).map(presentChicken));
  }, [predictionData]);

  const multiAngle = new Set(chickens.map((chicken) => chicken.angle).filter(Boolean)).size > 1;
  const totalWeight = useMemo(
    () => Math.round(chickens.reduce((sum, c) => sum + (c.display_weight ?? 0), 0) * 100) / 100,
    [chickens]
  );
  const totalOilMl = useMemo(() => totalOil(chickens), [chickens]);
  const marketReadyCount = chickens.filter((chicken) => chicken.market_ready).length;
  const detectedCount = predictionData?.total_detected ?? chickens.length;

  const handleMeasurementSaved = useCallback((updated) => {
    setChickens((previous) =>
      previous.map((chicken) =>
        chicken.detected_chicken_id === updated.detected_chicken_id
          ? presentChicken({ ...chicken, ...updated })
          : chicken
      )
    );
  }, []);

  const containerRef = useRef(null);
  const imgRef = useRef(null);
  // Rendered rect of the actual picture content inside the container (object-contain letterboxing), plus the
  // natural pixel size, so boxes stay on the picture however the layout, rotation or window changes.
  const [renderInfo, setRenderInfo] = useState(null);

  const recalcRenderInfo = useCallback(() => {
    const container = containerRef.current;
    const img = imgRef.current;
    if (!container || !img || !img.naturalWidth || !img.naturalHeight) return;
    const rect = contentRect(container.clientWidth, container.clientHeight, img.naturalWidth, img.naturalHeight, 'contain');
    if (rect) setRenderInfo({ rect, naturalW: img.naturalWidth, naturalH: img.naturalHeight });
  }, []);

  useEffect(() => {
    recalcRenderInfo();
    const observer =
      typeof ResizeObserver !== 'undefined' && containerRef.current ? new ResizeObserver(recalcRenderInfo) : null;
    observer?.observe(containerRef.current);
    window.addEventListener('resize', recalcRenderInfo);
    return () => {
      observer?.disconnect();
      window.removeEventListener('resize', recalcRenderInfo);
    };
  }, [recalcRenderInfo, previewUrl]);

  const single = chickens.length === 1;

  return (
    <div className="flex flex-col gap-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-lg font-semibold text-ink">
            {chickens.length} {chickens.length === 1 ? 'chicken' : 'chickens'} scanned
          </h2>
          <p className="mt-0.5 inline-flex items-center gap-1 text-xs font-medium text-sage-dark">
            <MdCheckCircle className="text-sm" aria-hidden="true" />
            Saved to history
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <Button as={Link} to="/scan/history" variant="secondary">
            View history
          </Button>
          <Button onClick={onScanAgain}>
            <MdRefresh className="text-base" aria-hidden="true" />
            Scan again
          </Button>
        </div>
      </div>

      {detectedCount > MAX_CHICKENS && <Notice tone="warning" title="Scan up to 6 chickens at a time." />}

      <div className="grid grid-cols-1 items-start gap-5 lg:grid-cols-12">
        <div className="lg:col-span-5">
          <div
            ref={containerRef}
            className="relative aspect-[4/3] w-full overflow-hidden rounded-xl border border-line bg-ink"
          >
            {previewUrl && (
              <img
                ref={imgRef}
                src={previewUrl}
                alt="Scanned chickens"
                className="h-full w-full object-contain"
                onLoad={recalcRenderInfo}
              />
            )}
            {renderInfo &&
              detections.map((detection, index) => {
                // Normalised box -> picture rectangle -> clamped to the picture, so a box can never
                // spill into the empty area around a letterboxed image.
                const norm = detectionToNorm(detection, renderInfo.naturalW, renderInfo.naturalH);
                const placed = clampToRect(boxToRect(norm, renderInfo.rect), renderInfo.rect);
                if (!placed) return null;
                const { left, top, width: boxWidth, height: boxHeight } = placed;

                return (
                  <div
                    key={detection.tracking_id ?? index}
                    className="pointer-events-none absolute rounded-sm border-2 border-gold"
                    style={{ left: `${left}px`, top: `${top}px`, width: `${boxWidth}px`, height: `${boxHeight}px` }}
                  >
                    <span className="absolute left-0 top-0 -translate-y-full rounded-t-sm bg-gold px-1.5 text-[11px] font-bold leading-[18px] text-ink">
                      {detection.tracking_id ?? index + 1}
                    </span>
                  </div>
                );
              })}
          </div>
          {multiAngle && <p className="mt-2 text-xs text-muted">The same chicken may appear in more than one photo.</p>}
        </div>

        <div className="flex flex-col gap-5 lg:col-span-7">
          {single ? (
            <SingleChickenResult chicken={chickens[0]} onMeasurementSaved={handleMeasurementSaved} />
          ) : (
            <TotalsFooter
              chickens={chickens}
              totalWeight={totalWeight}
              totalOilMl={totalOilMl}
              marketReadyCount={marketReadyCount}
            />
          )}
          {single && marketReadyCount === 1 && (
            <p className="text-xs text-muted">Ready for market by estimated weight.</p>
          )}
        </div>
      </div>

      {framingAdvisory && (
        <Notice tone="info" title="Tip for a clearer estimate">{framingAdvisory}</Notice>
      )}

      {!single && <ChickenTable chickens={chickens} onMeasurementSaved={handleMeasurementSaved} />}

      <ResearchApproval chickens={chickens} />

      <ScanValidationSummary predictionData={predictionData} />

      <div className="space-y-1 text-xs leading-5 text-muted">
        <p>{HEALTH_NOTE}</p>
        <p>
          Weight, fat and oil are estimates, not measurements. Confirm weight with a scale before selling. Market
          readiness is based on estimated weight, not age or food safety. Open Show More to add your own scale
          reading.
        </p>
      </div>
    </div>
  );
}
