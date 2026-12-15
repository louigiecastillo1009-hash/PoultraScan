import { useState } from 'react';
import { MdDeleteOutline, MdHistory, MdOutlineVisibility, MdRefresh } from 'react-icons/md';

import { ActionMenu, Button, EmptyState, Notice } from '../../../components/index';
import Surface from '../../../components/app/Surface';
import { PoultryScanLoader } from '../../../components/ui';
import { useRecentScans } from '../hooks/useRecentScan';
import { deleteScanSession } from '../api/scanApi';
import ConfirmDeleteModal from '../../scan-history/components/ConfirmDeleteModal';
import ScanDetailModal from '../../scan-history/components/ScanDetailModal';
import ScanStatusBadge from './ScanStatusBadge';

function formatDate(value) {
  if (!value) return 'Not recorded';
  return new Date(value).toLocaleString(undefined, {
    month: 'short',
    day: 'numeric',
    hour: 'numeric',
    minute: '2-digit',
  });
}

function formatScanType(value) {
  if (!value) return 'Not recorded';
  const label = String(value).replaceAll('_', ' ').toLowerCase();
  return label.charAt(0).toUpperCase() + label.slice(1);
}

export default function RecentScansTable({ farmId, farmName = '', location = '' }) {
  const { scans, loading, error, refetch } = useRecentScans(farmId);
  const [viewing, setViewing] = useState(null);
  const [toDelete, setToDelete] = useState(null);
  const [deleting, setDeleting] = useState(false);
  const [deleteError, setDeleteError] = useState(null);

  // The detail window was built for history records; a session carries the same ids and dates.
  const asDetail = (scan) => ({
    scan_session_id: scan.id,
    farm_name: farmName,
    location,
    status: scan.status,
    scan_type: scan.scan_type,
    started_at: scan.started_at,
    finished_at: scan.finished_at,
  });

  const confirmDelete = async () => {
    setDeleting(true);
    setDeleteError(null);
    try {
      await deleteScanSession(toDelete.id);
      setToDelete(null);
      refetch();
    } catch (err) {
      setDeleteError(err.message || 'Couldn’t delete the scan. Try again.');
      setToDelete(null);
    } finally {
      setDeleting(false);
    }
  };

  const menuFor = (scan) => (
    <ActionMenu
      label={`Actions for scan on ${formatDate(scan.started_at)}`}
      items={[
        {
          label: 'View chickens',
          icon: MdOutlineVisibility,
          onSelect: () => setViewing(scan),
          disabled: scan.status === 'PROCESSING',
        },
        { label: 'Delete scan', icon: MdDeleteOutline, danger: true, onSelect: () => setToDelete(scan) },
      ]}
    />
  );

  return (
    <Surface padding="none" className="overflow-hidden">
      <div className="border-b border-line px-4 py-3">
        <h2 className="text-[15px] font-semibold text-ink">Recent scans</h2>
      </div>

      {deleteError && (
        <div className="border-b border-line p-4">
          <Notice tone="error" title={deleteError} />
        </div>
      )}

      {loading && (
        <div className="py-10">
          <PoultryScanLoader size={32} label="Loading…" />
        </div>
      )}

      {error && !loading && (
        <div className="p-4">
          <Notice
            tone="error"
            title="Unable to load scans."
            action={
              <Button variant="danger-ghost" size="sm" onClick={refetch}>
                <MdRefresh className="text-base" aria-hidden="true" />
                Retry
              </Button>
            }
          >
            {error}
          </Notice>
        </div>
      )}

      {!loading && !error && scans.length === 0 && (
        <EmptyState
          icon={MdHistory}
          title="No scans yet."
          description="Results for this farm appear here."
          className="border-0 bg-transparent"
        />
      )}

      {!loading && !error && scans.length > 0 && (
        <>
          <ul className="divide-y divide-line md:hidden">
            {scans.map((scan) => (
              <li key={scan.id} className="flex items-center justify-between gap-3 px-4 py-3">
                <div className="min-w-0">
                  <p className="text-[13px] font-medium text-ink">{formatDate(scan.started_at)}</p>
                  <p className="text-xs text-muted">{formatScanType(scan.scan_type)}</p>
                </div>
                <div className="flex shrink-0 items-center gap-1">
                  <ScanStatusBadge status={scan.status} />
                  {menuFor(scan)}
                </div>
              </li>
            ))}
          </ul>

          <div className="hidden md:block">
            <table className="data-table">
              <thead>
                <tr>
                  <th scope="col">Started</th>
                  <th scope="col">Type</th>
                  <th scope="col">Status</th>
                  <th scope="col">Finished</th>
                  <th scope="col">
                    <span className="sr-only">Actions</span>
                  </th>
                </tr>
              </thead>
              <tbody>
                {scans.map((scan) => (
                  <tr key={scan.id}>
                    <td className="whitespace-nowrap font-medium text-ink">{formatDate(scan.started_at)}</td>
                    <td className="text-soft">{formatScanType(scan.scan_type)}</td>
                    <td>
                      <ScanStatusBadge status={scan.status} />
                    </td>
                    <td className="whitespace-nowrap text-soft">{formatDate(scan.finished_at)}</td>
                    <td className="w-10 text-right">{menuFor(scan)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}

      {viewing && <ScanDetailModal scan={asDetail(viewing)} onClose={() => setViewing(null)} />}
      <ConfirmDeleteModal
        open={Boolean(toDelete)}
        onCancel={() => setToDelete(null)}
        onConfirm={confirmDelete}
        loading={deleting}
      />
    </Surface>
  );
}
