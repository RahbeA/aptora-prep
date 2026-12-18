import { useEffect, useRef, useState, useSyncExternalStore } from "react";

/** True once the element has scrolled into view. */
export function useInView<T extends Element>(threshold = 0.25) {
  const ref = useRef<T>(null);
  const [inView, setInView] = useState(false);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const io = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setInView(true);
          io.disconnect();
        }
      },
      { threshold },
    );
    io.observe(el);
    return () => io.disconnect();
  }, [threshold]);
  return [ref, inView] as const;
}

// Shared signup state, so joining in one form updates every form on the page.
export type Joined = { firstName: string; role: string } | null;
let joined: Joined = null;
const listeners = new Set<() => void>();
export function setJoined(next: Joined) {
  joined = next;
  if (next) markDeviceJoined();
  listeners.forEach((l) => l());
}

// Remembered on this device (no names or emails stored), so we stop asking people who already joined.
const DEVICE_KEY = "aptora_waitlist_joined";
function markDeviceJoined() {
  try {
    localStorage.setItem(DEVICE_KEY, new Date().toISOString());
  } catch {
    // Private mode or storage disabled: fine, we just may ask again.
  }
}
export function deviceJoined(): boolean {
  try {
    return typeof localStorage !== "undefined" && !!localStorage.getItem(DEVICE_KEY);
  } catch {
    return false;
  }
}
export const useJoined = () =>
  useSyncExternalStore(
    (l) => {
      listeners.add(l);
      return () => listeners.delete(l);
    },
    () => joined,
    () => null,
  );
