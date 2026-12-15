import { MdChevronLeft, MdChevronRight } from 'react-icons/md';

import { Button } from '../../../components/index';

export default function Pagination({ page, hasMore, onPrev, onNext, count }) {
  return (
    <nav aria-label="Pagination" className="flex items-center justify-between gap-3 border-t border-line px-4 py-2.5">
      <span className="text-xs text-muted">
        Page {page} · {count} {count === 1 ? 'result' : 'results'}
      </span>
      <div className="flex items-center gap-2">
        <Button variant="secondary" size="sm" onClick={onPrev} disabled={page === 1} aria-label="Previous page">
          <MdChevronLeft className="text-base" aria-hidden="true" />
          Previous
        </Button>
        <Button variant="secondary" size="sm" onClick={onNext} disabled={!hasMore} aria-label="Next page">
          Next
          <MdChevronRight className="text-base" aria-hidden="true" />
        </Button>
      </div>
    </nav>
  );
}
