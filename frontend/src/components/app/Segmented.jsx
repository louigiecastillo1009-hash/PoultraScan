import { useId } from 'react';

// Compact choice control (2-3 options) built on native radios: arrow keys, focus and screen readers work for free.
// options: [{ value, label, hint?, disabled? }]
export default function Segmented({ label, value, onChange, options, disabled = false, className = '' }) {
  const name = useId();

  return (
    <fieldset className={`min-w-0 ${className}`} disabled={disabled}>
      {label && <legend className="mb-1.5 text-xs font-semibold text-soft">{label}</legend>}
      <div className="grid auto-cols-fr grid-flow-col gap-0.5 rounded-lg border border-line bg-cream-deep/70 p-0.5">
        {options.map((option) => {
          const selected = value === option.value;
          return (
            <label
              key={option.value}
              title={option.hint}
              className={`flex min-h-9 cursor-pointer items-center justify-center rounded-md px-3 py-1.5 text-center text-[13px] font-medium transition-colors has-[:focus-visible]:outline has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-sage ${
                selected ? 'bg-white text-ink shadow-card' : 'text-soft hover:text-ink'
              } ${option.disabled || disabled ? 'cursor-not-allowed opacity-50' : ''}`}
            >
              <input
                type="radio"
                name={name}
                value={option.value}
                checked={selected}
                disabled={option.disabled}
                onChange={() => onChange(option.value)}
                className="sr-only"
              />
              {option.label}
            </label>
          );
        })}
      </div>
    </fieldset>
  );
}
