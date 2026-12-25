import { Calculator, GripHorizontal, X } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import { ApiError } from "../../lib/api";
import { clampPos } from "./desmosPanel.math";

/**
 * The shared Desmos calculator: a "Calculator" button plus a panel.
 *
 * The calculator runs in a same-origin frame page served by Django (/api/learning/embed/desmos/), because
 * Desmos's calculator.js needs 'unsafe-eval' and only that page's CSP allows it. This component sends the
 * frame the API key (from VITE_DESMOS_API_KEY, baked in at build time) by postMessage. Both sides accept
 * messages only from their own origin and from the expected window.
 *
 * Without a key the button isn't shown. The frame mounts on first open and stays mounted (hidden) while the
 * page is open, so the student's work survives closing the panel.
 *
 * Per-question graphs: pass `tag` (e.g. the question id) and `graph` (that question's saved graph). When the
 * tag changes, the frame saves the old question's graph (through `onGraph`) and shows the new one. Graphs are
 * also kept for the tab's session under `storageKey`.
 *
 * On wide screens the panel can be dragged by its header (or moved with the arrow keys on its handle) and
 * resized from its corner.
 */
const NS = "aptora-desmos";
const FRAME_SRC = "/api/learning/embed/desmos/"; // same origin on purpose: never VITE_API_BASE_URL
const apiKey = (import.meta.env.VITE_DESMOS_API_KEY as string | undefined) ?? "";

export const desmosAvailable = () => Boolean(apiKey);

export type DesmosPreset = {
  expressions?: { id?: string; latex: string; color?: string }[];
  viewport?: { xmin: number; xmax: number; ymin: number; ymax: number };
};
type Kind = "graphing" | "scientific";
type Msg = { source: typeof NS; type: "ready" | "loaded" | "error" | "state" | "checked"; reason?: string; tag?: string; state?: unknown };

const ERRORS: Record<string, string> = {
  load: "The calculator couldn't load. Check your connection, then reload the page.",
  start: "The calculator couldn't start. Reload the page to try again.",
  "no-key": "The calculator isn't available right now.",
};

/** act_runner.GraphTooBig's message: other 400s (time up, a finished section) aren't about the graph's size. */
export const GRAPH_TOO_BIG = "That graph is too big to save.";
export const tooBig = (e: unknown) =>
  e instanceof ApiError && (e.status === 413 || (e.status === 400 && e.message === GRAPH_TOO_BIG));

export function DesmosCalculator({
  storageKey,
  hidden = false,
  className = "",
  tag = "",
  graph,
  onGraph,
  preset,
}: {
  storageKey: string;
  hidden?: boolean;
  className?: string;
  tag?: string;
  graph?: unknown;
  /** Save a graph. A promise that rejects with tooBig() (413, or the server's too-big 400) shows the "too large" bar. */
  onGraph?: (tag: string, graph: unknown) => void | Promise<unknown>;
  preset?: DesmosPreset;
}) {
  const [open, setOpen] = useState(false);
  const [mounted, setMounted] = useState(false);
  const [status, setStatus] = useState<"loading" | "ready" | "error">("loading");
  const [error, setError] = useState("");
  const [kind, setKind] = useState<Kind>("graphing");
  const [pos, setPos] = useState<{ x: number; y: number } | null>(null);
  const frame = useRef<HTMLIFrameElement>(null);
  const panel = useRef<HTMLDivElement>(null);
  // Latest props for the message handler, without re-subscribing.
  const live = useRef({ tag, graph, onGraph, preset, kind });
  live.current = { tag, graph, onGraph, preset, kind };
  const sentTag = useRef<string | null>(null);

  const post = useCallback((msg: Record<string, unknown>) => {
    frame.current?.contentWindow?.postMessage({ source: NS, ...msg }, window.location.origin);
  }, []);

  // A smaller window (or a rotated tablet) mustn't strand a moved panel off screen.
  useEffect(() => {
    const onResize = () => setPos((p) => (p ? clampPos(p.x, p.y, window.innerWidth, window.innerHeight) : p));
    window.addEventListener("resize", onResize);
    return () => window.removeEventListener("resize", onResize);
  }, []);

  useEffect(() => {
    if (!mounted) return;
    const origin = window.location.origin;
    let win: Window | null = null; // the frame's window, kept so its last "state" (sent as it unloads) still counts
    const onMessage = (event: MessageEvent) => {
      win = win ?? frame.current?.contentWindow ?? null;
      if (event.origin !== origin || !win || event.source !== win) return;
      const d = event.data as Msg | null;
      if (!d || d.source !== NS) return;
      const cur = live.current;
      if (d.type === "ready") {
        sentTag.current = cur.tag;
        post({ type: "init", apiKey, mode: cur.preset ? "lesson" : "test", calc: cur.kind, tag: cur.tag, state: cur.graph ?? null, preset: cur.preset ?? null, storageKey });
      } else if (d.type === "loaded") {
        setStatus("ready");
        setError("");
      } else if (d.type === "error") {
        setStatus("error");
        setError(ERRORS[d.reason || ""] || ERRORS.load);
      } else if (d.type === "state" && typeof d.tag === "string") {
        const t = d.tag;
        const saving = cur.onGraph?.(t, d.state ?? null);
        if (saving) saving.catch((e: unknown) => {
          if (tooBig(e)) post({ type: "refused", tag: t });
        });
      }
    };
    window.addEventListener("message", onMessage);
    // On unmount the frame saves its pending graph as it unloads (pagehide) and posts it; listen a moment
    // longer so that last state reaches onGraph.
    return () => void setTimeout(() => window.removeEventListener("message", onMessage), 1500);
  }, [mounted, storageKey, post]);

  // A new question: the frame saves the old one's graph, then shows this one's.
  useEffect(() => {
    if (status !== "ready" || sentTag.current === tag) return;
    sentTag.current = tag;
    post({ type: "load", tag, state: live.current.graph ?? null });
  }, [tag, status, post]);

  // Leaving the page (or the section): the frame flushes on its own pagehide (see desmos.js), because a message
  // posted now would arrive after the frame is gone.

  // The calculator measures itself; tell it when its panel becomes visible again.
  useEffect(() => {
    if (open && status === "ready") post({ type: "resize" });
  }, [open, status, post]);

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

  const switchTo = (next: Kind) => {
    if (next === kind) return;
    setKind(next);
    if (status === "ready") post({ type: "switch", calc: next });
  };

  // Drag by the header (wide screens only; on phones the panel is docked to the bottom).
  const startDrag = (e: React.PointerEvent<HTMLDivElement>) => {
    if (!window.matchMedia("(min-width: 800px)").matches || (e.target as HTMLElement).closest("button,[role=radio]")) return;
    const box = panel.current?.getBoundingClientRect();
    if (!box) return;
    const dx = e.clientX - box.left;
    const dy = e.clientY - box.top;
    const target = e.currentTarget;
    target.setPointerCapture(e.pointerId);
    if (frame.current) frame.current.style.pointerEvents = "none"; // the iframe would swallow the moves
    const move = (ev: PointerEvent) => setPos(clampPos(ev.clientX - dx, ev.clientY - dy, window.innerWidth, window.innerHeight));
    const up = () => {
      target.removeEventListener("pointermove", move);
      target.removeEventListener("pointerup", up);
      target.removeEventListener("pointercancel", up);
      if (frame.current) frame.current.style.pointerEvents = "";
    };
    target.addEventListener("pointermove", move);
    target.addEventListener("pointerup", up);
    target.addEventListener("pointercancel", up);
  };

  const keyMove = (e: React.KeyboardEvent) => {
    const step = e.shiftKey ? 40 : 10;
    const d = ({ ArrowLeft: [-step, 0], ArrowRight: [step, 0], ArrowUp: [0, -step], ArrowDown: [0, step] } as Record<string, number[]>)[e.key];
    const box = panel.current?.getBoundingClientRect();
    if (!d || !box) return;
    e.preventDefault();
    setPos(clampPos(box.left + d[0], box.top + d[1], window.innerWidth, window.innerHeight));
  };

  if (!apiKey) return null;
  const tab = (k: Kind, label: string) => (
    <button
      type="button"
      role="radio"
      aria-checked={kind === k}
      onClick={() => switchTo(k)}
      className={`cursor-pointer rounded-md px-2 py-1 text-xs font-semibold ${kind === k ? "bg-white text-navy shadow-sm" : "text-slate hover:text-navy"}`}
      data-testid={`calculator-${k}`}
    >
      {label}
    </button>
  );
  return (
    <>
      {!hidden && (
        <button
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
          <Calculator className="size-4" aria-hidden="true" />
          <span className="max-sm:sr-only">Calculator</span>
        </button>
      )}
      {mounted && (
        <div
          ref={panel}
          id="desmos-panel"
          role="dialog"
          aria-modal="false"
          aria-label="Desmos calculator"
          hidden={!open || hidden}
          style={pos ? { left: pos.x, top: pos.y, right: "auto", bottom: "auto" } : undefined}
          className="fixed inset-x-2 bottom-2 z-40 flex h-[min(70svh,560px)] flex-col overflow-hidden rounded-2xl border border-line bg-white shadow-xl min-[800px]:inset-x-auto min-[800px]:top-20 min-[800px]:right-4 min-[800px]:bottom-auto min-[800px]:max-h-[90svh] min-[800px]:min-h-[320px] min-[800px]:w-[440px] min-[800px]:max-w-[90vw] min-[800px]:min-w-[320px] min-[800px]:resize"
          data-testid="calculator-panel"
        >
          <div onPointerDown={startDrag} className="flex touch-none items-center gap-2 border-b select-none border-line px-3 py-2 min-[800px]:cursor-move">
            <span
              tabIndex={0}
              onKeyDown={keyMove}
              role="button"
              aria-label="Move calculator with the arrow keys"
              className="hidden rounded text-slate min-[800px]:inline-flex"
              data-testid="calculator-move"
            >
              <GripHorizontal className="size-4" aria-hidden="true" />
            </span>
            <span className="text-sm font-semibold">Calculator</span>
            <div role="radiogroup" aria-label="Calculator type" className="ml-auto flex gap-0.5 rounded-lg bg-canvas p-0.5">
              {tab("graphing", "Graphing")}
              {tab("scientific", "Scientific")}
            </div>
            <button type="button" onClick={() => setOpen(false)} className="inline-flex size-8 cursor-pointer items-center justify-center rounded-lg hover:bg-canvas" aria-label="Close calculator">
              <X className="size-4" aria-hidden="true" />
            </button>
          </div>
          {status === "error" && <p className="px-3 py-2 text-sm text-red-600" role="alert" data-testid="calculator-error">{error}</p>}
          <iframe ref={frame} src={FRAME_SRC} title="Desmos calculator" className="min-h-0 w-full flex-1 border-0" />
        </div>
      )}
    </>
  );
}

/** What a lesson check asks the frame (see embed/desmos.js runCheck). */
export type DesmosCheck =
  | { kind: "point"; x: number; y: number; tol?: number }
  | { kind: "value"; equals: number; latex?: string; tol?: number }
  | { kind: "expression"; latex: string; tol?: number };
export type DesmosInlineHandle = { check: (c: DesmosCheck) => Promise<boolean>; ready: boolean };

/**
 * The calculator inline in a lesson (lesson mode): preset expressions and viewport, the student's work kept
 * for the tab's session under `storageKey`, and `check()` to grade what's on the graph. Renders nothing
 * without a key; the caller shows its own fallback.
 */
export function DesmosInline({ storageKey, preset, handle, className = "" }: {
  storageKey: string;
  preset: DesmosPreset;
  handle: React.MutableRefObject<DesmosInlineHandle | null>;
  className?: string;
}) {
  const frame = useRef<HTMLIFrameElement>(null);
  const [status, setStatus] = useState<"loading" | "ready" | "error">("loading");
  const [error, setError] = useState("");
  const waiting = useRef(new Map<string, (ok: boolean) => void>());
  const live = useRef({ preset });
  live.current = { preset };

  const post = useCallback((msg: Record<string, unknown>) => {
    frame.current?.contentWindow?.postMessage({ source: NS, ...msg }, window.location.origin);
  }, []);

  useEffect(() => {
    const origin = window.location.origin;
    const pending = waiting.current;
    const onMessage = (event: MessageEvent) => {
      if (event.origin !== origin || event.source !== frame.current?.contentWindow) return;
      const d = event.data as (Msg & { id?: string; ok?: boolean }) | null;
      if (!d || d.source !== NS) return;
      if (d.type === "ready") post({ type: "init", apiKey, mode: "lesson", calc: "graphing", tag: "lesson", state: null, preset: live.current.preset, storageKey });
      else if (d.type === "loaded") setStatus("ready");
      else if (d.type === "error") {
        setStatus("error");
        setError(ERRORS[d.reason || ""] || ERRORS.load);
      } else if (d.type === "checked" && d.id) {
        pending.get(d.id)?.(Boolean(d.ok));
        pending.delete(d.id);
      }
    };
    window.addEventListener("message", onMessage);
    return () => {
      window.removeEventListener("message", onMessage);
      post({ type: "flush" });
      pending.forEach((resolve) => resolve(false));
      pending.clear();
    };
  }, [post, storageKey]);

  useEffect(() => {
    handle.current = {
      ready: status === "ready",
      check: (c) =>
        new Promise<boolean>((resolve) => {
          if (status !== "ready") return resolve(false);
          const id = Math.random().toString(36).slice(2);
          waiting.current.set(id, resolve);
          post({ type: "check", id, check: c });
          setTimeout(() => {
            if (waiting.current.delete(id)) resolve(false);
          }, 5000);
        }),
    };
  }, [status, post, handle]);

  if (!apiKey) return null;
  return (
    <div className={`flex flex-col overflow-hidden rounded-2xl border border-line bg-white ${className}`} data-testid="desmos-inline">
      {status === "error" && <p className="px-3 py-2 text-sm text-red-600" role="alert">{error}</p>}
      {status === "loading" && <p className="px-3 py-2 text-sm text-slate" role="status">Loading the calculator…</p>}
      <iframe ref={frame} src={FRAME_SRC} title="Desmos graphing calculator" className="h-[min(60svh,460px)] w-full border-0" />
    </div>
  );
}
