import { useState } from 'react';
import { apiRequest } from '../../../api/apiClient';
import { formatWholeEstimate } from '../../../utils/scanPresentation';

/**
 * Optional user correction for one chicken observation.
 * Weight and oil are saved on the observation, not on the AI prediction,
 * so the original estimate is never overwritten.
 */
export default function MeasurementEditor({ chicken, onSaved }) {
  const [open, setOpen] = useState(false);
  const [weight, setWeight] = useState(chicken.measured_weight_kg ?? '');
  const [oil, setOil] = useState(chicken.measured_oil_ml ?? '');
  const [fatG, setFatG] = useState(chicken.measured_fat_weight_g ?? '');
  const [oilG, setOilG] = useState(chicken.measured_oil_weight_g ?? '');
  const [distance, setDistance] = useState(chicken.camera_distance_cm ?? '');
  const [birdTag, setBirdTag] = useState(chicken.bird_tag ?? '');
  const [breed, setBreed] = useState(chicken.breed ?? '');
  const [age, setAge] = useState(chicken.age_days ?? '');
  const [notes, setNotes] = useState(chicken.research_notes ?? '');
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState('');
  // A weight AI read off a scale display in the photo. It is only a suggestion: it becomes the
  // chicken's weight only when the user reviews it and presses Save.
  const scale = chicken.health_screening?.scale_reading;
  const scaleNote = ['ANALOG_DETECTED', 'NOT_LEGIBLE', 'AMBIGUOUS', 'MULTIPLE_CHICKENS'].includes(scale?.status) ? scale.note : null;
  // A reading that passed the backend's automatic checks is already the chicken's weight: nothing to confirm.
  // Only an unselected suggestion (e.g. legacy scans) still offers the confirm button.
  const scaleSelected = chicken.weight_source === 'scale';
  const suggestedKg = scale?.status === 'SUGGESTED' && chicken.weight_source !== 'user' && !scaleSelected
    ? scale.suggested_weight_kg
    : null;

  const save = async (event, overrideWeight = null) => {
    event?.preventDefault?.();
    setBusy(true);
    setMessage('');
    try {
      const updated = await apiRequest(
        `/api/ai/chicken/${chicken.detected_chicken_id}/measurements`,
        {
          method: 'PATCH',
          body: JSON.stringify({
            measured_weight_kg: overrideWeight != null ? overrideWeight : weight === '' ? null : Number(weight),
            measured_oil_ml: oil === '' ? null : Number(oil),
            measured_fat_weight_g: fatG === '' ? null : Number(fatG),
            measured_oil_weight_g: oilG === '' ? null : Number(oilG),
            camera_distance_cm: distance === '' ? null : Number(distance),
            bird_tag: birdTag.trim() || null,
            breed: breed.trim() || null,
            age_days: age === '' ? null : Number(age),
            research_notes: notes.trim() || null,
          }),
        }
      );
      onSaved?.(updated);
      setMessage(
        updated.oil_yield_percent != null
          ? `Saved. Calculated oil yield: ${updated.oil_yield_percent}% (extracted oil / initial fat x 100).`
          : 'Saved. Actual weight is now used for oil and market readiness.'
      );
      setOpen(false);
    } catch (error) {
      setMessage(error.message || 'We couldn’t save that. Please try again.');
    } finally {
      setBusy(false);
    }
  };

  if (!open) {
    return (
      <div className="flex flex-col gap-1">
        <button
          type="button"
          onClick={() => {
            setWeight(chicken.measured_weight_kg ?? '');
            setOil(chicken.measured_oil_ml ?? '');
            setFatG(chicken.measured_fat_weight_g ?? '');
            setOilG(chicken.measured_oil_weight_g ?? '');
            setMessage('');
            setOpen(true);
          }}
          className="text-left text-[11px] font-semibold text-sage-dark underline"
        >
          {chicken.weight_source === 'user' || chicken.oil_source === 'user'
            ? 'Edit actual measurements'
            : scaleSelected
              ? 'Oil experiment & research details'
              : 'Add actual measurements'}
        </button>
        {suggestedKg != null && (
          <div className="rounded-xl border border-sage/40 bg-sage/10 p-2.5" role="group" aria-label="Scale reading">
            <p className="text-[12px] font-semibold text-ink">Scale reading: {scale?.approximate ? 'approximately ' : ''}{suggestedKg} kg</p>
            <p className="mt-0.5 text-[10.5px] text-muted">Check it against the scale, then confirm.</p>
            <div className="mt-2 flex flex-wrap gap-2">
              <button
                type="button"
                disabled={busy}
                onClick={() => {
                  setWeight(String(suggestedKg));
                  save(null, suggestedKg);
                }}
                className="min-h-9 rounded-full bg-olive px-3.5 text-[11.5px] font-semibold text-cream disabled:opacity-60"
              >
                {busy ? 'Saving…' : 'Use this weight'}
              </button>
              <button
                type="button"
                disabled={busy}
                onClick={() => {
                  setWeight(String(suggestedKg));
                  setOil(chicken.measured_oil_ml ?? '');
                  setFatG(chicken.measured_fat_weight_g ?? '');
                  setOilG(chicken.measured_oil_weight_g ?? '');
                  setMessage('');
                  setOpen(true);
                }}
                className="min-h-9 rounded-full border border-ink/20 px-3.5 text-[11.5px] font-semibold text-ink"
              >
                Edit weight
              </button>
            </div>
          </div>
        )}
        {scaleNote && <p className="text-[10.5px] text-muted">{scaleNote}</p>}
        {message && <p role="status" className="text-[10.5px] text-muted">{message}</p>}
      </div>
    );
  }

  return (
    <form onSubmit={save} className="rounded-xl border border-ink/10 bg-cream-deep/45 p-3">
      <p className="text-[10px] font-bold uppercase tracking-[0.12em] text-olive">
        Actual measurements (optional)
      </p>
      <p className="mt-1 text-[10.5px] text-muted">
        Enter a scale weight and/or measured oil. Blank fields remove your correction and
        fall back to the AI estimate.
        {suggestedKg != null && Number(weight) === suggestedKg
          ? ' This weight was read from the scale in the photo; compare it with the display before saving.'
          : ''}
      </p>
      <div className="mt-2 grid grid-cols-2 gap-2">
        <label className="text-[11px] text-soft">
          Weight (kg)
          <input
            type="number"
            min="0.001"
            max="99999"
            step="0.001"
            value={weight}
            disabled={busy}
            placeholder={chicken.estimated_weight != null ? `AI ~${chicken.estimated_weight}` : 'e.g. 2.4'}
            onChange={(event) => setWeight(event.target.value)}
            className="mt-0.5 block w-full rounded-lg border border-ink/15 bg-paper px-2 py-1 text-[12px]"
          />
        </label>
        <label className="text-[11px] text-soft">
          Oil yield (mL)
          <input
            type="number"
            min="0.001"
            max="999999"
            step="1"
            value={oil}
            disabled={busy}
            placeholder={chicken.estimated_oil_ml != null ? `AI ~${formatWholeEstimate(chicken.estimated_oil_ml) ?? ''}` : 'optional'}
            onChange={(event) => setOil(event.target.value)}
            className="mt-0.5 block w-full rounded-lg border border-ink/15 bg-paper px-2 py-1 text-[12px]"
          />
        </label>
      </div>
      <p className="mt-3 text-[10px] font-bold uppercase tracking-[0.12em] text-olive">
        Oil extraction experiment (optional)
      </p>
      <p className="mt-1 text-[10.5px] text-muted">
        Oil yield % is calculated only from two real measurements: initial fat weight and extracted
        oil weight, both in grams. It is not an estimate.
      </p>
      <div className="mt-2 grid grid-cols-2 gap-2">
        <label className="text-[11px] text-soft">
          Initial fat weight (g)
          <input
            type="number"
            min="0.001"
            step="0.001"
            value={fatG}
            disabled={busy}
            onChange={(event) => setFatG(event.target.value)}
            className="mt-0.5 block w-full rounded-lg border border-ink/15 bg-paper px-2 py-1 text-[12px]"
          />
        </label>
        <label className="text-[11px] text-soft">
          Extracted oil weight (g)
          <input
            type="number"
            min="0"
            step="0.001"
            value={oilG}
            disabled={busy}
            onChange={(event) => setOilG(event.target.value)}
            className="mt-0.5 block w-full rounded-lg border border-ink/15 bg-paper px-2 py-1 text-[12px]"
          />
        </label>
      </div>
      <details className="mt-3">
        <summary className="cursor-pointer text-[10px] font-bold uppercase tracking-[0.12em] text-olive">
          Research details (optional)
        </summary>
        <p className="mt-1 text-[10.5px] text-muted">
          Use the same bird ID for photos of the same chicken so the regression is tested on birds it has not seen.
        </p>
        <div className="mt-2 grid grid-cols-2 gap-2">
          <label className="text-[11px] text-soft">
            Bird ID
            <input type="text" maxLength={64} value={birdTag} disabled={busy} placeholder="e.g. A-07"
              onChange={(event) => setBirdTag(event.target.value)}
              className="mt-0.5 block w-full rounded-lg border border-ink/15 bg-paper px-2 py-1 text-[12px]" />
          </label>
          <label className="text-[11px] text-soft">
            Camera distance (cm)
            <input type="number" min="10" max="5000" step="1" value={distance} disabled={busy} placeholder="e.g. 100"
              onChange={(event) => setDistance(event.target.value)}
              className="mt-0.5 block w-full rounded-lg border border-ink/15 bg-paper px-2 py-1 text-[12px]" />
          </label>
          <label className="text-[11px] text-soft">
            Breed
            <input type="text" maxLength={64} value={breed} disabled={busy}
              onChange={(event) => setBreed(event.target.value)}
              className="mt-0.5 block w-full rounded-lg border border-ink/15 bg-paper px-2 py-1 text-[12px]" />
          </label>
          <label className="text-[11px] text-soft">
            Age (days)
            <input type="number" min="0" max="3650" step="1" value={age} disabled={busy}
              onChange={(event) => setAge(event.target.value)}
              className="mt-0.5 block w-full rounded-lg border border-ink/15 bg-paper px-2 py-1 text-[12px]" />
          </label>
        </div>
        <label className="mt-2 block text-[11px] text-soft">
          Notes
          <input type="text" maxLength={500} value={notes} disabled={busy}
            onChange={(event) => setNotes(event.target.value)}
            className="mt-0.5 block w-full rounded-lg border border-ink/15 bg-paper px-2 py-1 text-[12px]" />
        </label>
      </details>
      {chicken.oil_yield_percent != null && (
        <p className="mt-1 text-[11px] font-semibold text-sage-dark">
          Calculated oil yield: {chicken.oil_yield_percent}%
        </p>
      )}
      <div className="mt-2 flex items-center gap-3">
        <button
          type="submit"
          disabled={busy}
          className="rounded-lg bg-sage-dark px-3 py-1.5 text-[11px] font-semibold text-cream disabled:opacity-60"
        >
          {busy ? 'Saving…' : 'Save'}
        </button>
        <button
          type="button"
          disabled={busy}
          onClick={() => {
            setWeight('');
            setOil('');
            setFatG('');
            setOilG('');
            setMessage('');
            setOpen(false);
          }}
          className="text-[11px] font-semibold text-muted underline"
        >
          Cancel
        </button>
      </div>
      {message && <p role="status" className="mt-1 text-[10.5px] text-muted">{message}</p>}
    </form>
  );
}
