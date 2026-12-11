// Shared, ref-counted page scroll lock. Every overlay (camera, modals) acquires it and releases it
// exactly once. The page's ORIGINAL overflow is saved by the first lock and restored only when the
// last lock is released, so overlays closing in any order can never leave the page stuck unscrollable
// (the old per-component "save previous / restore previous" pattern did exactly that).
let locks = 0;
let saved = null;

export function acquireScrollLock(target = document.body) {
  if (locks === 0) {
    saved = target.style.overflow;
    target.style.overflow = 'hidden';
  }
  locks += 1;
  let released = false;
  return () => {
    if (released) return;
    released = true;
    locks = Math.max(0, locks - 1);
    if (locks === 0) {
      target.style.overflow = saved ?? '';
      saved = null;
    }
  };
}

export function scrollLockCount() {
  return locks;
}
