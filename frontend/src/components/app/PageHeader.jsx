import { Link } from 'react-router-dom';
import { MdArrowBack } from 'react-icons/md';

// One title per page. `description` is optional and should be a single short line. `eyebrow` is no longer
// accepted: it only repeated the title.
export default function PageHeader({
  title,
  description,
  actions,
  backTo,
  backLabel = 'Back',
  meta,
  className = '',
  titleClassName = '',
}) {
  return (
    <header className={`flex flex-wrap items-center justify-between gap-x-4 gap-y-2 ${className}`}>
      <div className="min-w-0">
        {backTo && (
          <Link
            to={backTo}
            className="mb-1.5 inline-flex w-fit items-center gap-1 text-xs font-medium text-muted transition-colors hover:text-ink"
          >
            <MdArrowBack className="text-sm" aria-hidden="true" />
            {backLabel}
          </Link>
        )}

        <h1 className={`text-xl font-semibold tracking-[-0.01em] text-ink sm:text-2xl ${titleClassName}`}>
          {title}
        </h1>

        {description && <p className="mt-0.5 text-[13px] text-muted">{description}</p>}

        {meta && <div className="mt-2 flex flex-wrap items-center gap-2">{meta}</div>}
      </div>

      {actions && <div className="flex shrink-0 flex-wrap items-center gap-2">{actions}</div>}
    </header>
  );
}
