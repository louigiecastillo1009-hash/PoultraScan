import { Button, ModalShell } from '../../../components/index';

export default function FarmRequiredModal({ onClose, onNavigate }) {
  return (
    <ModalShell
      open
      onClose={onClose}
      title="Select a farm"
      size="sm"
      footer={
        <div className="flex justify-end gap-2">
          <Button type="button" variant="secondary" onClick={onClose}>
            Cancel
          </Button>
          <Button type="button" onClick={onNavigate}>
            Go to farms
          </Button>
        </div>
      }
    >
      <p className="text-[13px] leading-5 text-soft">
        Select or add a farm before scanning. This farm may have been removed. Results are saved to the selected farm.
      </p>
    </ModalShell>
  );
}
