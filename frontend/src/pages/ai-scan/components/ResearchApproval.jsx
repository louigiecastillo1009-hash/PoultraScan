import { useCallback, useEffect, useMemo, useState } from 'react';

import { ResearchAPI } from '../../../api/researchApi';
import { Button, Surface } from '../../../components/index';

/**
 * Compact "Regression Data" section below the chicken results.
 * The backend collects eligible scale-labelled chickens automatically; the user only accepts or rejects them.
 * Nothing here accepts typed weights, and the screen never claims anything before the server confirms it.
 * Status wording stays modest: "Approved for training" is the user's approval of an eligible sample, not a
 * claim about the dataset. Research never affects the scan itself: any failure to load simply hides the section.
 */
function scaleText(sample) {
  return `${sample.label_source === 'user' ? 'Weight' : 'Scale reading'}: ${sample.label_kg} kg`;
}

// "Approved for training" is only said when the server says the sample can really train (verified weight and
// eligible). Any other accepted sample is simply kept for research.
function statusOf(sample) {
  if (sample.review_status === 'REJECTED') return { text: 'Rejected', className: 'text-muted' };
  if (sample.review_status === 'ACCEPTED' && sample.training_eligible !== false && sample.eligibility_status !== 'INELIGIBLE') {
    return { text: 'Approved for training', className: 'text-sage-dark' };
  }
  return { text: 'Saved for research', className: 'text-muted' };
}

export default function ResearchApproval({ chickens }) {
  const ids = useMemo(
    () => (chickens ?? []).map((c) => c.detected_chicken_id).filter((id) => Number.isInteger(id)),
    [chickens]
  );
  const idKey = ids.join(',');
  const [samples, setSamples] = useState([]);
  const [busyId, setBusyId] = useState(null);
  const [errorId, setErrorId] = useState(null);

  useEffect(() => {
    let cancelled = false;
    if (!ids.length) {
      setSamples([]);
      return undefined;
    }
    ResearchAPI.byChickens(ids)
      .then((data) => !cancelled && setSamples(data?.samples ?? []))
      .catch(() => !cancelled && setSamples([])); // research is optional: never disturb the scan results
    return () => {
      cancelled = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [idKey]);

  const review = useCallback(
    async (sample, decision) => {
      if (busyId !== null) return; // ignore repeated clicks while a request is running
      setBusyId(sample.id);
      setErrorId(null);
      try {
        const updated = await ResearchAPI.review(sample.id, decision);
        setSamples((prev) => prev.map((s) => (s.id === updated.id ? updated : s))); // only after the server confirmed
      } catch {
        setErrorId(sample.id);
      } finally {
        setBusyId(null);
      }
    },
    [busyId]
  );

  // Every completed scan can be accepted or rejected; the server decides what is actually eligible for training.
  const actionable = samples;
  if (!samples.length) return null;

  return (
    <Surface padding="none" aria-label="Regression data" className="overflow-hidden">
      <div className="border-b border-line px-4 py-3">
        <h3 className="text-[15px] font-semibold text-ink">Regression Data</h3>
        <p className="text-xs text-muted">Help improve future scans.</p>
      </div>
      <ul className="divide-y divide-line">
        {actionable.map((sample, index) => {
          const busy = busyId === sample.id;
          const status = statusOf(sample);
          return (
            <li key={sample.id} className="flex flex-col gap-2 px-4 py-3 sm:flex-row sm:items-center sm:justify-between">
              <div className="min-w-0 text-[13px] text-ink">
                <span className="font-medium">
                  {actionable.length > 1 ? `Chicken ${index + 1}` : 'Chicken'}
                  {sample.label_kg != null && <span className="font-normal text-soft"> · {scaleText(sample)}</span>}
                </span>
                <p className={`text-xs ${status.className}`}>{status.text}</p>
                {errorId === sample.id && (
                  <p role="alert" className="text-xs text-critical">
                    Could not save. Try again.
                  </p>
                )}
              </div>
              <div className="flex gap-2">
                {sample.review_status !== 'ACCEPTED' && (
                  <Button size="sm" loading={busy} disabled={busyId !== null} onClick={() => review(sample, 'ACCEPTED')}>
                    {sample.review_status === 'REJECTED' ? 'Undo' : 'Accept'}
                  </Button>
                )}
                {sample.review_status !== 'REJECTED' && (
                  <Button
                    variant="secondary"
                    size="sm"
                    loading={busy}
                    disabled={busyId !== null}
                    onClick={() => review(sample, 'REJECTED')}
                  >
                    {sample.review_status === 'ACCEPTED' ? 'Undo' : 'Reject'}
                  </Button>
                )}
              </div>
            </li>
          );
        })}
      </ul>
    </Surface>
  );
}
