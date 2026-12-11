import { SCAN_MODES } from '../utils/scanStatus';

/** Two selectable cards (radio group) for Single vs Multiple chicken scan. */
export default function ScanModeSelector({ mode, onChange, disabled = false }) {
  return (
    <fieldset
      className="mx-auto mb-5 max-w-3xl"
      disabled={disabled}
      aria-describedby="scan-mode-current"
    >
      <legend className="mb-2 text-[9px] font-bold uppercase tracking-[0.14em] text-olive">
        Scan Mode
      </legend>
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2" role="radiogroup">
        {Object.values(SCAN_MODES).map((option) => {
          const selected = mode === option.id;
          return (
            <label
              key={option.id}
              className={`flex cursor-pointer flex-col gap-1 rounded-2xl border p-4 text-left transition-colors focus-within:ring-2 focus-within:ring-gold ${
                selected
                  ? 'border-sage-dark bg-sage-soft shadow-card'
                  : 'border-ink/10 bg-paper hover:bg-cream-deep/45'
              } ${disabled ? 'cursor-not-allowed opacity-60' : ''}`}
            >
              <input
                type="radio"
                name="scan-mode"
                value={option.id}
                checked={selected}
                onChange={() => onChange(option.id)}
                className="sr-only"
              />
              <span className="flex items-center gap-2 text-sm font-semibold text-ink">
                <span
                  aria-hidden="true"
                  className={`inline-block h-3.5 w-3.5 rounded-full border-2 ${
                    selected ? 'border-sage-dark bg-sage-dark' : 'border-ink/30'
                  }`}
                />
                {option.title}
                {selected && (
                  <span className="rounded-full bg-sage-dark px-2 py-0.5 text-[9px] font-bold uppercase tracking-wider text-white">
                    Selected
                  </span>
                )}
              </span>
              <span className="text-[12px] leading-5 text-soft">{option.description}</span>
            </label>
          );
        })}
      </div>
      <p id="scan-mode-current" className="mt-2 text-[11px] text-muted" aria-live="polite">
        Current mode: <strong>{SCAN_MODES[mode].short}</strong>
      </p>
    </fieldset>
  );
}
