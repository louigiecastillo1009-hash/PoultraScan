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
    <details className="mx-auto mb-5 w-full max-w-3xl rounded-lg border border-line bg-paper">
      <summary className="flex min-h-10 cursor-pointer items-center justify-between gap-2 px-3 py-2 text-[13px] font-medium text-ink">
        <span>Signs you noticed (optional)</span>
        {selected.length > 0 && <span className="text-xs font-normal text-muted">{selected.length} selected</span>}
      </summary>
      <div className="border-t border-line px-3 py-3">
        <p className="text-xs text-muted">
          A photo cannot show these. They are recorded as farmer-reported, separate from what the camera sees.
        </p>
        <div className="mt-2 grid grid-cols-1 gap-x-4 gap-y-1 sm:grid-cols-2">
          {options.map((option) => (
            <label key={option.id} className="flex min-h-9 items-center gap-2 text-[13px] text-soft">
              <input
                type="checkbox"
                className="h-4 w-4 accent-[#4D6938]"
                checked={selected.includes(option.id)}
                disabled={disabled}
                onChange={() => toggle(option.id)}
              />
              {option.label}
            </label>
          ))}
        </div>
      </div>
    </details>
  );
}
