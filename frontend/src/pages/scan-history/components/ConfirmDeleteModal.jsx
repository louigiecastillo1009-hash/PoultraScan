import { Button, ModalShell } from '../../../components/index';

export default function ConfirmDeleteModal({ open, onCancel, onConfirm, loading }) {
  return (
    <ModalShell
      open={open}
      onClose={onCancel}
      title="Delete this scan?"
      size="sm"
      footer={
        <div className="flex justify-end gap-2">
          <Button type="button" variant="secondary" onClick={onCancel} data-autofocus>
            Cancel
          </Button>
          <Button type="button" variant="danger" onClick={onConfirm} loading={loading}>
            Delete
          </Button>
        </div>
      }
    >
      <p className="text-[13px] leading-5 text-soft">
        The photo, health counts and chicken results will be removed. This can&apos;t be undone.
      </p>
    </ModalShell>
  );
}
