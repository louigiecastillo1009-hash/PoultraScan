import { useCallback, useState } from 'react';

import { ProtectedImage } from '../../../components/index';

const SIZES = {
  md: 'h-[52px] w-[52px]', // table rows
  lg: 'h-14 w-14', // phone list
};

// The scan's own photograph, small. Opens the full preview when there is one; when there is no photo (or it can no
// longer be loaded) it is a quiet, non-interactive placeholder, so the rest of the record stays usable.
export default function ScanThumbnail({ scan, label, onPreview, size = 'md' }) {
  const [failed, setFailed] = useState(false);
  const handleStatus = useCallback((status) => setFailed(status === 'error'), []);
  const frame = `${SIZES[size] || SIZES.md} shrink-0 overflow-hidden rounded-lg border border-line bg-cream-deep`;
  const src = scan.thumbnail_url;

  if (!src || failed) {
    return (
      <span className={`block ${frame}`}>
        <ProtectedImage src={null} unavailableLabel="No photo saved for this scan" />
      </span>
    );
  }

  return (
    <button
      type="button"
      onClick={() => onPreview(scan)}
      aria-label={`View photo of ${label}`}
      className={`${frame} block transition-[border-color,box-shadow] hover:border-sage hover:shadow-card focus-visible:border-sage`}
    >
      <ProtectedImage src={src} alt="" onStatus={handleStatus} />
    </button>
  );
}
