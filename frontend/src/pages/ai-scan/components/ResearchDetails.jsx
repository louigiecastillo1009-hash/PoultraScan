import { researchDetails } from '../../../utils/scanPresentation';

// "Oil experiment & research details": every value is the backend prediction for THIS chicken (see scanPresentation).
export default function ResearchDetails({ chicken }) {
  const research = researchDetails(chicken);
  if (!research) return null;
  return (
    <div className="rounded-xl border border-ink/10 bg-cream-deep/45 p-3">
      <span className="text-[9px] font-bold uppercase tracking-[0.12em] text-olive">
        Oil experiment &amp; research details
      </span>
      {research.sections.map((section) => (
        <div key={section.title} className="mt-2.5">
          <p className="text-[10px] font-semibold uppercase tracking-[0.1em] text-muted">{section.title}</p>
          {section.rows.map(([label, value]) => (
            <p key={label} className="mt-0.5 text-[11.5px] text-soft">
              <span className="font-semibold">{label}:</span> {value}
            </p>
          ))}
          {section.formula && <p className="mt-1 text-[10.5px] text-muted">{section.formula}</p>}
          {section.calculation && <p className="text-[11.5px] font-semibold text-ink">{section.calculation}</p>}
          {section.hint && <p className="text-[10px] text-muted">{section.hint}</p>}
        </div>
      ))}
      <div className="mt-3 space-y-1 border-t border-ink/10 pt-2">
        {research.notes.map((note) => (
          <p key={note} className="text-[10.5px] leading-snug text-muted">{note}</p>
        ))}
      </div>
    </div>
  );
}
