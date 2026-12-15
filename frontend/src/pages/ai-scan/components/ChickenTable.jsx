import { Fragment, useState } from 'react';
import { MdExpandLess, MdExpandMore } from 'react-icons/md';

import { ProtectedImage } from '../../../components/index';
import ChickenDetails from './ChickenDetails';
import HealthBadge from './HealthBadge';
import { figuresOf, NOT_AVAILABLE } from './chickenFigures';

const muted = <span className="text-muted">{NOT_AVAILABLE}</span>;

// The photo this chicken's result was measured from, so a result can be matched to the bird it describes.
// Shown only when a crop was saved for it; never generated or borrowed from another chicken.
function CropThumb({ chicken, name }) {
  if (!chicken.chicken_image_id) return null;
  return (
    <span className="block h-10 w-10 shrink-0 overflow-hidden rounded-md border border-line bg-cream-deep">
      <ProtectedImage
        src={`/api/chicken-images/${chicken.chicken_image_id}/file?size=thumb`}
        alt={`Photo of ${name}`}
        unavailableLabel={`Photo of ${name} unavailable`}
      />
    </span>
  );
}

function Toggle({ open, onClick, controls, label }) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-expanded={open}
      aria-controls={controls}
      aria-label={`${open ? 'Show less' : 'Show more'} for ${label}`}
      className="inline-flex min-h-9 items-center gap-0.5 rounded-lg px-2 text-xs font-semibold text-sage-dark transition-colors hover:bg-cream-deep"
    >
      {open ? 'Show Less' : 'Show More'}
      {open ? <MdExpandLess className="text-base" aria-hidden="true" /> : <MdExpandMore className="text-base" aria-hidden="true" />}
    </button>
  );
}

function OilText({ f }) {
  if (!f.oil) return muted;
  return (
    <>
      {f.oil}
      {f.oilExperimental && <span className="ml-1 text-[11px] font-medium text-warn">Experimental</span>}
    </>
  );
}

// Desktop: a compact table. Phones: stacked rows. Both expand to the same details, and both keep every
// chicken tied to its own result (rows are keyed by the chicken, never by position alone).
export default function ChickenTable({ chickens, onMeasurementSaved }) {
  const [openKey, setOpenKey] = useState(null);
  const keyOf = (chicken, index) => String(chicken.detected_chicken_id ?? chicken.tracking_id ?? index);

  return (
    <div className="overflow-hidden rounded-xl border border-line bg-paper shadow-card">
      {/* Desktop and tablet */}
      <div className="hidden md:block">
        <table className="data-table">
          <thead>
            <tr>
              <th scope="col">Chicken</th>
              <th scope="col" className="num">Weight</th>
              <th scope="col" className="num">Fat (est.)</th>
              <th scope="col" className="num">Oil (est.)</th>
              <th scope="col">Health</th>
              <th scope="col"><span className="sr-only">Details</span></th>
            </tr>
          </thead>
          <tbody>
            {chickens.map((chicken, index) => {
              const f = figuresOf(chicken);
              const key = keyOf(chicken, index);
              const open = openKey === key;
              return (
                <Fragment key={key}>
                  <tr className={open ? 'bg-cream-deep/40' : ''}>
                    <td className="whitespace-nowrap font-medium text-ink">
                      <span className="flex items-center gap-2.5">
                        <CropThumb chicken={chicken} name={f.name} />
                        {f.name}
                      </span>
                    </td>
                    <td className="num">{f.weight ?? muted}</td>
                    <td className="num">{f.fat ?? muted}</td>
                    <td className="num"><OilText f={f} /></td>
                    <td>
                      <HealthBadge health={f.health} size="sm" />
                      {(f.concern || f.health.detail) && (
                        <p className="mt-0.5 max-w-[16rem] text-xs text-muted">{f.concern ?? f.health.detail}</p>
                      )}
                    </td>
                    <td className="text-right">
                      <Toggle open={open} onClick={() => setOpenKey(open ? null : key)} controls={`chicken-${key}`} label={f.name} />
                    </td>
                  </tr>
                  {open && (
                    <tr>
                      <td colSpan={6} className="bg-cream-deep/30 !px-4 !py-4">
                        <div id={`chicken-${key}`} className="max-w-3xl">
                          <ChickenDetails chicken={chicken} onMeasurementSaved={onMeasurementSaved} />
                        </div>
                      </td>
                    </tr>
                  )}
                </Fragment>
              );
            })}
          </tbody>
        </table>
      </div>

      {/* Phones */}
      <ul className="divide-y divide-line md:hidden">
        {chickens.map((chicken, index) => {
          const f = figuresOf(chicken);
          const key = keyOf(chicken, index);
          const open = openKey === key;
          return (
            <li key={key} className="px-4 py-3">
              <div className="flex items-center justify-between gap-3">
                <span className="flex items-center gap-2.5 text-[13px] font-semibold text-ink">
                  <CropThumb chicken={chicken} name={f.name} />
                  {f.name}
                </span>
                <HealthBadge health={f.health} size="sm" />
              </div>
              {(f.concern || f.health.detail) && (
                <p className="mt-0.5 text-xs text-muted">{f.concern ?? f.health.detail}</p>
              )}
              <dl className="mt-2 grid grid-cols-3 gap-2 text-[13px]">
                <div>
                  <dt className="text-xs text-muted">Weight</dt>
                  <dd className="tabular-nums text-ink">{f.weight ?? muted}</dd>
                </div>
                <div>
                  <dt className="text-xs text-muted">Fat (est.)</dt>
                  <dd className="tabular-nums text-ink">{f.fat ?? muted}</dd>
                </div>
                <div>
                  <dt className="text-xs text-muted">Oil (est.)</dt>
                  <dd className="tabular-nums text-ink"><OilText f={f} /></dd>
                </div>
              </dl>
              <div className="-ml-2 mt-1">
                <Toggle open={open} onClick={() => setOpenKey(open ? null : key)} controls={`chicken-m-${key}`} label={f.name} />
              </div>
              {open && (
                <div id={`chicken-m-${key}`} className="mt-2 border-t border-line pt-3">
                  <ChickenDetails chicken={chicken} onMeasurementSaved={onMeasurementSaved} />
                </div>
              )}
            </li>
          );
        })}
      </ul>
    </div>
  );
}
