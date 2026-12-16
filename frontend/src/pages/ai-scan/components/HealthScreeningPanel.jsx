const REGION_LABEL = (r) => (r ? r.charAt(0).toUpperCase() + r.slice(1) : '');

/**
 * Health details for one chicken (shown directly inside Show More, no toggle), limited to what a farmer can act on: what was seen, what was reported, what to do next and how
 * to retake the photo. How the screening was run (review stages, second checks, reference links, limitations) is kept in the saved
 * record and is not shown here. No percentages are shown: the engine produces none.
 */
export default function HealthScreeningPanel({ screening, compact = false }) {
  if (!screening) return null;
  const unclear = ['INSUFFICIENT_VISUAL_EVIDENCE', 'RESCAN_REQUIRED'].includes(screening.status);
  const observed = (screening.observations ?? []).filter((o) => o.status === 'OBSERVED');
  const reported = screening.farmer_reported ?? [];
  const conditions = screening.possible_conditions ?? [];
  const extraEvidence = screening.additional_evidence_requests ?? [];

  return (
    <div className="space-y-3 rounded-lg border border-line bg-white px-3 py-3 text-xs leading-relaxed text-soft">
        {!compact && screening.reasons?.length > 0 && <p>{screening.reasons.join(' ')}</p>}

        {observed.length > 0 && (
          <Block title="Seen in the photo">
            <ul className="list-disc space-y-1 pl-4">
              {observed.map((o, i) => (
                <li key={`${o.symptom_id}-${i}`}>
                  <strong>{REGION_LABEL(o.region)}:</strong> {o.label}
                  {o.evidence ? <span className="text-muted">: {o.evidence}</span> : null}
                </li>
              ))}
            </ul>
          </Block>
        )}

        {reported.length > 0 && (
          <Block title="You reported (not seen in the photo)">
            <ul className="list-disc space-y-1 pl-4">
              {reported.map((r) => <li key={r.id}>{r.label}</li>)}
            </ul>
          </Block>
        )}

        {!compact && conditions.length > 0 && (
          <Block title="Worth asking a veterinarian about (not a diagnosis)">
            <ul className="space-y-1.5">
              {conditions.map((c) => (
                <li key={c.condition_id}>
                  <span className="font-semibold text-ink">{c.name}</span>
                  <span className="text-muted"> · matches {c.matched_symptoms.map((m) => m.label).join(', ')}</span>
                  {c.nonvisual_signs_to_check?.length > 0 && (
                    <p className="text-muted">Also check: {c.nonvisual_signs_to_check.join('; ')}</p>
                  )}
                </li>
              ))}
            </ul>
          </Block>
        )}

        {!compact && extraEvidence.length > 0 && (
          <Block title="What would help">
            <ul className="list-disc space-y-1 pl-4">
              {extraEvidence.map((m, i) => <li key={i}>{m}</li>)}
            </ul>
          </Block>
        )}

        {/* An unclear assessment must not list body parts as "Appears normal": only real findings are shown. */}
        {compact ? null : screening.region_findings?.length > 0 ? (
          (unclear ? screening.region_findings.filter((r) => r.status === 'POSSIBLE_ABNORMALITY') : screening.region_findings).length > 0 && (
          <Block title={screening.assessment_scope === 'PARTIAL' ? 'Body parts (some not checked)' : 'Body parts'}>
            <ul className="space-y-0.5">
              {(unclear ? screening.region_findings.filter((r) => r.status === 'POSSIBLE_ABNORMALITY') : screening.region_findings).map((r) => (
                <li key={r.region} className="flex gap-1.5">
                  <strong className="w-16 shrink-0 text-ink">{REGION_LABEL(r.region)}</strong>
                  <span className={r.status === 'POSSIBLE_ABNORMALITY' ? 'text-warn' : 'text-muted'}>{r.text}</span>
                </li>
              ))}
            </ul>
          </Block>
          )
        ) : !unclear && screening.assessed_regions?.length > 0 && (
          <Block title="Body parts checked">
            <p>{screening.assessed_regions.map(REGION_LABEL).join(', ')}</p>
          </Block>
        )}

        {!compact && screening.missing_information?.length > 0 && (
          <Block title="Missing">
            <ul className="list-disc space-y-1 pl-4">
              {screening.missing_information.map((m, i) => <li key={i}>{m}</li>)}
            </ul>
          </Block>
        )}

        {screening.recommendations?.length > 0 && (
          <Block title="What to do next">
            <ul className="list-disc space-y-1 pl-4">
              {screening.recommendations.map((m, i) => <li key={i}>{m}</li>)}
            </ul>
          </Block>
        )}

        {!compact && screening.rescan_instructions?.length > 0 && (
          <Block title="How to retake the photo">
            <ul className="list-disc space-y-1 pl-4">
              {screening.rescan_instructions.map((m, i) => <li key={i}>{m}</li>)}
            </ul>
          </Block>
        )}
    </div>
  );
}

function Block({ title, children }) {
  return (
    <div>
      <p className="mb-1 text-xs font-semibold text-ink">{title}</p>
      {children}
    </div>
  );
}
