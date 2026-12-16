import { useState } from 'react';
import { MdExpandLess, MdExpandMore } from 'react-icons/md';

import { Surface } from '../../../components/index';
import ChickenDetails from './ChickenDetails';
import EstimateNote from './EstimateNote';
import HealthBadge from './HealthBadge';
import MarketStatus from './MarketStatus';
import { figuresOf, NOT_AVAILABLE } from './chickenFigures';

function Line({ label, children }) {
  return (
    <div className="flex items-baseline justify-between gap-4 py-2.5 text-[13px]">
      <dt className="text-muted">{label}</dt>
      <dd className="text-right font-semibold tabular-nums text-ink">{children}</dd>
    </div>
  );
}

// One chicken: the figures a farmer reads (weight, fat, oil, health, market readiness), one qualification, details on demand.
export default function SingleChickenResult({ chicken }) {
  const [open, setOpen] = useState(false);
  const f = figuresOf(chicken);
  const muted = <span className="font-normal text-muted">{NOT_AVAILABLE}</span>;

  return (
    <Surface padding="none" className="overflow-hidden">
      <div className="border-b border-line px-4 py-3">
        <h2 className="text-[15px] font-semibold text-ink">{f.name}</h2>
      </div>

      <dl className="divide-y divide-line px-4">
        <Line label={f.weightLabel}>{f.weight ?? muted}</Line>
        <Line label="Estimated fat">{f.fat ?? muted}</Line>
        <Line label={f.oilMeasured ? 'Oil' : 'Estimated oil'}>{f.oil ?? muted}</Line>
        <Line label="Health">
          <HealthBadge health={f.health} size="sm" />
          {(f.concern || f.health.detail) && (
            <span className="mt-0.5 block text-xs font-normal text-muted">{f.concern ?? f.health.detail}</span>
          )}
        </Line>
        <Line label="Market readiness">
          <span className="font-normal">
            <MarketStatus market={f.market} />
          </span>
        </Line>
      </dl>

      <EstimateNote chickens={chicken} className="px-4 pb-3 pt-1" />

      <div className="border-t border-line px-2 py-1.5">
        <button
          type="button"
          onClick={() => setOpen((value) => !value)}
          aria-expanded={open}
          aria-controls="single-chicken-details"
          className="inline-flex min-h-9 items-center gap-0.5 rounded-lg px-2 text-xs font-semibold text-sage-dark transition-colors hover:bg-cream-deep"
        >
          {open ? 'Show Less' : 'Show More'}
          {open ? <MdExpandLess className="text-base" aria-hidden="true" /> : <MdExpandMore className="text-base" aria-hidden="true" />}
        </button>
      </div>

      {open && (
        <div id="single-chicken-details" className="animate-expand border-t border-line bg-cream-deep/30 px-4 py-4">
          <ChickenDetails chicken={chicken} />
        </div>
      )}
    </Surface>
  );
}
