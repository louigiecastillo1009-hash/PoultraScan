import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { boxToRect, clampToRect, contentRect, detectionToNorm } from '../utils/overlayGeometry';
import { MdFileDownload, MdHistory, MdPhotoCamera, MdRefresh } from 'react-icons/md';
import { downloadResearchCsv } from '../../../api/apiClient';
import { useNavigate } from 'react-router-dom';

import { Badge, Button, SectionHeading, Surface } from '../../../components/index';
import {
  ChickenCard,
  ChickenList,
  ChickenTable,
  ScanValidationSummary,
  TotalsFooter,
  ViewModeToggle,
} from './index';
import { presentChicken } from './resultPresentation';

const VIEW_STORAGE_KEY = 'ai_scan_results_view';

export default function ResultsView({ onScanAgain, detectionData, predictionData, previewUrl }) {
  const navigate = useNavigate();
  const detections = detectionData?.detections ?? [];
  const [chickens, setChickens] = useState(() =>
    (predictionData?.chickens ?? []).map(presentChicken)
  );

  // Keep local cards in sync when a new scan result arrives.
  useEffect(() => {
    setChickens((predictionData?.chickens ?? []).map(presentChicken));
  }, [predictionData]);

  const multiAngle = new Set(chickens.map((chicken) => chicken.angle).filter(Boolean)).size > 1;
  const totalWeight = useMemo(
    () => Math.round(chickens.reduce((sum, c) => sum + (c.display_weight ?? 0), 0) * 100) / 100,
    [chickens]
  );
  const totalOilMl = useMemo(
    () => Math.round(chickens.reduce((sum, c) => sum + (c.display_oil_ml ?? 0), 0)),
    [chickens]
  );
  const marketReadyCount = chickens.filter((chicken) => chicken.market_ready).length;

  const handleMeasurementSaved = useCallback((updated) => {
    setChickens((previous) =>
      previous.map((chicken) =>
        chicken.detected_chicken_id === updated.detected_chicken_id
          ? presentChicken({ ...chicken, ...updated })
          : chicken
      )
    );
  }, []);

  const [view, setView] = useState(() => {
  const [exportError, setExportError] = useState('');
    try {
      return localStorage.getItem(VIEW_STORAGE_KEY) || 'card';
    } catch {
      return 'card';
    }
  });

  useEffect(() => {
    try {
      localStorage.setItem(VIEW_STORAGE_KEY, view);
    } catch {
      // localStorage unavailable (private mode, etc.) — view still works in-session
    }
  }, [view]);

  const containerRef = useRef(null);
  const imgRef = useRef(null);
  // Rendered rect of the actual picture content inside the img element
  // (accounting for object-contain letterboxing), plus the scale factor
  // from the image's natural pixel size to its displayed size.
  const [renderInfo, setRenderInfo] = useState(null);

  const recalcRenderInfo = useCallback(() => {
    const container = containerRef.current;
    const img = imgRef.current;
    if (!container || !img || !img.naturalWidth || !img.naturalHeight) return;

    // Where the picture really sits inside the container (object-contain letterboxing).
    const rect = contentRect(container.clientWidth, container.clientHeight, img.naturalWidth, img.naturalHeight, 'contain');
    if (rect) setRenderInfo({ rect, naturalW: img.naturalWidth, naturalH: img.naturalHeight });
  }, []);

  useEffect(() => {
    recalcRenderInfo();
    // Container size changes (layout, rotation, sidebar) matter as much as window resizes.
    const observer = typeof ResizeObserver !== 'undefined' && containerRef.current
      ? new ResizeObserver(recalcRenderInfo)
      : null;
    observer?.observe(containerRef.current);
    window.addEventListener('resize', recalcRenderInfo);
    return () => {
      observer?.disconnect();
      window.removeEventListener('resize', recalcRenderInfo);
    };
  }, [recalcRenderInfo, previewUrl]);

  return (
    <div className="mx-auto flex w-full max-w-6xl flex-col gap-7">
      <Surface padding="none" className="overflow-hidden">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-ink/10 px-5 py-4 sm:px-6">
          <div className="flex items-center gap-3">
            <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-sage-soft text-sage-dark">
              <MdPhotoCamera className="text-lg" aria-hidden="true" />
            </span>
            <div>
              <h2 className="font-display text-[1.15rem] font-medium tracking-[-0.02em] text-ink">
                Scan Preview
              </h2>
              <p className="mt-0.5 text-[11px] text-muted">
                Detected chickens
              </p>
            </div>
          </div>
          <Badge tone="sage" dot>
            {chickens.length} {chickens.length === 1 ? 'chicken' : 'chickens'} analyzed
          </Badge>
        </div>

        <div
          ref={containerRef}
          className="relative h-[400px] bg-ink md:h-[460px]"
        >
          {previewUrl && (
            <img
              ref={imgRef}
              src={previewUrl}
              alt="Scan result"
              className="h-full w-full object-contain"
              onLoad={recalcRenderInfo}
            />
          )}
          {renderInfo &&
            detections.map((detection, index) => {
              // Normalised box -> picture rectangle -> clamped to the picture, so a box can never
              // spill into the header or the empty area around a letterboxed image.
              const norm = detectionToNorm(detection, renderInfo.naturalW, renderInfo.naturalH);
              const placed = clampToRect(boxToRect(norm, renderInfo.rect), renderInfo.rect);
              if (!placed) return null;
              const { left, top, width: boxWidth, height: boxHeight } = placed;

              return (
                <div
                  key={detection.tracking_id ?? index}
                  className="pointer-events-none absolute rounded border-2 border-gold"
                  style={{
                    left: `${left}px`,
                    top: `${top}px`,
                    width: `${boxWidth}px`,
                    height: `${boxHeight}px`,
                  }}
                >
                  <span className="absolute -top-5 left-0 rounded bg-gold px-1.5 py-0.5 text-[10px] font-bold text-ink shadow-sm">
                    #{detection.tracking_id ?? index + 1}
                  </span>
                </div>
              );
            })}
        </div>
      </Surface>

      <section>
        <SectionHeading
          eyebrow="Detections"
          title="Chicken Results"
          description={
            multiAngle
              ? 'Each photo angle is analyzed independently. The same bird may appear more than once; these are observations, not a unique flock count.'
              : 'Details for each detected chicken.'
          }
          action={
            <div className="flex items-center gap-3">
              <span className="hidden text-[11px] font-medium text-muted sm:inline">
                {marketReadyCount} of {chickens.length} market ready
              </span>
              <button
                type="button"
                onClick={() => { setExportError(''); downloadResearchCsv().catch((error) => setExportError(error.message)); }}
                title="Download your scan measurements as CSV to record scale weights and build the regression model"
                className="inline-flex items-center gap-1 text-[11px] font-semibold text-sage-dark underline"
              >
                <MdFileDownload aria-hidden="true" /> Research CSV
              </button>
              {exportError && <span role="alert" className="text-[11px] text-critical">{exportError}</span>}
              <ViewModeToggle value={view} onChange={setView} />
            </div>
          }
        />

        <div className="mt-5">
          {view === 'table' && <ChickenTable chickens={chickens} />}

          {view === 'card' && (
            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
              {chickens.map((chicken, index) => (
                <ChickenCard
                  key={chicken.detected_chicken_id ?? chicken.tracking_id ?? index}
                  chicken={chicken}
                  onMeasurementSaved={handleMeasurementSaved}
                />
              ))}
            </div>
          )}

          {view === 'list' && <ChickenList chickens={chickens} />}

          {view === 'carousel' && (
            <div className="-mx-1 flex snap-x gap-4 overflow-x-auto px-1 pb-2">
              {chickens.map((chicken, index) => (
                <div key={chicken.tracking_id ?? index} className="w-80 flex-shrink-0 snap-start">
                  <ChickenCard
                    chicken={chicken}
                    onMeasurementSaved={handleMeasurementSaved}
                  />
                </div>
              ))}
            </div>
          )}
        </div>
      </section>

      <ScanValidationSummary predictionData={predictionData} />

      <TotalsFooter
        chickens={chickens}
        totalDetected={predictionData?.total_detected}
        totalWeight={totalWeight}
        totalOilMl={totalOilMl}
        marketReadyCount={marketReadyCount}
      />
      <p className="text-sm text-muted">Weight is an approximate visual estimate. Oil yield is calculated from that weight using assumed fat content and rendering efficiency. Use <strong>Add actual measurements</strong> on a chicken card to replace an estimate with your own scale/oil reading; totals update and the AI estimate is kept. Market readiness is based on estimated weight, not age or food safety.</p>

      <div className="flex flex-col items-center justify-center gap-3 pt-1 sm:flex-row">
        <Button variant="secondary" className="w-full sm:w-auto" onClick={onScanAgain}>
          <MdRefresh className="text-lg text-sage-dark" aria-hidden="true" />
          Scan Again
        </Button>
        <Button className="w-full sm:w-auto" onClick={() => navigate('/scan/history')}>
          <MdHistory className="text-lg" aria-hidden="true" />
          View History
        </Button>
      </div>
    </div>
  );
}
