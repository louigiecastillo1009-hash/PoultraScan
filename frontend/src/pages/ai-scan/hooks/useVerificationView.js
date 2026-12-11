import { useEffect, useRef, useState } from 'react';

import { initialView, step } from '../utils/verificationMachine';

/**
 * Feeds each NEW live check (identified by its arrival time) into the verification state machine once.
 * Re-renders from the clock never re-feed the same result, so the hold/streak counters count real
 * checks, not render ticks.
 */
export function useVerificationView({ guidance, moving, receivedAt, enabled }) {
  const [view, setView] = useState(initialView);
  const last = useRef(0);

  useEffect(() => {
    if (!enabled) {
      last.current = 0;
      setView(initialView());
    }
  }, [enabled]);

  useEffect(() => {
    if (!enabled || !guidance || !receivedAt || receivedAt === last.current) return;
    last.current = receivedAt;
    setView((v) => step(v, { code: guidance.code, message: guidance.message, framing: guidance.framing, moving }));
  }, [enabled, guidance, moving, receivedAt]);

  return view;
}
