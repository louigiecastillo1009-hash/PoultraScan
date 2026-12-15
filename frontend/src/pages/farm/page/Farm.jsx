import { useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { MdAgriculture, MdDeleteOutline, MdEdit, MdRefresh } from 'react-icons/md';

import { useFarm } from '../hooks/useFarm';
import { useSaveFarm } from '../hooks/useCreateFarm';
import { useActiveFarm } from '../../../context/activeFarmContext';
import { deleteFarm } from '../api/farmApi';
import { DeleteFarmModal, EditFarmModal, FarmInfoCard, RecentScansTable } from '../components/index';
import { Button, EmptyState, Notice, PageHeader, PoultryScanLoader } from '../../../components/index';

export default function FarmDetails() {
  const { farmId } = useParams();
  const navigate = useNavigate();
  const { activeFarmId } = useActiveFarm();

  const [editOpen, setEditOpen] = useState(false);
  const [deleteOpen, setDeleteOpen] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [deleteError, setDeleteError] = useState(null);

  const { farm, loading, error, refetch } = useFarm(farmId);
  const { save, loading: saving, error: saveError } = useSaveFarm();

  const handleOpenModal = () => {
    setEditOpen(true);
  };

  const handleSaveFarm = async (data) => {
    try {
      await save(data, farm?.id);
      setEditOpen(false);
      refetch();
    } catch {
      // saveError already set by the hook; modal stays open so user sees it
    }
  };

  const handleDeleteFarm = async () => {
    setDeleting(true);
    setDeleteError(null);
    try {
      await deleteFarm(farm.id);
      navigate('/farm');
    } catch (err) {
      setDeleteError(err.message || 'Couldn’t delete the farm. Try again.');
    } finally {
      setDeleting(false);
    }
  };

  return (
    <div className="flex flex-col gap-4">
      <PageHeader
        backTo="/farm"
        backLabel="Farms"
        title={farm?.farm_name || 'Farm'}
        actions={
          <>
            <Button variant="secondary" onClick={handleOpenModal}>
              <MdEdit className="text-lg" aria-hidden="true" />
              {farm ? 'Edit' : 'Add farm'}
            </Button>
            {farm && (
              <Button variant="danger-ghost" onClick={() => setDeleteOpen(true)}>
                <MdDeleteOutline className="text-lg" aria-hidden="true" />
                Delete
              </Button>
            )}
          </>
        }
      />

      {loading && (
        <div className="flex flex-col items-center justify-center rounded-xl border border-line bg-paper py-16">
          <PoultryScanLoader size={40} label="Loading…" />
        </div>
      )}

      {error && !loading && (
        <Notice
          tone="error"
          title="Unable to load this farm."
          action={
            <div className="flex flex-wrap gap-2">
              <Button variant="danger-ghost" size="sm" onClick={refetch}>
                <MdRefresh className="text-base" aria-hidden="true" />
                Retry
              </Button>
              <Button variant="ghost" size="sm" onClick={() => navigate('/farm')}>
                Back to farms
              </Button>
            </div>
          }
        >
          {error}
        </Notice>
      )}

      {!loading && !error && farm && (
        <>
          <FarmInfoCard
            farmName={farm.farm_name}
            location={farm.location}
            capacity={farm.capacity}
            imageUrl={farm.image_url}
            isActive={farm.id === activeFarmId}
          />

          <RecentScansTable farmId={farm.id} farmName={farm.farm_name} location={farm.location} />
        </>
      )}

      {!loading && !error && !farm && (
        <EmptyState
          icon={MdAgriculture}
          title="No farm yet."
          description="Add a farm to save scans."
          action={
            <Button onClick={handleOpenModal}>
              <MdAgriculture className="text-lg" aria-hidden="true" />
              Add farm
            </Button>
          }
        />
      )}

      {editOpen && (
        <EditFarmModal
          farm={farm}
          onClose={() => setEditOpen(false)}
          onSave={handleSaveFarm}
          saving={saving}
          error={saveError}
        />
      )}

      {deleteOpen && farm && (
        <DeleteFarmModal
          farmName={farm.farm_name}
          onClose={() => setDeleteOpen(false)}
          onConfirm={handleDeleteFarm}
          deleting={deleting}
          error={deleteError}
        />
      )}
    </div>
  );
}
