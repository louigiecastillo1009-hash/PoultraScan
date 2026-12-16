import { estimateNote } from '../../../utils/scanPresentation';

// The ONE qualification for a result ("Approximate values." / "... Fat and oil estimates are experimental."), shown once under
// the figures rather than under each measurement. Renders nothing when no figure is an estimate.
export default function EstimateNote({ chickens, className = '' }) {
  const note = estimateNote(chickens);
  if (!note) return null;
  return <p className={`text-xs text-muted ${className}`}>{note}</p>;
}
