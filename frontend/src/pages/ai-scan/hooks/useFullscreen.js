import { useCallback, useEffect, useState } from 'react';

const fullscreenElement = () => document.fullscreenElement || document.webkitFullscreenElement || null;

/**
 * Fullscreen for ONE element (the camera root, so the overlay and controls go with the video).
 *
 * - Uses the native Fullscreen API where the element supports it (Chrome/Edge/Firefox/Android,
 *   desktop Safari, iPadOS).
 * - Falls back to a CSS "immersive" mode where it does not (notably iPhone Safari, which only offers
 *   native fullscreen for <video> elements and would replace our controls). The fallback hides
 *   surrounding chrome and fills the dynamic viewport, but it can NOT hide the browser's own address
 *   bar. Callers should not describe it as native fullscreen.
 * - Never touches the media stream, so toggling does not restart the camera.
 */
export function useFullscreen(ref) {
  const [native, setNative] = useState(false);
  const [soft, setSoft] = useState(false);

  useEffect(() => {
    // React clears ref.current BEFORE this cleanup runs, so keep the element itself.
    const el = ref.current;
    const sync = () => setNative(Boolean(ref.current) && fullscreenElement() === ref.current);
    document.addEventListener('fullscreenchange', sync);
    document.addEventListener('webkitfullscreenchange', sync);
    return () => {
      document.removeEventListener('fullscreenchange', sync);
      document.removeEventListener('webkitfullscreenchange', sync);
      if (el && fullscreenElement() === el) {
        const exit = document.exitFullscreen || document.webkitExitFullscreen;
        exit?.call(document)?.catch?.(() => {});
      }
    };
  }, [ref]);

  const exit = useCallback(async () => {
    setSoft(false);
    if (fullscreenElement()) {
      try {
        await (document.exitFullscreen || document.webkitExitFullscreen).call(document);
      } catch {
        // already left fullscreen
      }
    }
  }, []);

  const enter = useCallback(async () => {
    const el = ref.current;
    const request = el && (el.requestFullscreen || el.webkitRequestFullscreen);
    const allowed = document.fullscreenEnabled ?? document.webkitFullscreenEnabled ?? true;
    if (request && allowed) {
      try {
        await request.call(el);
        if (fullscreenElement() === el) return;
        // The request resolved but the browser did not actually go fullscreen: use the fallback.
      } catch {
        // denied (e.g. no user gesture): use the viewport fallback instead
      }
    }
    setSoft(true);
  }, [ref]);

  const immersive = native || soft;

  // Esc leaves the fallback too (the browser handles Esc for native fullscreen itself).
  useEffect(() => {
    if (!soft) return undefined;
    const onKey = (event) => {
      if (event.key === 'Escape') setSoft(false);
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [soft]);

  const toggle = useCallback(() => (immersive ? exit() : enter()), [immersive, enter, exit]);

  return { immersive, native, toggle, exit };
}
