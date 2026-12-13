import { GiChicken } from 'react-icons/gi';
import { MdInfoOutline } from 'react-icons/md';

import { Surface } from '../../../components/index';
import { formatWholeEstimate, oneDecimal } from '../../../utils/scanPresentation';

export default function TotalsFooter({
  chickens,
  totalWeight,
  totalOilMl,
  marketReadyCount = 0,
  totalDetected,
}) {
  const excluded = totalDetected != null ? Math.max(0, totalDetected - chickens.length) : 0;
  const hasWeight = chickens.some((chicken) => chicken.display_weight != null);
  const hasOil = chickens.some((chicken) => chicken.display_oil_ml != null);
  const someWeightMissing = hasWeight && chickens.some((chicken) => chicken.display_weight == null);
  const weightIsAllUser = chickens.every(
    (chicken) => chicken.display_weight == null || ['user', 'scale'].includes(chicken.weight_source)
  );
  const oilIsAllUser = chickens.every(
    (chicken) => chicken.display_oil_ml == null || chicken.oil_source === 'user'
  );

  return (
    <Surface padding="none" className="overflow-hidden">
      <div className="flex items-center justify-between gap-3 border-b border-ink/10 px-5 py-4">
        <div className="flex items-center gap-3">
          <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-sage-soft text-sage-dark">
            <GiChicken className="text-lg" aria-hidden="true" />
          </span>
          <div>
            <h2 className="font-display text-[1.15rem] font-medium tracking-[-0.02em] text-ink">
              Flock Summary
            </h2>
            <p className="mt-0.5 text-[11px] text-muted">
              {excluded > 0
                ? `${chickens.length} of ${totalDetected} detected chickens included; ${excluded} excluded (need another scan)`
                : `${chickens.length} ${chickens.length === 1 ? 'chicken' : 'chickens'} scanned in this run`}
            </p>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 divide-y divide-ink/10 sm:grid-cols-3 sm:divide-x sm:divide-y-0">
        <div className="px-5 py-4 sm:py-5">
          <p className="text-[9px] font-bold uppercase tracking-[0.14em] text-olive">
            Weight
          </p>
          <p className="mt-1.5 font-display text-[1.8rem] font-medium leading-none text-ink">
            {hasWeight ? `${weightIsAllUser ? '' : '~'}${totalWeight}` : 'Estimate unavailable'}
            {hasWeight && (
              <span className="ml-1 text-[12px] font-medium text-muted">kg</span>
            )}
          </p>
          {someWeightMissing && (
            <p className="mt-1 text-[10.5px] text-muted">
              Some chickens had no supported weight; the total covers known weights only.
            </p>
          )}
        </div>
        <div className="px-5 py-4 sm:py-5">
          <p className="flex items-center gap-1 whitespace-nowrap text-[9px] font-bold uppercase tracking-[0.14em] text-olive">
            Oil (Est.)
            <MdInfoOutline
              className="cursor-help text-xs text-muted"
              title="Estimated from research data using each chicken's weight; chickens outside the studied weight range are not included. Actual extraction results may vary."
            />
          </p>
          <p className="mt-1.5 font-display text-[1.8rem] font-medium leading-none text-ink">
            {hasOil ? `${oilIsAllUser ? '' : '~'}${oilIsAllUser ? oneDecimal(totalOilMl) : (formatWholeEstimate(totalOilMl) ?? '0')}` : 'Not estimated'}
            {hasOil && (
              <span className="ml-1 text-[12px] font-medium text-muted">mL</span>
            )}
          </p>
        </div>
        <div className="px-5 py-4 sm:py-5">
          <p className="text-[9px] font-bold uppercase tracking-[0.14em] text-olive">
            Market Ready
          </p>
          <p className="mt-1.5 font-display text-[1.8rem] font-medium leading-none text-ink">
            {marketReadyCount}
            <span className="ml-1 text-[12px] font-medium text-muted">of {chickens.length}</span>
          </p>
          <p className="mt-2 text-xs text-muted">
            Based on estimated or entered weight. Age and food safety are not verified.
          </p>
        </div>
      </div>
    </Surface>
  );
}
