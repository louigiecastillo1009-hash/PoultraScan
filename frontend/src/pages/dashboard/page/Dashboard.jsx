import { Link } from 'react-router-dom';
import { MdCenterFocusStrong } from 'react-icons/md';

import { useDashboardStats } from '../hooks/useDashboard';
import { Button, Notice, PageHeader } from '../../../components/index';
import { AlertFeed, AnomalyChart, FarmHealthChart, MetricCard, ScanSummary } from '../components/index';

function formatOil(ml) {
  const value = Number(ml) || 0;
  if (value >= 1000) {
    return `${(value / 1000).toLocaleString(undefined, { maximumFractionDigits: 2 })} L`;
  }
  return `${value.toLocaleString(undefined, { maximumFractionDigits: 1 })} mL`;
}

export default function Dashboard() {
  const { stats, loading, error, refetch } = useDashboardStats();

  return (
    <div className="flex flex-col gap-5">
      <PageHeader
        title="Dashboard"
        actions={
          <Button as={Link} to="/scan">
            <MdCenterFocusStrong className="text-base" aria-hidden="true" />
            New scan
          </Button>
        }
      />

      {loading && (
        <div role="status" aria-label="Loading" className="flex flex-col gap-5">
          <div className="skeleton h-[84px]" />
          <div className="grid grid-cols-1 gap-5 lg:grid-cols-3">
            <div className="skeleton h-[300px] lg:col-span-2" />
            <div className="skeleton h-[300px]" />
          </div>
        </div>
      )}

      {error && !loading && (
        <Notice
          tone="error"
          title="Unable to load the dashboard."
          action={
            <Button variant="danger-ghost" size="sm" onClick={refetch}>
              Retry
            </Button>
          }
        />
      )}

      {!loading && !error && stats && (
        <>
          <section
            aria-label="Summary"
            className="grid grid-cols-2 gap-3 sm:grid-cols-3 sm:gap-4 lg:grid-cols-6"
          >
            <MetricCard label="Chickens scanned" value={stats.total_birds_detected.toLocaleString()} />
            <MetricCard label="Healthy" value={`${stats.healthy_percentage}%`} caption="of chickens scanned" />
            <MetricCard label="Not healthy" value={stats.anomalies_detected.toLocaleString()} />
            <MetricCard label="Scans" value={stats.total_scans.toLocaleString()} />
            <MetricCard label="Farms" value={stats.total_farms.toLocaleString()} />
            <MetricCard
              label="Estimated oil"
              value={formatOil(stats.total_oil_ml)}
              caption={
                stats.scans_with_oil
                  ? `Avg ${formatOil(stats.average_oil_per_scan_ml)} per scan`
                  : 'No estimates yet'
              }
            />
          </section>

          <div className="grid grid-cols-1 items-start gap-5 lg:grid-cols-3">
            <div className="lg:col-span-2">
              <ScanSummary recentScans={stats.recent_scans} />
            </div>
            <AlertFeed recentEvents={stats.recent_events} />
          </div>

          <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
            <FarmHealthChart farmHealthIndex={stats.farm_health_index} />
            <AnomalyChart
              diseaseBreakdown={stats.disease_breakdown}
              totalAnomalies={stats.anomalies_detected}
            />
          </div>
        </>
      )}
    </div>
  );
}
