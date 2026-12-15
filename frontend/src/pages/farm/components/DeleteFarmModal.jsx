import { Button, Notice } from '../../../components/index';
import FarmModalShell from './FarmModalShell';

export default function DeleteFarmModal({ farmName, onClose, onConfirm, deleting, error }) {
  return (
    <FarmModalShell
      title="Delete this farm?"
      onClose={onClose}
      size="sm"
      footer={
        <div className="flex flex-col gap-3">
          {error && <Notice tone="error" title={error} />}
          <div className="flex justify-end gap-2">
            <Button type="button" variant="secondary" onClick={onClose} data-autofocus>
              Cancel
            </Button>
            <Button type="button" variant="danger" onClick={onConfirm} loading={deleting}>
              Delete
            </Button>
          </div>
        </div>
      }
    >
      <p className="text-[13px] leading-5 text-soft">
        <span className="font-semibold text-ink">{farmName}</span> will be removed. This can&apos;t be undone, and its
        scan history will no longer be accessible.
      </p>
    </FarmModalShell>
  );
}
