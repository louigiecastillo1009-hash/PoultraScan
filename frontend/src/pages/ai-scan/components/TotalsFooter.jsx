import { formatWholeEstimate, healthState, oneDecimal } from '../../../utils/scanPresentation';

function Stat({ label, children, note }) {
  return (
    <div className="min-w-0 bg-paper px-4 py-3">
      <dt className="text-xs font-medium text-muted">{label}</dt>
      <dd className="mt-0.5 text-xl font-semibold leading-tight tabular-nums text-ink">{children}</dd>
      {note && <p className="mt-0.5 text-xs text-muted">{note}</p>}
    </div>
  );
}

// Totals for the scan, shown once at the top of the results. Same numbers and rules as before:
// totals cover only chickens with a value, and a total with no data says so instead of showing 0.
export default function TotalsFooter({ chickens, totalWeight, totalOilMl, marketReadyCount = 0 }) {
  const hasWeight = chickens.some((chicken) => chicken.display_weight != null);
  const hasOil = chickens.some((chicken) => chicken.display_oil_ml != null);
  const someWeightMissing = hasWeight && chickens.some((chicken) => chicken.display_weight == null);
  const weightIsAllUser = chickens.every(
    (chicken) => chicken.display_weight == null || ['user', 'scale'].includes(chicken.weight_source)
  );
  const oilIsAllUser = chickens.every((chicken) => chicken.display_oil_ml == null || chicken.oil_source === 'user');

  const states = chickens.map((chicken) => healthState(chicken).key);
  const healthy = states.filter((key) => key === 'clear').length;
  const notHealthy = states.filter((key) => key === 'concern').length;
  const unclear = states.filter((key) => key === 'unclear').length;

  return (
    <dl className="grid grid-cols-2 gap-px overflow-hidden rounded-xl border border-line bg-line shadow-card">
      <Stat label="Chickens">{chickens.length}</Stat>
      <Stat label="Health" note={unclear ? `${unclear} unclear` : undefined}>
        <span className="text-sage-dark">{healthy}</span>
        <span className="text-sm font-medium text-muted"> healthy</span>
        {notHealthy > 0 && (
          <>
            <span className="text-muted"> · </span>
            <span className="text-critical">{notHealthy}</span>
            <span className="text-sm font-medium text-muted"> not healthy</span>
          </>
        )}
      </Stat>
      <Stat
        label="Total weight"
        note={someWeightMissing ? 'Known weights only.' : undefined}
      >
        {hasWeight ? (
          <>
            {weightIsAllUser ? '' : '~'}
            {totalWeight}
            <span className="ml-1 text-sm font-medium text-muted">kg</span>
          </>
        ) : (
          <span className="text-sm font-medium text-muted">Not available</span>
        )}
      </Stat>
      <Stat label="Oil (est.)" note={`${marketReadyCount} of ${chickens.length} market ready`}>
        {hasOil ? (
          <>
            {oilIsAllUser ? oneDecimal(totalOilMl) : (formatWholeEstimate(totalOilMl) ?? '0')}
            <span className="ml-1 text-sm font-medium text-muted">mL</span>
          </>
        ) : (
          <span className="text-sm font-medium text-muted">Not estimated</span>
        )}
      </Stat>
    </dl>
  );
}
