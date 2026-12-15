// Keeps the object URLs of protected images (scan photographs) so scrolling back, re-opening a preview or paging
// through history never downloads the same picture twice. Pure logic: the loader and URL functions are injected.
// An image in use is never evicted; only unused ones are dropped (oldest first) once the cache is over its limit.

export function createImageCache({ load, createUrl, revoke, max = 150 }) {
  const entries = new Map(); // key -> { promise, url, refs, used }
  let tick = 0;

  function evict() {
    if (entries.size <= max) return;
    const idle = [...entries.entries()].filter(([, entry]) => entry.refs === 0 && entry.url);
    idle.sort((a, b) => a[1].used - b[1].used);
    for (const [key, entry] of idle) {
      if (entries.size <= max) break;
      revoke(entry.url);
      entries.delete(key);
    }
  }

  return {
    /** Resolves to a displayable URL. Every acquire must be paired with one release. */
    acquire(key) {
      let entry = entries.get(key);
      if (!entry) {
        entry = { refs: 0, url: null, used: 0 };
        entry.promise = Promise.resolve(load(key)).then(
          (blob) => {
            entry.url = createUrl(blob);
            return entry.url;
          },
          (error) => {
            entries.delete(key); // a failure is never remembered: the next attempt tries again
            throw error;
          },
        );
        entries.set(key, entry);
      }
      entry.refs += 1;
      entry.used = ++tick;
      return entry.promise;
    },
    release(key) {
      const entry = entries.get(key);
      if (!entry) return;
      entry.refs = Math.max(0, entry.refs - 1);
      evict();
    },
    size: () => entries.size,
  };
}
