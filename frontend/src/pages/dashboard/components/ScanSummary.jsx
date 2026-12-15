import { Link, useNavigate } from 'react-router-dom';
import { MdCenterFocusStrong } from 'react-icons/md';

import Badge from '../../../components/app/Badge';
import Button from '../../../components/app/Button';
import EmptyState from '../../../components/app/EmptyState';
import Surface from '../../../components/app/Surface';

const statusStyles = {
  COMPLETED: { tone: 'success', label: 'Completed' },
  PROCESSING: { tone: 'warning', label: 'Processing' },
  FAILED: { tone: 'danger', label: 'Failed' },
};

function formatDate(value) {
  if (!value) return '';
  return new Date(value).toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
}

export default function ScanSummary({ recentScans = [] }) {
  const navigate = useNavigate();

  return (
    <Surface padding="none" className="flex flex-col overflow-hidden">
      <div className="flex items-center justify-between gap-3 px-4 py-3 sm:px-5">
        <h2 className="text-[15px] font-semibold text-ink">Recent scans</h2>
        <Link
          to="/scan/history"
          className="text-xs font-semibold text-sage-dark transition-colors hover:text-ink"
        >
          View all
        </Link>
      </div>

      {recentScans.length === 0 ? (
        <EmptyState
          icon={MdCenterFocusStrong}
          title="No scans yet"
          description="Start your first scan."
          action={<Button size="sm" onClick={() => navigate('/scan')}>Scan</Button>}
        />
      ) : (
        <>
        <ul className="divide-y divide-line border-t border-line sm:hidden">
          {recentScans.map((scan) => {
            const status = statusStyles[scan.status] || statusStyles.PROCESSING;
            return (
              <li key={scan.summary_id} className="flex items-start justify-between gap-3 px-4 py-3">
                <div className="min-w-0">
                  <Link to={`/farm/${scan.farm_id}`} className="block truncate text-[13px] font-medium text-ink">
                    {scan.farm_name}
                  </Link>
                  <p className="mt-0.5 text-xs text-muted">
                    {formatDate(scan.started_at)} · {scan.total_detected ?? 0} {(scan.total_detected ?? 0) === 1 ? 'chicken' : 'chickens'}
                    {scan.diseased_count > 0 && (
                      <span className="font-semibold text-critical"> · {scan.diseased_count} not healthy</span>
                    )}
                  </p>
                </div>
                <Badge tone={status.tone} size="sm">{status.label}</Badge>
              </li>
            );
          })}
        </ul>
        <div className="hidden overflow-x-auto border-t border-line sm:block">
          <table className="data-table">
            <thead>
              <tr>
                <th scope="col">Farm</th>
                <th scope="col">Date</th>
                <th scope="col" className="num">Chickens</th>
                <th scope="col" className="num">Not healthy</th>
                <th scope="col">Status</th>
              </tr>
            </thead>
            <tbody>
              {recentScans.map((scan) => {
                const status = statusStyles[scan.status] || statusStyles.PROCESSING;
                return (
                  <tr key={scan.summary_id}>
                    <td className="max-w-[200px] truncate font-medium text-ink">
                      <Link to={`/farm/${scan.farm_id}`} className="hover:underline">
                        {scan.farm_name}
                      </Link>
                    </td>
                    <td className="whitespace-nowrap text-soft">{formatDate(scan.started_at)}</td>
                    <td className="num">{scan.total_detected ?? 0}</td>
                    <td className={`num ${scan.diseased_count > 0 ? 'font-semibold text-critical' : 'text-soft'}`}>
                      {scan.diseased_count ?? 0}
                    </td>
                    <td>
                      <Badge tone={status.tone} size="sm">{status.label}</Badge>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
        </>
      )}
    </Surface>
  );
}
