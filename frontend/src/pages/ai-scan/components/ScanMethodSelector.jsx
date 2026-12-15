import { Segmented } from '../../../components/index';

const METHODS = [
  { value: 'quick', label: 'Quick (1 photo)', hint: 'Scan using one photo.' },
  { value: 'enhanced', label: 'Enhanced (2 photos)', hint: 'Use two photos for a more detailed result.' },
];

/** Quick (one photo) or Enhanced (two photos). Separate from Single / Multiple chicken scan. */
export default function ScanMethodSelector({ method, onChange, enhancedAvailable = true, disabled = false }) {
  return (
    <Segmented
      label="Scan type"
      className="mx-auto mb-5 w-full max-w-3xl"
      value={enhancedAvailable ? method : 'quick'}
      onChange={onChange}
      disabled={disabled}
      options={METHODS.map((option) =>
        option.value === 'enhanced' && !enhancedAvailable
          ? { ...option, disabled: true, hint: 'Available when scanning one chicken.' }
          : option
      )}
    />
  );
}
