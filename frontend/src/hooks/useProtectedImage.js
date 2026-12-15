import { useEffect, useState } from 'react';

import { apiBlob } from '../api/apiClient';
import { createImageCache } from '../utils/protectedImageCache';

// One cache for the whole app: a photograph opened from history, its preview and its detail view share a single download.
const cache = createImageCache({
  load: (path) => apiBlob(path),
  createUrl: (blob) => URL.createObjectURL(blob),
  revoke: (url) => URL.revokeObjectURL(url),
});

/**
 * Loads a protected image (a scan photograph or chicken crop) through the signed-in session.
 * `enabled=false` waits, for example until the picture scrolls into view.
 * status: 'empty' (no photo for this record) | 'idle' | 'loading' | 'ready' | 'error'
 */
export function useProtectedImage(src, enabled = true) {
  const [result, setResult] = useState({ src: null, status: 'idle', url: null });

  useEffect(() => {
    if (!src || !enabled) return undefined;
    let active = true;
    cache.acquire(src).then(
      (url) => active && setResult({ src, status: 'ready', url }),
      () => active && setResult({ src, status: 'error', url: null }),
    );
    return () => {
      active = false;
      cache.release(src);
    };
  }, [src, enabled]);

  if (!src) return { status: 'empty', url: null };
  if (result.src === src) return { status: result.status, url: result.url };
  return { status: enabled ? 'loading' : 'idle', url: null };
}
