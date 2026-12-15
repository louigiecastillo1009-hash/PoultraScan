import { useState } from 'react';
import { MdDeleteOutline, MdOutlineVisibility } from 'react-icons/md';

import { ActionMenu } from '../../../components/index';
import { thumbnailSrc } from '../../../utils/thumbnailSrc';
import { formatDateTime } from '../../../utils/formatDateTime';
import { ConfirmDeleteModal, HealthBreakdown, MarketReadyBar, StatusBadge } from './index';

export function sourceLabel(scan) {
  return scan.scan_type === 'WEBCAM' ? 'Camera' : scan.scan_type === 'UPLOAD' ? 'Upload' : null;
}

export default function ScanRow({ scan, onDelete, onView }) {
  const { date, time } = formatDateTime(scan.started_at);
  const src = thumbnailSrc(scan.thumbnail_url);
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
    <>
      <tr>
        <td>
          <button
            type="button"
            onClick={() => onView(scan)}
            disabled={processing}
            aria-label={`View scan for ${scan.farm_name}, ${date} ${time}`}
            className="group flex items-center gap-3 rounded-lg text-left disabled:cursor-not-allowed"
          >
            <span className="flex h-9 w-9 shrink-0 items-center justify-center overflow-hidden rounded-md border border-line bg-cream-deep">
              {src && <img className="h-full w-full object-cover" src={src} alt="" />}
            </span>
            <span className="min-w-0">
              <span className="block whitespace-nowrap font-medium text-ink group-hover:underline">{date}</span>
              <span className="block whitespace-nowrap text-xs text-muted">
                {time}
                {source && ` · ${source}`}
              </span>
            </span>
          </button>
        </td>
        <td className="max-w-[200px]">
          <span className="block truncate font-medium text-ink">{scan.farm_name}</span>
          <span className="block truncate text-xs text-muted">{scan.location}</span>
        </td>
        <td className="num">{scan.total_detected ?? <span className="text-muted">Not recorded</span>}</td>
        <td>
          <HealthBreakdown healthy={scan.healthy_count} diseased={scan.diseased_count} total={scan.total_detected} />
        </td>
        <td className="hidden lg:table-cell">
          <MarketReadyBar ready={scan.market_ready_count} total={scan.total_detected} />
        </td>
        <td className="whitespace-nowrap">
          <StatusBadge status={scan.status} />
        </td>
        <td className="text-right">
          <ActionMenu
            label={`Actions for scan on ${date}`}
            items={[
              { label: 'View details', icon: MdOutlineVisibility, onSelect: () => onView(scan), disabled: processing },
              { label: 'Delete', icon: MdDeleteOutline, danger: true, onSelect: () => setConfirmOpen(true) },
            ]}
          />
        </td>
      </tr>

      <ConfirmDeleteModal
        open={confirmOpen}
        onCancel={() => setConfirmOpen(false)}
        onConfirm={handleConfirmDelete}
        loading={deleting}
      />
    </>
  );
}
