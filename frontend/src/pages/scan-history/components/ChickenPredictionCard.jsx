import { useState } from 'react';
import {
  MdChevronRight,
  MdHealthAndSafety,
  MdOpacity,
  MdOutlinePets,
  MdScale,
} from 'react-icons/md';

import { Badge } from '../../../components/index';
import { thumbnailSrc } from '../../../utils/thumbnailSrc';
import DetailStat from './DetailStat';
import SeverityBadge from './SeverityBadge';
import { presentChicken } from '../../ai-scan/components/resultPresentation';
import MeasurementEditor from '../../ai-scan/components/MeasurementEditor';

export default function ChickenPredictionCard({ chicken, onMeasurementSaved }) {
  chicken = presentChicken(chicken);
  const [expanded, setExpanded] = useState(false);
  const src = thumbnailSrc(chicken.image_url);

  return (
    <div className="overflow-hidden rounded-2xl border border-ink/10">
      <button
        type="button"
        onClick={() => setExpanded((value) => !value)}
        className="flex w-full items-center gap-3 p-3 text-left transition-colors hover:bg-cream-deep/45"
      >
        <div className="flex h-10 w-10 flex-shrink-0 items-center justify-center overflow-hidden rounded-xl border border-line bg-cream-deep">
          {src ? (
            <img src={src} alt="" className="h-full w-full object-cover" />
          ) : (
            <MdOutlinePets className="text-lg text-muted" aria-hidden="true" />
          )}
        </div>
        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-center gap-2">
            <p className="text-[12.5px] font-semibold text-ink">
              Chicken #{chicken.tracking_id ?? chicken.detected_chicken_id}
            </p>
            <Badge tone={chicken.healthy == null ? 'neutral' : chicken.healthy ? 'success' : 'danger'} size="sm">
              {chicken.disease}
            </Badge>
            <SeverityBadge severity={chicken.severity} />
          </div>
          <p className="mt-0.5 text-[10.5px] text-muted">
            {chicken.breed || 'Breed unknown'} ·{' '}
            {chicken.confidence != null ? `${chicken.confidence}% confidence` : '--'}
          </p>
        </div>
        <MdChevronRight
          className={`flex-shrink-0 text-lg text-muted transition-transform ${
            expanded ? 'rotate-90' : ''
          }`}
          aria-hidden="true"
        />
      </button>

      {expanded && (
        <div className="flex flex-col gap-3 border-t border-ink/10 p-3 sm:p-4">
          <div className="grid grid-cols-2 gap-2.5 sm:grid-cols-3 sm:gap-3">
            <DetailStat
              icon={MdScale}
              label={['user', 'scale'].includes(chicken.weight_source) ? 'Weight (measured)' : 'Weight (estimated)'}
              value={chicken.display_weight != null
                ? `${['user', 'scale'].includes(chicken.weight_source) ? '' : '~'}${chicken.display_weight} kg`
                : 'No estimate'}
            />
            <DetailStat
              icon={MdOpacity}
              label={chicken.oil_source === 'user' ? 'Oil (measured)' : 'Oil (estimated)'}
              value={chicken.display_oil_ml != null
                ? (chicken.oil_is_research && chicken.oil_source !== 'user'
                  ? `~${Number(chicken.display_oil_ml).toFixed(1)} mL`
                  : `${chicken.oil_source === 'user' ? '' : '~'}${Math.round(chicken.display_oil_ml)} mL`)
                : (chicken.oil_unavailable_message ? 'Unavailable for this weight' : 'Not estimated')}
            />
            {chicken.oil_is_research && chicken.display_fat_g != null && chicken.oil_source !== 'user' && (
              <DetailStat icon={MdOpacity} label="Fat (estimated)" value={`~${Math.round(chicken.display_fat_g)} g`} />
            )}
            <DetailStat
              icon={MdHealthAndSafety}
              label="Market Ready"
              value={chicken.market_ready_label}
              tone={chicken.market_ready ? 'good' : 'default'}
            />
          </div>

          {chicken.estimated_weight != null && (
            <p className="text-[11px] text-muted">
              Weight confidence:{' '}
              {chicken.weight_confidence == null
                ? 'Not provided'
                : `${Math.round(chicken.weight_confidence)}%`}{' '}
              — model self-report, not measured accuracy. Verify with a scale.
            </p>
          )}

          <p className="text-[11px] text-muted">
            {chicken.market_ready_note}
          </p>

          {chicken.care_tips && (
            <div className="rounded-xl border border-ink/10 bg-cream-deep/45 p-3">
              <p className="mb-1 text-[9px] font-bold uppercase tracking-[0.12em] text-olive">
                Observed Condition
              </p>
              <p className="text-[12px] leading-relaxed text-soft">{chicken.care_tips}</p>
            </div>
          )}

          <MeasurementEditor chicken={chicken} onSaved={onMeasurementSaved} />
        </div>
      )}
    </div>
  );
}
