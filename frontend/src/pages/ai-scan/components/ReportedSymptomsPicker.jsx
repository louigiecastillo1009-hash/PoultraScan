import { useEffect, useState } from 'react';

import { apiRequest } from '../../../api/apiClient';

/**
 * Optional farmer-reported signs (things a photo cannot show). They are sent
 * as vocabulary ids, stored apart from AI observations and labelled as
 * farmer-reported in results.
 */
export default function ReportedSymptomsPicker({ selected, onChange, disabled = false }) {
  const [options, setOptions] = useState([]);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    let cancelled = false;
    apiRequest('/api/scan/reportable-symptoms')
      .then((data) => !cancelled && setOptions(data))
      .catch(() => !cancelled && setFailed(true));
    return () => {
      cancelled = true;
    };
  }, []);

  if (failed || options.length === 0) return null; // optional feature: never blocks scanning

  const toggle = (id) =>
    onChange(selected.includes(id) ? selected.filter((value) => value !== id) : [...selected, id]);

  return (
    <details className="mx-auto mb-5 max-w-3xl rounded-2xl border border-ink/10 bg-paper p-4 shadow-card">
      <summary className="cursor-pointer text-sm font-medium text-ink">
        Signs you have noticed in the flock (optional)
        {selected.length > 0 && <span className="ml-2 text-xs text-muted">{selected.length} selected</span>}
      </summary>
      <p className="mt-2 text-xs text-muted">
        A photo cannot show these. They are recorded as farmer-reported and kept separate from what the
        camera observes.
      </p>
      <div className="mt-3 grid grid-cols-1 gap-2 sm:grid-cols-2">
        {options.map((option) => (
          <label key={option.id} className="flex items-center gap-2 text-sm text-soft">
            <input
              type="checkbox"
              checked={selected.includes(option.id)}
              disabled={disabled}
              onChange={() => toggle(option.id)}
            />
            {option.label}
          </label>
        ))}
      </div>
    </details>
  );
}
