import { useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { MdAdd, MdAgriculture, MdClose, MdRefresh, MdSearch } from 'react-icons/md';

import { useFarms } from '../hooks/useFarms';
import { useSaveFarm } from '../hooks/useCreateFarm';
import { useActiveFarm } from '../../../context/activeFarmContext';
import { Button, EmptyState, Notice, PageHeader, Surface } from '../../../components/index';

import { EditFarmModal, FarmCard } from '../components/index';
import { FarmRow } from '../components/FarmCard';

export default function FarmsList() {
  const navigate = useNavigate();

  const [addOpen, setAddOpen] = useState(false);
  const [query, setQuery] = useState('');

  const { farms, loading, error, refetch } = useFarms();
  const { save, loading: saving, error: saveError } = useSaveFarm();
  const { activeFarmId, setActiveFarmId } = useActiveFarm();

  const totalCapacity = farms?.reduce((sum, farm) => sum + (Number(farm.capacity) || 0), 0) ?? 0;
  const activeFarm = farms?.find((farm) => farm.id === activeFarmId);

  const filteredFarms = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return farms;
    return farms?.filter(
      (farm) => farm.farm_name?.toLowerCase().includes(q) || farm.location?.toLowerCase().includes(q)
    );
  }, [farms, query]);

  const handleAddFarm = async (data) => {
    try {
      await save(data, null);
      setAddOpen(false);
      refetch();
    } catch {
      // saveError already set by the hook; modal stays open so user sees it
    }
  };

  const hasFarms = farms?.length > 0;

  // One summary line instead of stat cards. Only real values from the farm list.
  const summary = hasFarms
    ? `${farms.length} ${farms.length === 1 ? 'farm' : 'farms'} · ${totalCapacity.toLocaleString()} chickens capacity${
        activeFarm ? ` · Scans save to ${activeFarm.farm_name}` : ''
      }`
    : undefined;

  return (
    <div className="flex flex-col gap-4">
      <PageHeader
        title="Farms"
        description={loading ? undefined : summary}
        actions={
          <Button onClick={() => setAddOpen(true)}>
            <MdAdd className="text-lg" aria-hidden="true" />
            Add farm
          </Button>
        }
      />

      {hasFarms && (
        <div className="relative w-full sm:max-w-xs">
          <MdSearch
            className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-lg text-muted"
            aria-hidden="true"
          />
          <input
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search farms"
            aria-label="Search farms"
            className="input-field pl-10 pr-10 [&::-webkit-search-cancel-button]:hidden"
          />
          {query && (
            <button
              type="button"
              onClick={() => setQuery('')}
              aria-label="Clear search"
              className="absolute right-1.5 top-1/2 flex h-8 w-8 -translate-y-1/2 items-center justify-center rounded-lg text-muted hover:bg-cream-deep hover:text-ink"
            >
              <MdClose className="text-base" aria-hidden="true" />
            </button>
          )}
        </div>
      )}

      {loading && (
        <div role="status" aria-label="Loading" className="flex flex-col gap-3">
          {[...Array(3)].map((_, index) => (
            <div key={index} className="skeleton h-14" />
          ))}
        </div>
      )}

      {error && !loading && (
        <Notice
          tone="error"
          title="Unable to load farms."
          action={
            <Button variant="danger-ghost" size="sm" onClick={refetch}>
              <MdRefresh className="text-base" aria-hidden="true" />
              Retry
            </Button>
          }
        >
          {error}
        </Notice>
      )}

      {!loading && !error && hasFarms && filteredFarms?.length > 0 && (
        <Surface padding="none" className="overflow-hidden">
          <div className="hidden md:block">
            <table className="data-table">
              <thead>
                <tr>
                  <th scope="col">Farm</th>
                  <th scope="col">Location</th>
                  <th scope="col" className="num">
                    Capacity
                  </th>
                  <th scope="col">
                    <span className="sr-only">Use for scans</span>
                  </th>
                  <th scope="col">
                    <span className="sr-only">Open</span>
                  </th>
                </tr>
              </thead>
              <tbody>
                {filteredFarms.map((farm) => (
                  <FarmRow
                    key={farm.id}
                    farm={farm}
                    isActive={farm.id === activeFarmId}
                    onSelectActive={() => setActiveFarmId(farm.id)}
                    onOpenDetails={() => navigate(`/farm/${farm.id}`)}
                  />
                ))}
              </tbody>
            </table>
          </div>
          <ul className="divide-y divide-line md:hidden">
            {filteredFarms.map((farm) => (
              <FarmCard
                key={farm.id}
                farm={farm}
                isActive={farm.id === activeFarmId}
                onSelectActive={() => setActiveFarmId(farm.id)}
                onOpenDetails={() => navigate(`/farm/${farm.id}`)}
              />
            ))}
          </ul>
        </Surface>
      )}

      {!loading && !error && hasFarms && filteredFarms?.length === 0 && (
        <EmptyState
          icon={MdSearch}
          title="No results found."
          description="Try another name or location."
          action={
            <Button variant="secondary" size="sm" onClick={() => setQuery('')}>
              Clear search
            </Button>
          }
        />
      )}

      {!loading && !error && !hasFarms && (
        <EmptyState
          icon={MdAgriculture}
          title="No farms yet."
          description="Add a farm to start saving scans."
          action={
            <Button onClick={() => setAddOpen(true)}>
              <MdAdd className="text-lg" aria-hidden="true" />
              Add farm
            </Button>
          }
        />
      )}

      {addOpen && (
        <EditFarmModal
          farm={null}
          onClose={() => setAddOpen(false)}
          onSave={handleAddFarm}
          saving={saving}
          error={saveError}
        />
      )}
    </div>
  );
}
