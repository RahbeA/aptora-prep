import { Calculator, X } from "lucide-react";
import { useEffect, useRef, useState } from "react";

/**
 * The shared Desmos graphing calculator: a "Calculator" button plus a panel.
 *
 * The calculator runs in a same-origin frame page served by Django (/api/learning/embed/desmos/), because
 * Desmos's calculator.js needs 'unsafe-eval' and only that page's CSP allows it. This component sends the
 * frame the API key (from VITE_DESMOS_API_KEY, baked in at build time) by postMessage. Both sides accept
 * messages only from their own origin and from the expected window.
 *
 * Without a key the button isn't shown. The frame mounts on first open and stays mounted (hidden) while the
 * page is open, so the student's work survives closing the panel; `storageKey` also keeps it for the tab's
 * session (e.g. one key per test section).
 */
const NS = "aptora-desmos";
const FRAME_SRC = "/api/learning/embed/desmos/"; // same origin on purpose: never VITE_API_BASE_URL
const apiKey = (import.meta.env.VITE_DESMOS_API_KEY as string | undefined) ?? "";

export const desmosAvailable = () => Boolean(apiKey);

type Msg = { source: typeof NS; type: "ready" | "loaded" | "error"; reason?: string };

export function DesmosCalculator({ storageKey, hidden = false, className = "" }: { storageKey: string; hidden?: boolean; className?: string }) {
  const [open, setOpen] = useState(false);
  const [mounted, setMounted] = useState(false);
  const [state, setState] = useState<"loading" | "ready" | "error">("loading");
  const frame = useRef<HTMLIFrameElement>(null);

  useEffect(() => {
    if (!mounted) return;
    const origin = window.location.origin;
    const onMessage = (event: MessageEvent) => {
      if (event.origin !== origin || event.source !== frame.current?.contentWindow) return;
      const d = event.data as Msg | null;
      if (!d || d.source !== NS) return;
      if (d.type === "ready") {
        frame.current?.contentWindow?.postMessage({ source: NS, type: "init", apiKey, storageKey }, origin);
      } else if (d.type === "loaded") {
        setState("ready");
      } else if (d.type === "error") {
        setState("error");
      }
    };
    window.addEventListener("message", onMessage);
    return () => window.removeEventListener("message", onMessage);
  }, [mounted, storageKey]);

  // The calculator measures itself; tell it when its panel becomes visible again.
  useEffect(() => {
    if (open && state === "ready") frame.current?.contentWindow?.postMessage({ source: NS, type: "resize" }, window.location.origin);
  }, [open, state]);

  // Hidden (e.g. a non-math question in a mixed set): close the panel but keep the work.
  useEffect(() => {
    if (hidden) setOpen(false);
  }, [hidden]);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && setOpen(false);
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [open]);

  if (!apiKey) return null;
  return (
    <>
      {!hidden && <button
        type="button"
        aria-expanded={open}
        aria-controls="desmos-panel"
        onClick={() => {
          setMounted(true);
          setOpen((o) => !o);
        }}
        className={`btn btn-secondary btn-sm ${open ? "border-blue-deep! bg-sky! text-blue-deep!" : ""} ${className}`}
        data-testid="calculator-toggle"
      >
        <Calculator className="size-4" aria-hidden="true" /><span className="max-sm:sr-only">Calculator</span>
      </button>}
      {mounted && (
        <div
          id="desmos-panel"
          role="dialog"
          aria-modal="false"
          aria-label="Desmos graphing calculator"
          hidden={!open || hidden}
          className="fixed inset-x-2 bottom-2 z-40 flex h-[min(70svh,560px)] flex-col overflow-hidden rounded-2xl border border-line bg-white shadow-xl min-[800px]:inset-x-auto min-[800px]:top-20 min-[800px]:right-4 min-[800px]:bottom-auto min-[800px]:w-[440px]"
          data-testid="calculator-panel"
        >
          <div className="flex items-center justify-between border-b border-line px-3 py-2">
            <span className="text-sm font-semibold">Calculator</span>
            <button type="button" onClick={() => setOpen(false)} className="inline-flex size-8 cursor-pointer items-center justify-center rounded-lg hover:bg-canvas" aria-label="Close calculator">
              <X className="size-4" aria-hidden="true" />
            </button>
          </div>
          {state === "error" && <p className="px-3 py-2 text-sm text-red-600" role="alert">The calculator couldn't load. Check your connection and reopen the page.</p>}
          <iframe ref={frame} src={FRAME_SRC} title="Desmos graphing calculator" className="min-h-0 w-full flex-1 border-0" />
        </div>
      )}
    </>
  );
}
