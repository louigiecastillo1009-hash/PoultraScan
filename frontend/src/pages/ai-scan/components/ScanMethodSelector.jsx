const METHODS = [
  { id: 'quick', title: 'Quick Scan', description: 'Scan using one photo.' },
  { id: 'enhanced', title: 'Enhanced Scan', description: 'Use two photos for a more detailed result.' },
];

/** Quick (one photo) or Enhanced (two photos). Separate from Single / Multiple chicken scan. */
export default function ScanMethodSelector({ method, onChange, enhancedAvailable = true, disabled = false }) {
  return (
    <fieldset className="mx-auto mb-5 max-w-3xl" disabled={disabled}>
      <legend className="mb-2 text-[9px] font-bold uppercase tracking-[0.14em] text-olive">Scan type</legend>
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2" role="radiogroup">
        {METHODS.map((option) => {
          const off = option.id === 'enhanced' && !enhancedAvailable;
          const selected = method === option.id && !off;
          return (
            <label
              key={option.id}
              className={`flex flex-col gap-1 rounded-2xl border p-4 text-left transition-colors focus-within:ring-2 focus-within:ring-gold ${
                selected ? 'border-sage-dark bg-sage-soft shadow-card' : 'border-ink/10 bg-paper'
              } ${off || disabled ? 'cursor-not-allowed opacity-55' : 'cursor-pointer hover:bg-cream-deep/45'}`}
            >
              <input
                type="radio"
                name="scan-method"
                value={option.id}
                checked={selected}
                disabled={off}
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
              </span>
              <span className="text-[12px] leading-5 text-soft">
                {off ? 'Available when scanning one chicken.' : option.description}
              </span>
            </label>
          );
        })}
      </div>
    </fieldset>
  );
}
