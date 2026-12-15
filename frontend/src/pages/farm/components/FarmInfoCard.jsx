import { MdAgriculture } from 'react-icons/md';

import Surface from '../../../components/app/Surface';
import { Badge } from '../../../components/index';
import { thumbnailSrc } from '../../../utils/thumbnailSrc';

// Compact farm profile: photo, name and two facts. No stat cards.
export default function FarmInfoCard({ farmName, location, capacity, imageUrl, isActive = false }) {
  return (
    <Surface className="flex items-center gap-4">
      <span className="flex h-16 w-16 shrink-0 items-center justify-center overflow-hidden rounded-lg border border-line bg-cream-deep text-sage-dark sm:h-20 sm:w-20">
        {imageUrl ? (
          <img alt={`${farmName || 'Farm'} photo`} className="h-full w-full object-cover" src={thumbnailSrc(imageUrl)} />
        ) : (
          <MdAgriculture className="text-3xl" aria-hidden="true" />
        )}
      </span>

      <div className="min-w-0 flex-1">
        <div className="flex flex-wrap items-center gap-2">
          <h2 className="break-words text-base font-semibold text-ink">{farmName || 'Unnamed farm'}</h2>
          {isActive && (
            <Badge tone="success" size="sm">
              Used for scans
            </Badge>
          )}
        </div>
        <dl className="mt-2 grid grid-cols-1 gap-x-6 gap-y-1 text-[13px] sm:grid-cols-2">
          <div className="flex gap-2">
            <dt className="text-muted">Location</dt>
            <dd className="min-w-0 break-words font-medium text-ink">{location || 'No location'}</dd>
          </div>
          <div className="flex gap-2">
            <dt className="text-muted">Capacity</dt>
            <dd className="font-medium tabular-nums text-ink">
              {capacity != null ? `${Number(capacity).toLocaleString()} chickens` : 'Not specified'}
            </dd>
          </div>
        </dl>
      </div>
    </Surface>
  );
}
