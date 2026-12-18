import { useEffect, useLayoutEffect, useRef } from "react";

let loading: Promise<unknown> | null = null;
const loadEngine = () => (loading ||= import("./ace-engine.js"));
const useIso = typeof window === "undefined" ? useEffect : useLayoutEffect;

/**
 * Ace from the design's animation engine (design/actillion/ace-engine.js), which draws the
 * official mascot rig. Always the official colors. Size it with `size`; move it with top/left
 * on a wrapper. Never put a CSS transform on Ace or any ancestor of Ace.
 *
 * The <ace-mascot> element is built here rather than by React: the engine reads `intro` and
 * `mood` when it connects, and React 19 would set options as properties, which clash with the
 * engine's own state (it keeps eye tracking in `this.track`).
 */
export function AceMascot({ mood = "idle", intro = "", size, label }: { mood?: string; intro?: string; size: string; label?: string }) {
  const host = useRef<HTMLSpanElement>(null);
  const el = useRef<HTMLElement | null>(null);
  const first = useRef({ mood, intro, label });
  first.current = el.current ? first.current : { mood, intro, label };

  useEffect(() => {
    let live = true;
    loadEngine().then(() => {
      if (!live || !host.current || el.current) return;
      const a = document.createElement("ace-mascot");
      const o = first.current;
      a.setAttribute("track", "false");
      a.setAttribute("skin", "official");
      a.setAttribute("label", o.label || "Ace, the Aptora mascot");
      a.setAttribute("mood", o.mood);
      if (o.intro) a.setAttribute("intro", o.intro);
      a.style.width = a.style.height = "100%";
      host.current.appendChild(a);
      el.current = a;
    });
    return () => {
      live = false;
      el.current?.remove();
      el.current = null;
    };
  }, []);

  useIso(() => {
    const a = el.current;
    if (!a) return;
    if (a.getAttribute("mood") !== mood) a.setAttribute("mood", mood);
    a.setAttribute("label", label || "Ace, the Aptora mascot");
  }, [mood, label]);

  return <span ref={host} style={{ display: "block", flex: `0 0 ${size}`, width: size, height: size }} />;
}
