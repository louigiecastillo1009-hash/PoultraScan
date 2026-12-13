import { MdInfoOutline, MdOpenInNew } from 'react-icons/md';
import { healthText } from '../../../utils/plainLanguage.js';

const STATUS_TONE = {
  NO_VISIBLE_ABNORMALITIES: { glyph: '✓', cls: 'bg-success-soft text-success' },
  POSSIBLE_VISIBLE_ABNORMALITIES: { glyph: '!', cls: 'bg-warn-soft text-warn' },
  FURTHER_EXAMINATION_RECOMMENDED: { glyph: '!', cls: 'bg-warn-soft text-warn' },
  URGENT_VET_ASSESSMENT: { glyph: '✕', cls: 'bg-critical-soft text-critical' },
  INSUFFICIENT_VISUAL_EVIDENCE: { glyph: '?', cls: 'bg-cream-deep text-soft' },
  RESCAN_REQUIRED: { glyph: '↻', cls: 'bg-cream-deep text-soft' },
};

const STAGE_LABEL = {
  health_reasoning: 'Findings checked for normal explanations',
  evidence_verification: 'Doubtful findings checked a second time',
  advanced_analysis: 'Extra check when the first two disagreed',
  visual_verification: 'Photo looked at again by a second AI',
};

const REGION_LABEL = (r) => r.charAt(0).toUpperCase() + r.slice(1);

/**
 * Rule-based health screening detail. Every item says where it came from:
 * "AI-observed" (photo), "Farmer-reported", or "From references".
 * No percentages are shown: the engine produces none.
 */
export default function HealthScreeningPanel({ screening, showStatus = true }) {
  if (!screening) return null;
  const unclear = ['INSUFFICIENT_VISUAL_EVIDENCE', 'RESCAN_REQUIRED'].includes(screening.status);
  const tone = STATUS_TONE[screening.status] ?? STATUS_TONE.INSUFFICIENT_VISUAL_EVIDENCE;
  const observed = (screening.observations ?? []).filter((o) => o.status === 'OBSERVED');
  const uncertain = screening.uncertain_observations ?? [];
  const reported = screening.farmer_reported ?? [];
  const conditions = screening.possible_conditions ?? [];
  const review = screening.review;
  const stages = (review?.stages ?? []).filter((s) => STAGE_LABEL[s.stage]);
  const adjustments = review?.adjustments ?? [];
  const extraEvidence = screening.additional_evidence_requests ?? [];

  return (
    <details className="group rounded-xl border border-ink/10 bg-paper">
      <summary className="flex cursor-pointer list-none flex-wrap items-center gap-2 px-3.5 py-2.5">
        {showStatus && (
          <span className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[10.5px] font-bold ${tone.cls}`}>
            <span aria-hidden="true">{tone.glyph}</span>
            {healthText(screening).label}
          </span>
        )}
        <span className="text-[10.5px] font-semibold text-sage-dark underline group-open:hidden">
          View health details
        </span>
        <span className="hidden text-[10.5px] font-semibold text-sage-dark underline group-open:inline">
          Hide details
        </span>
      </summary>

      <div className="space-y-3 border-t border-ink/10 px-3.5 py-3 text-[11.5px] leading-relaxed text-soft">
        {screening.reasons?.length > 0 && <p>{screening.reasons.join(' ')}</p>}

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

        {uncertain.length > 0 && (
          <Block title="Not clear (not counted)">
            <ul className="list-disc space-y-1 pl-4">
              {uncertain.map((o, i) => (
                <li key={i}>{o.label}{o.note ? <span className="text-muted">: {o.note}</span> : null}</li>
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

        {conditions.length > 0 && (
          <Block title="Linked in the references (not a diagnosis)">
            <ul className="space-y-2">
              {conditions.map((c) => (
                <li key={c.condition_id} className="rounded-lg border border-ink/10 bg-cream-deep/45 p-2.5">
                  <p className="font-semibold text-ink">{c.name}</p>
                  <p className="text-muted">
                    Matched: {c.matched_symptoms.map((m) => m.label).join(', ')}
                  </p>
                  {c.not_assessable_signs?.length > 0 && (
                    <p className="text-muted">Could not assess: {c.not_assessable_signs.join(', ')}</p>
                  )}
                  {c.nonvisual_signs_to_check?.length > 0 && (
                    <p className="text-muted">Also check (not visible in photos): {c.nonvisual_signs_to_check.join('; ')}</p>
                  )}
                  {c.limitations?.length > 0 && <p className="text-muted">{c.limitations.join(' ')}</p>}
                  <p className="mt-1 flex flex-wrap gap-x-3 gap-y-0.5">
                    {c.references.map((ref) => (
                      <a
                        key={ref.id}
                        href={ref.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center gap-0.5 font-semibold text-sage-dark underline"
                      >
                        {ref.publisher}
                        <MdOpenInNew className="text-xs" aria-hidden="true" />
                      </a>
                    ))}
                  </p>
                </li>
              ))}
            </ul>
          </Block>
        )}

        {adjustments.length > 0 && (
          <Block title="Changed after review">
            <ul className="list-disc space-y-1 pl-4">
              {adjustments.map((a, i) => (
                <li key={i}>
                  <strong>{a.symptom}:</strong>{' '}
                  {a.action === 'downgraded_to_uncertain'
                    ? 'no longer counted as a finding. '
                    : 'kept for human review. '}
                  <span className="text-muted">{a.reason}</span>
                </li>
              ))}
            </ul>
          </Block>
        )}

        {extraEvidence.length > 0 && (
          <Block title="What would help">
            <ul className="list-disc space-y-1 pl-4">
              {extraEvidence.map((m, i) => <li key={i}>{m}</li>)}
            </ul>
          </Block>
        )}

        {stages.length > 0 && (
          <Block title="Checks done">
            <ul className="space-y-1">
              {stages.map((s, i) => (
                <li key={i} className="flex gap-1.5">
                  <span aria-hidden="true">{s.outcome === 'completed' ? '✓' : '○'}</span>
                  <span className={s.outcome === 'completed' ? '' : 'text-muted'}>
                    {STAGE_LABEL[s.stage]}
                    {s.outcome === 'completed' ? '' : ' (not completed)'}
                  </span>
                </li>
              ))}
            </ul>
            <p className="mt-1 text-muted">
              {review?.independent_visual_confirmation
                ? 'A second AI also saw this sign in the photo.'
                : 'No second AI has looked at the photo to confirm these findings.'}
            </p>
            {review?.review_unavailable && (
              <p className="mt-1 text-muted">Some checks could not run, so this result is a basic check only.</p>
            )}
          </Block>
        )}

        {/* An unclear assessment must not list body parts as "Appears normal": only real findings are shown. */}
        {screening.region_findings?.length > 0 ? (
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

        {screening.missing_information?.length > 0 && (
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

        {screening.rescan_instructions?.length > 0 && (
          <Block title="How to retake the photo">
            <ul className="list-disc space-y-1 pl-4">
              {screening.rescan_instructions.map((m, i) => <li key={i}>{m}</li>)}
            </ul>
          </Block>
        )}

        <p className="flex items-start gap-1.5 text-[10.5px] text-muted">
          <MdInfoOutline className="mt-0.5 shrink-0 text-sm" aria-hidden="true" />
          {screening.disclaimer}
        </p>
      </div>
    </details>
  );
}

function Block({ title, children }) {
  return (
    <div>
      <p className="mb-1 text-[9px] font-bold uppercase tracking-[0.12em] text-olive">{title}</p>
      {children}
    </div>
  );
}
