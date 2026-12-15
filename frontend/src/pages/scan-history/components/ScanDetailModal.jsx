import { useEffect, useMemo, useState } from 'react';

import { ModalShell, ProtectedImage } from '../../../components/index';
import { PoultryScanLoader } from '../../../components/ui';
import { formatDateTime } from '../../../utils/formatDateTime';
import { getPredictionsBySession } from '../api/aiPredictionApi';
import { getScanPhotos } from '../api/scanPhotoApi';
import { ChickenTable } from '../../ai-scan/components';
import { presentChicken } from '../../ai-scan/components/resultPresentation';
import { HEALTH_NOTE, formatWholeEstimate, healthState, totalOil } from '../../../utils/scanPresentation';
import StatusBadge from './StatusBadge';

function Fact({ label, children }) {
  return (
    <div className="min-w-0">
      <dt className="text-xs text-muted">{label}</dt>
      <dd className="mt-0.5 text-[13px] font-semibold tabular-nums text-ink">{children}</dd>
    </div>
  );
}

const NOT_RECORDED = <span className="font-normal text-muted">Not recorded</span>;

export default function ScanDetailModal({ scan, onClose }) {
  const [chickens, setChickens] = useState([]);
  const [loadingChickens, setLoadingChickens] = useState(false);
  const [photos, setPhotos] = useState([]);
  const [photoId, setPhotoId] = useState(null);

  useEffect(() => {
    if (!scan) return undefined;
    let active = true;
    setPhotos([]);
    setPhotoId(null);
    getScanPhotos(scan.scan_session_id)
      .then((list) => active && setPhotos(list))
      .catch(() => active && setPhotos([]));
    return () => {
      active = false;
    };
  }, [scan]);

  useEffect(() => {
    if (!scan) return;
    setLoadingChickens(true);
    getPredictionsBySession(scan.scan_session_id)
      .then((data) => setChickens(data))
      .catch(() => setChickens([]))
      .finally(() => setLoadingChickens(false));
  }, [scan]);

  const presented = useMemo(() => chickens.map(presentChicken), [chickens]);

  if (!scan) return null;

  // A farm's scan record has no stored totals, so they are worked out from the chickens listed below
  // (the same figures shown there; nothing is recalculated or invented).
  const derived = presented.length
    ? (() => {
        const weights = presented.map((chicken) => chicken.display_weight).filter((value) => value != null);
        return {
          total: presented.length,
          healthy: presented.filter((chicken) => healthState(chicken).key === 'clear').length,
          notHealthy: presented.filter((chicken) => healthState(chicken).key === 'concern').length,
          avgWeight: weights.length ? Math.round((weights.reduce((sum, value) => sum + value, 0) / weights.length) * 100) / 100 : null,
          oil: totalOil(presented),
        };
      })()
    : null;
  const total = scan.total_detected ?? derived?.total ?? null;
  const healthyCount = scan.healthy_count ?? derived?.healthy ?? null;
  const notHealthyCount = scan.diseased_count ?? derived?.notHealthy ?? null;
  const avgWeight = scan.average_weight ?? derived?.avgWeight ?? null;
  const oilMl = scan.estimated_total_oil_ml ?? derived?.oil ?? null;

  const handleMeasurementSaved = (updated) => {
    setChickens((previous) =>
      previous.map((chicken) =>
        chicken.detected_chicken_id === updated.detected_chicken_id ? { ...chicken, ...updated } : chicken
      )
    );
  };

  const marketReadyValue = chickens.length
    ? `${chickens.filter((chicken) => chicken.market_ready).length} of ${chickens.length}`
    : scan.total_detected
      ? `${scan.market_ready_count ?? 0} of ${scan.total_detected}`
      : null;

  const { date, time } = formatDateTime(scan.started_at);
  const finished = scan.finished_at ? formatDateTime(scan.finished_at) : null;
  const photo = photos.find((item) => item.photo_id === photoId) ?? photos.find((item) => item.available) ?? photos[0] ?? null;

  return (
    <ModalShell
      open
      onClose={onClose}
      title={scan.farm_name}
      description={`${scan.location} · Scan #${scan.scan_session_id}`}
      size="xl"
    >
      <div className="flex flex-col gap-5">
        <div className={`grid grid-cols-1 gap-4 ${photo ? 'md:grid-cols-[minmax(0,2fr)_minmax(0,3fr)]' : ''}`}>
          {photo && (
            <div className="flex flex-col gap-2">
              <div className="relative aspect-video w-full overflow-hidden rounded-lg border border-line bg-cream-deep">
                <ProtectedImage
                  src={photo.available ? photo.url : null}
                  alt={`Scan of ${scan.farm_name}`}
                  fit="contain"
                  eager
                  unavailableLabel="This scan's photo is no longer available"
                />
              </div>
              {photos.length > 1 && (
                <div role="group" aria-label="Photos in this scan" className="flex flex-wrap gap-1.5">
                  {photos.map((item, index) => (
                    <button
                      key={item.photo_id}
                      type="button"
                      onClick={() => setPhotoId(item.photo_id)}
                      aria-pressed={item.photo_id === photo.photo_id}
                      className="min-h-9 rounded-lg border border-line px-3 text-xs font-semibold text-soft transition-colors hover:bg-cream-deep aria-pressed:border-sage aria-pressed:bg-sage-soft aria-pressed:text-sage-dark"
                    >
                      {item.label || `Photo ${index + 1}`}
                    </button>
                  ))}
                </div>
              )}
            </div>
          )}

          <div className="flex flex-col gap-3">
            <div className="flex flex-wrap items-center gap-2">
              <StatusBadge status={scan.status} />
              <span className="text-xs text-muted">
                {scan.scan_type === 'WEBCAM' ? 'Camera' : 'Upload'} · {date}, {time}
                {finished && ` · finished ${finished.time}`}
              </span>
            </div>

            <dl className="grid grid-cols-2 gap-x-4 gap-y-3 sm:grid-cols-3">
              <Fact label="Chickens">{total ?? NOT_RECORDED}</Fact>
              <Fact label="Healthy">{healthyCount ?? NOT_RECORDED}</Fact>
              <Fact label="Not healthy">
                <span className={notHealthyCount > 0 ? 'text-critical' : ''}>{notHealthyCount ?? NOT_RECORDED}</span>
              </Fact>
              <Fact label="Avg. weight">{avgWeight != null ? `${avgWeight} kg` : NOT_RECORDED}</Fact>
              <Fact label="Oil (est.)">
                {oilMl != null ? `~${formatWholeEstimate(oilMl) ?? 0} mL` : NOT_RECORDED}
              </Fact>
              <Fact label="Market ready">{marketReadyValue ?? NOT_RECORDED}</Fact>
            </dl>
          </div>
        </div>

        {scan.remarks && (
          <p className="rounded-lg bg-cream-deep/60 px-3 py-2 text-[13px] text-soft">
            <span className="font-semibold text-ink">Remarks: </span>
            {scan.remarks}
          </p>
        )}

        <section aria-label="Chicken results" className="flex flex-col gap-2">
          <h3 className="text-[15px] font-semibold text-ink">Chicken results</h3>
          {loadingChickens ? (
            <div className="flex justify-center py-6">
              <PoultryScanLoader size={28} label={null} />
            </div>
          ) : presented.length === 0 ? (
            <p className="rounded-lg bg-cream-deep/60 px-3 py-3 text-[13px] text-muted">No chicken results for this scan.</p>
          ) : (
            <>
              <ChickenTable chickens={presented} onMeasurementSaved={handleMeasurementSaved} />
              <p className="text-xs text-muted">{HEALTH_NOTE}</p>
            </>
          )}
        </section>
      </div>
    </ModalShell>
  );
}
