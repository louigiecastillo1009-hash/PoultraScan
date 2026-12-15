import { useState } from 'react';
import { MdDeleteOutline, MdOutlineVisibility } from 'react-icons/md';

import { ActionMenu } from '../../../components/index';
import { formatDateTime } from '../../../utils/formatDateTime';
import { ConfirmDeleteModal, HealthBreakdown, StatusBadge } from './index';
import { sourceLabel } from './ScanRow';
import ScanThumbnail from './ScanThumbnail';

// Phone layout of one history record: a compact row, tap to open, "…" for delete.
export default function ScanCard({ scan, onDelete, onView, onPreview }) {
  const { date, time } = formatDateTime(scan.started_at);
  const source = sourceLabel(scan);
  const [confirmOpen, setConfirmOpen] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const processing = scan.status === 'PROCESSING';

  const handleConfirmDelete = async () => {
    setDeleting(true);
    await onDelete(scan.summary_id);
    setDeleting(false);
    setConfirmOpen(false);
  };

  return (
    <li className="flex items-start gap-3 px-4 py-3">
      <ScanThumbnail scan={scan} label={`${scan.farm_name}, ${date} ${time}`} onPreview={onPreview} size="lg" />
      <button
        type="button"
        onClick={() => onView(scan)}
        disabled={processing}
        aria-label={`View scan for ${scan.farm_name}, ${date} ${time}`}
        className="min-w-0 flex-1 text-left disabled:cursor-not-allowed"
      >
        <span className="flex items-center justify-between gap-2">
          <span className="truncate text-[13px] font-semibold text-ink">{scan.farm_name}</span>
          <StatusBadge status={scan.status} />
        </span>
        <span className="mt-0.5 block text-xs text-muted">
          {date}, {time}
          {source && ` · ${source}`}
          {scan.total_detected != null && ` · ${scan.total_detected} ${scan.total_detected === 1 ? 'chicken' : 'chickens'}`}
        </span>
        <span className="mt-1 block">
          <HealthBreakdown healthy={scan.healthy_count} diseased={scan.diseased_count} total={scan.total_detected} />
        </span>
      </button>

      <ActionMenu
        label={`Actions for scan on ${date}`}
        items={[
          { label: 'View details', icon: MdOutlineVisibility, onSelect: () => onView(scan), disabled: processing },
          { label: 'Delete', icon: MdDeleteOutline, danger: true, onSelect: () => setConfirmOpen(true) },
        ]}
      />

      <ConfirmDeleteModal
        open={confirmOpen}
        onCancel={() => setConfirmOpen(false)}
        onConfirm={handleConfirmDelete}
        loading={deleting}
      />
    </li>
  );
}
