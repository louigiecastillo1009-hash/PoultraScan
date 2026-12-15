import { useState } from 'react';
import { Link } from 'react-router-dom';
import { MdAdd, MdHistory } from 'react-icons/md';

import { Button, EmptyState, Notice, PageHeader, PoultryScanLoader, Surface } from '../../../components/index';
import { useScanHistory } from '../hooks/useScanHistory';
import { FilterBar, Pagination, ScanCard, ScanDetailModal, ScanPhotoPreview, ScanRow } from '../components/index';

export default function ScanHistory() {
  const [selectedScan, setSelectedScan] = useState(null);
  const [previewScan, setPreviewScan] = useState(null);
  const {
    scans,
    page,
    hasMore,
    loading,
    error,
    filters,
    updateFilters,
    nextPage,
    prevPage,
    removeScan,
    refetch,
  } = useScanHistory();

  const filtered = Boolean(filters.search || filters.farmId || filters.dateFrom || filters.dateTo);

  return (
    <div className="flex flex-col gap-4">
      <PageHeader
        title="Scan History"
        actions={
          <Button as={Link} to="/scan">
            <MdAdd className="text-lg" aria-hidden="true" />
            New scan
          </Button>
        }
      />

      <FilterBar filters={filters} onChange={updateFilters} />

      {error && (
        <Notice
          tone="error"
          title="Unable to load history."
          action={
            <Button variant="danger-ghost" size="sm" onClick={refetch}>
              Retry
            </Button>
          }
        />
      )}

      <Surface padding="none" className="overflow-hidden">
        {loading ? (
          <div className="py-16">
            <PoultryScanLoader label="Loading…" />
          </div>
        ) : scans.length === 0 ? (
          <EmptyState
            icon={MdHistory}
            title={filtered ? 'No results found.' : 'No scans yet.'}
            description={filtered ? 'Try different filters.' : 'Start your first scan.'}
            action={
              !filtered && (
                <Button as={Link} to="/scan">
                  Scan
                </Button>
              )
            }
          />
        ) : (
          <>
            <div className="hidden overflow-x-auto md:block">
              <table className="data-table">
                <thead>
                  <tr>
                    <th scope="col">Date</th>
                    <th scope="col">Farm</th>
                    <th scope="col" className="num">Chickens</th>
                    <th scope="col">Health</th>
                    <th scope="col" className="hidden lg:table-cell">Market ready</th>
                    <th scope="col">Status</th>
                    <th scope="col"><span className="sr-only">Actions</span></th>
                  </tr>
                </thead>
                <tbody>
                  {scans.map((scan) => (
                    <ScanRow key={scan.summary_id} scan={scan} onDelete={removeScan} onView={setSelectedScan} onPreview={setPreviewScan} />
                  ))}
                </tbody>
              </table>
            </div>

            <ul className="divide-y divide-line md:hidden">
              {scans.map((scan) => (
                <ScanCard key={scan.summary_id} scan={scan} onDelete={removeScan} onView={setSelectedScan} onPreview={setPreviewScan} />
              ))}
            </ul>

            <Pagination page={page} hasMore={hasMore} onPrev={prevPage} onNext={nextPage} count={scans.length} />
          </>
        )}
      </Surface>

      {previewScan && (
        <ScanPhotoPreview
          scan={previewScan}
          onClose={() => setPreviewScan(null)}
          onViewDetails={(scan) => {
            setPreviewScan(null);
            setSelectedScan(scan);
          }}
        />
      )}

      <ScanDetailModal scan={selectedScan} onClose={() => setSelectedScan(null)} />
    </div>
  );
}
