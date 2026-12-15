import { Segmented } from '../../../components/index';
import { SCAN_MODES } from '../utils/scanStatus';

// Single vs multiple chicken scan.
export default function ScanModeSelector({ mode, onChange, disabled = false }) {
  return (
    <Segmented
      label="Chickens"
      className="mx-auto mb-5 w-full max-w-3xl"
      value={mode}
      onChange={onChange}
      disabled={disabled}
      options={Object.values(SCAN_MODES).map((option) => ({
        value: option.id,
        label: option.short,
        hint: option.description,
      }))}
    />
  );
}
