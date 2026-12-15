// One quiet line with the full disclosure one tap away. The wording is unchanged.
export default function AccuracyNotice() {
  return (
    <details className="group mb-3 text-xs text-muted">
      <summary className="flex cursor-pointer list-none items-center gap-1 py-1">
        <span>Results are estimates, not a diagnosis.</span>
        <span className="font-semibold text-sage-dark group-open:hidden">More</span>
        <span className="hidden font-semibold text-sage-dark group-open:inline">Less</span>
      </summary>
      <p className="mt-1 leading-5">
        Counting, weight, oil yield, and visible condition can be inaccurate. The scanner does not diagnose disease
        or prescribe treatment. Confirm weight with a scale before selling, and consult a licensed poultry
        professional for any health concern.
      </p>
    </details>
  );
}
