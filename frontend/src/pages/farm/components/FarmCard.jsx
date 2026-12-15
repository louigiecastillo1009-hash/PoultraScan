import { MdAgriculture, MdCheckCircle, MdOutlineChevronRight } from 'react-icons/md';

import { Badge } from '../../../components/index';
import { thumbnailSrc } from '../../../utils/thumbnailSrc';

function Thumb({ farm }) {
  return (
    <span className="flex h-10 w-10 shrink-0 items-center justify-center overflow-hidden rounded-md border border-line bg-cream-deep text-sage-dark">
      {farm.image_url ? (
        <img
          alt=""
          className="h-full w-full object-cover"
          src={thumbnailSrc(farm.image_url)}
          loading="lazy"
          decoding="async"
        />
      ) : (
        <MdAgriculture className="text-xl" aria-hidden="true" />
      )}
    </span>
  );
}

function UseButton({ farm, isActive, onSelectActive }) {
  return isActive ? (
    <Badge tone="success" size="sm">
      <MdCheckCircle className="text-xs" aria-hidden="true" />
      Used for scans
    </Badge>
  ) : (
    <button
      type="button"
      onClick={onSelectActive}
      aria-label={`Use ${farm.farm_name} for new scans`}
      className="btn btn-secondary btn-sm"
    >
      Use for scans
    </button>
  );
}

const capacityOf = (farm) => (Number(farm.capacity) || 0).toLocaleString();

/** Desktop table row for one farm. */
export function FarmRow({ farm, isActive, onSelectActive, onOpenDetails }) {
  return (
    <tr>
      <td>
        <button
          type="button"
          onClick={onOpenDetails}
          aria-label={`View details for ${farm.farm_name}`}
          className="group flex items-center gap-3 rounded-lg text-left"
        >
          <Thumb farm={farm} />
          <span className="min-w-0 font-medium text-ink group-hover:underline">{farm.farm_name}</span>
        </button>
      </td>
      <td className="max-w-[260px] truncate text-soft">
        {farm.location || <span className="text-muted">No location</span>}
      </td>
      <td className="num">{capacityOf(farm)}</td>
      <td className="text-right">
        <UseButton farm={farm} isActive={isActive} onSelectActive={onSelectActive} />
      </td>
      <td className="w-10 text-right">
        <button
          type="button"
          onClick={onOpenDetails}
          aria-label={`Open ${farm.farm_name}`}
          className="inline-flex h-8 w-8 items-center justify-center rounded-lg text-muted hover:bg-cream-deep hover:text-ink"
        >
          <MdOutlineChevronRight className="text-xl" aria-hidden="true" />
        </button>
      </td>
    </tr>
  );
}

/** Phone list item for one farm. */
export default function FarmCard({ farm, isActive, onSelectActive, onOpenDetails }) {
  return (
    <li className="flex items-center gap-3 px-4 py-3">
      <button
        type="button"
        onClick={onOpenDetails}
        aria-label={`View details for ${farm.farm_name}`}
        className="flex min-w-0 flex-1 items-center gap-3 text-left"
      >
        <Thumb farm={farm} />
        <span className="min-w-0">
          <span className="block truncate text-[13px] font-semibold text-ink">{farm.farm_name}</span>
          <span className="block truncate text-xs text-muted">
            {farm.location || 'No location'} · {capacityOf(farm)} chickens
          </span>
        </span>
      </button>
      <UseButton farm={farm} isActive={isActive} onSelectActive={onSelectActive} />
    </li>
  );
}
