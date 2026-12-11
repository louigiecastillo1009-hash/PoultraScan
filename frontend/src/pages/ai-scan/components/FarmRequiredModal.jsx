import { MdAgriculture } from 'react-icons/md';

import { Button, ModalShell } from '../../../components/index';

export default function FarmRequiredModal({ onClose, onNavigate }) {
  return (
    <ModalShell
      open
      onClose={onClose}
      title="Select a Farm"
      description="This farm may have been removed."
      icon={<MdAgriculture className="text-lg" />}
      size="sm"
      footer={
        <div className="grid grid-cols-1 gap-2.5">
          <Button type="button" className="w-full" onClick={onNavigate}>
            Go to Farms
          </Button>
          <Button type="button" variant="secondary" className="w-full" onClick={onClose}>
            Cancel
          </Button>
        </div>
      }
    >
      <div className="rounded-2xl border border-ink/10 bg-cream-deep/45 p-4">
        <p className="text-[12.5px] leading-5 text-soft">
          Select or add a farm before scanning. Results are saved to the active farm.
        </p>
      </div>
    </ModalShell>
  );
}
