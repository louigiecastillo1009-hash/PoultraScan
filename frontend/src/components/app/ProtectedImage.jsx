import { useEffect, useRef, useState } from 'react';
import { MdOutlineImageNotSupported } from 'react-icons/md';

import { useProtectedImage } from '../../hooks/useProtectedImage';

// A picture that needs the signed-in session to load (scan photographs, chicken crops).
// It fills its parent, loads only when it is near the screen, shows a quiet placeholder while loading, and a neutral
// "unavailable" tile (never a broken-image icon) when there is no photo or it can't be loaded.
export default function ProtectedImage({
  src,
  alt,
  fit = 'cover',
  eager = false,
  unavailableLabel = 'Photo unavailable',
  className = '',
  onStatus,
}) {
  const holder = useRef(null);
  const [visible, setVisible] = useState(eager || typeof IntersectionObserver === 'undefined');
  const { status, url } = useProtectedImage(src, visible);

  useEffect(() => {
    if (visible || !holder.current) return undefined;
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries.some((entry) => entry.isIntersecting)) {
          setVisible(true);
          observer.disconnect();
        }
      },
      { rootMargin: '240px' },
    );
    observer.observe(holder.current);
    return () => observer.disconnect();
  }, [visible]);

  useEffect(() => {
    onStatus?.(status);
  }, [status, onStatus]);

  return (
    <span ref={holder} className={`relative block h-full w-full overflow-hidden bg-cream-deep ${className}`}>
      {status === 'ready' && (
        <img
          src={url}
          alt={alt}
          decoding="async"
          draggable={false}
          className={`h-full w-full ${fit === 'contain' ? 'object-contain' : 'object-cover'}`}
        />
      )}
      {(status === 'loading' || status === 'idle') && (
        <span className="absolute inset-0 animate-pulse bg-line/50" role="status" aria-label="Loading photo" />
      )}
      {(status === 'error' || status === 'empty') && (
        <span
          role="img"
          aria-label={unavailableLabel}
          title={unavailableLabel}
          className="absolute inset-0 flex items-center justify-center text-muted"
        >
          <MdOutlineImageNotSupported className="text-[22px]" aria-hidden="true" />
        </span>
      )}
    </span>
  );
}
