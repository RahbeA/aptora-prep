import { useEffect, useRef } from "react";

/**
 * Calls `tick(seconds passed)` four times a second while `on`, measured by the wall clock rather than animation
 * frames, so a slow or throttled page still keeps time. Each tick counts at most one second, so a hidden tab
 * (where timers slow to once a minute) pauses the round instead of ending it.
 */
export function useCountdown(on: boolean, tick: (dt: number) => void) {
  const latest = useRef(tick);
  useEffect(() => { latest.current = tick; });
  useEffect(() => {
    if (!on) return;
    let last = Date.now();
    const id = setInterval(() => {
      const now = Date.now();
      const dt = Math.min(1, (now - last) / 1000);
      last = now;
      latest.current(dt);
    }, 250);
    return () => clearInterval(id);
  }, [on]);
}
