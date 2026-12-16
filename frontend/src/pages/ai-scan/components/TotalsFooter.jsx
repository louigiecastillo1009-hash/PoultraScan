import { authoritativeFatG, formatWholeEstimate, healthState, oneDecimal } from '../../../utils/scanPresentation';

// "3 of 5 chickens": a partial total is never presented as a complete one.
export const coverageNote = (count, total) =>
  count === total ? `All ${total} chickens` : `${count} of ${total} chickens`;

function Stat({ label, children, note, wide }) {
  return (
    <div className={`min-w-0 bg-paper px-4 py-3${wide ? ' col-span-2' : ''}`}>
      <dt className="text-xs font-medium text-muted">{label}</dt>
      <dd className="mt-0.5 text-xl font-semibold leading-tight tabular-nums text-ink">{children}</dd>
      {note && <p className="mt-0.5 text-xs text-muted">{note}</p>}
    </div>
  );
}

// Totals for the scan, shown once at the top of the results. Same numbers and rules as before:
// totals cover only chickens with a value, and a total with no data says so instead of showing 0.
export default function TotalsFooter({ chickens, totalWeight, totalOilMl, marketReadyCount = 0, marketEstimated = false }) {
  const hasWeight = chickens.some((chicken) => chicken.display_weight != null);
  const hasOil = chickens.some((chicken) => chicken.display_oil_ml != null);
  const weightCount = chickens.filter((chicken) => chicken.display_weight != null).length;
  const oilCount = chickens.filter((chicken) => chicken.display_oil_ml != null).length;
  const fatValues = chickens.map(authoritativeFatG).filter((v) => v != null);
  const totalFatG = fatValues.reduce((a, b) => a + b, 0);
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
        note={hasWeight ? coverageNote(weightCount, chickens.length) : undefined}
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
      <Stat label="Fat (est.)" note={fatValues.length ? coverageNote(fatValues.length, chickens.length) : undefined}>
        {fatValues.length ? (
          <>
            {formatWholeEstimate(totalFatG) ?? '0'}
            <span className="ml-1 text-sm font-medium text-muted">g</span>
          </>
        ) : (
          <span className="text-sm font-medium text-muted">Not estimated</span>
        )}
      </Stat>
      <Stat
        wide
        label="Oil (est.)"
        note={`${hasOil ? `${coverageNote(oilCount, chickens.length)} · ` : ''}${marketReadyCount} of ${chickens.length} ${marketEstimated ? 'likely ready' : 'market ready'}`}
      >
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
