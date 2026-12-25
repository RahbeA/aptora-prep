/** Test tools shared by the ACT practice-test runner and the ACT diagnostic: the timer (with hide), the
 * question navigator, mark-for-review lists, the answer eliminator and the passage highlighter.
 * Eliminations and highlights are kept on the server (learning/test_tools.py), so they survive a reload. */
import { Eye, EyeOff, Highlighter, Undo2 } from "lucide-react";
import { useCallback, useEffect, useRef, useState, type KeyboardEvent, type ReactNode, type RefObject } from "react";
import type { Range3, TestTools, ToolUpdate } from "../../lib/learning";
import { AnswerChoice } from "../ds/controls";
import { afterFailedSave, createKeyedSaver, createTabOrder, resyncAfterTimeout, toggleRanges } from "./testTools.math.ts";

export type { Range3 };
export { toggleRanges };

const mmss = (s: number) => `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`;
const HIDE_KEY = "aptora:test-timer-hidden";
const ALWAYS_SHOW = 5 * 60; // the timer comes back for the last five minutes

/** The section clock. Students can hide it; it shows itself again for the last five minutes. */
export function TestTimer({ timeLeft }: { timeLeft: number }) {
  const [hidden, setHidden] = useState(() => {
    try {
      return localStorage.getItem(HIDE_KEY) === "1";
    } catch {
      return false;
    }
  });
  const toggle = () => {
    const next = !hidden;
    setHidden(next);
    try {
      localStorage.setItem(HIDE_KEY, next ? "1" : "0");
    } catch {
      /* private mode: still toggles for this page */
    }
  };
  const forced = timeLeft <= ALWAYS_SHOW;
  const show = !hidden || forced;
  return (
    <div className="flex items-center gap-1.5">
      {show ? (
        <span role="timer" aria-label={`${Math.ceil(timeLeft / 60)} minutes left`} className={`font-mono text-lg font-bold tabular-nums ${timeLeft < 60 ? "text-red-600" : ""}`} data-testid="timer">{mmss(timeLeft)}</span>
      ) : (
        <span className="text-sm text-slate" data-testid="timer-hidden">Timer hidden</span>
      )}
      {!forced && (
        <button type="button" onClick={toggle} aria-pressed={hidden} className="btn btn-ghost btn-sm min-h-9 px-2 text-xs" data-testid="timer-toggle">
          {hidden ? <Eye className="size-4" aria-hidden="true" /> : <EyeOff className="size-4" aria-hidden="true" />}
          {hidden ? "Show" : "Hide"}
          <span className="sr-only"> timer</span>
        </button>
      )}
    </div>
  );
}

/** Numbered buttons for every question: answered, blank and flagged at a glance. */
export function QuestionNavigator({ items, current, onGo }: {
  items: { key: number; label: number; answered: boolean; flagged: boolean }[];
  current: number;
  onGo: (idx: number) => void;
}) {
  return (
    <nav className="flex flex-wrap gap-1.5" aria-label="Question navigator" data-testid="navigator">
      {items.map((it, idx) => {
        const cls = it.flagged ? "border-amber-500 bg-amber-50" : it.answered ? "border-blue-deep bg-sky" : "border-line bg-white";
        return (
          <button key={it.key} type="button" aria-current={idx === current ? "step" : undefined}
            aria-label={`Question ${it.label}${it.answered ? ", answered" : ", blank"}${it.flagged ? ", flagged" : ""}`}
            onClick={() => onGo(idx)}
            className={`size-8 cursor-pointer rounded-lg border text-xs font-bold ${cls} ${idx === current ? "ring-2 ring-blue-deep" : ""}`}>
            {it.label}
          </button>
        );
      })}
    </nav>
  );
}

/** Question numbers to go back to before submitting (blank or flagged). */
export function ReviewList({ label, items, onGo }: { label: string; items: { num: number; idx: number }[]; onGo: (idx: number) => void }) {
  if (!items.length) return null;
  return (
    <div className="mt-3" data-testid={`review-${label.toLowerCase()}`}>
      <p className="text-xs font-semibold text-slate">{label}</p>
      <div className="mt-1 flex flex-wrap gap-1.5">
        {items.map(({ num, idx }) => (
          <button key={idx} type="button" onClick={() => onGo(idx)} aria-label={`Go to question ${num}`}
            className="size-8 cursor-pointer rounded-lg border border-line bg-white text-xs font-bold hover:border-blue-deep">{num}</button>
        ))}
      </div>
    </div>
  );
}

/** Answer choices with a strike-out button beside each. Striking the chosen answer clears it;
 * choosing a struck answer brings it back. */
export function ChoiceList({ qid, letters, choices, choice, eliminated, onChoose, onEliminate, render }: {
  qid: number;
  letters: string[];
  choices: string[];
  choice: number | null;
  eliminated: number[];
  onChoose: (k: number | null) => void;
  onEliminate: (ks: number[]) => void;
  render: (c: string) => ReactNode;
}) {
  const out = new Set(eliminated);
  const toggle = (k: number) => {
    const next = new Set(out);
    if (next.has(k)) next.delete(k);
    else {
      next.add(k);
      if (choice === k) onChoose(null);
    }
    onEliminate([...next].sort((a, b) => a - b));
  };
  const choose = (k: number) => {
    if (out.has(k)) onEliminate([...out].filter((x) => x !== k));
    onChoose(k);
  };
  return (
    <div className="flex flex-col gap-2" role="radiogroup" aria-label="Answer">
      {choices.map((c, k) => {
        const letter = letters[k] || "ABCDE"[k];
        const struck = out.has(k);
        return (
          <div key={`${qid}-${k}`} className="flex items-center gap-2" data-testid={`choice-${k}`} data-eliminated={struck || undefined}>
            <div className={`min-w-0 flex-1 ${struck ? "opacity-50" : ""}`}>
              {/* Key by question too, so a choice button is never reused across questions. */}
              <AnswerChoice letter={letter} state={choice === k ? "selected" : "default"} radio onClick={() => choose(k)}>
                <span className={struck ? "line-through decoration-2" : ""}>{render(c)}</span>
                {struck && <span className="sr-only"> (eliminated)</span>}
              </AnswerChoice>
            </div>
            <button type="button" aria-pressed={struck} onClick={() => toggle(k)} data-testid={`eliminate-${k}`}
              aria-label={struck ? `Bring back choice ${letter}` : `Eliminate choice ${letter}`}
              title={struck ? "Bring back" : "Eliminate"}
              className={`grid size-11 shrink-0 cursor-pointer place-items-center rounded-full border text-xs font-bold ${struck ? "border-navy bg-navy text-white" : "border-line bg-white text-slate hover:border-navy"}`}>
              {struck ? <Undo2 className="size-4" aria-hidden="true" /> : <span className="line-through decoration-2">{letter}</span>}
            </button>
          </div>
        );
      })}
    </div>
  );
}

const empty = (t?: TestTools): TestTools => ({ highlights: t?.highlights || {}, eliminated: t?.eliminated || {} });
const applyTool = (t: TestTools, u: ToolUpdate): TestTools =>
  u.tool === "eliminated"
    ? { ...t, eliminated: { ...t.eliminated, [String(u.question)]: u.choices } }
    : { ...t, highlights: { ...t.highlights, [u.passage]: u.ranges } };

/** Put one key (the update's question or passage) back to its value in `from`. */
function restoreTool(t: TestTools, from: TestTools, u: ToolUpdate): TestTools {
  if (u.tool === "eliminated") {
    const k = String(u.question);
    const { [k]: _drop, ...rest } = t.eliminated;
    return { ...t, eliminated: k in from.eliminated ? { ...rest, [k]: from.eliminated[k] } : rest };
  }
  const { [u.passage]: _drop, ...rest } = t.highlights;
  return { ...t, highlights: u.passage in from.highlights ? { ...rest, [u.passage]: from.highlights[u.passage] } : rest };
}

/** Tool state for one sitting, saved to the server as it changes: one save at a time per question or passage,
 * newest change wins, and a refused save puts that question or passage back to what was last saved. A save that
 * timed out may still have landed, so after a short wait `reload` (the sitting's tools as the server has them) is
 * read and that question or passage shows the server's value, unless it changed meanwhile. */
export function useTestTools(initial: TestTools | undefined, send: (u: ToolUpdate, signal: AbortSignal) => Promise<unknown>,
  onError: (msg: string) => void, reload?: () => Promise<TestTools | undefined>) {
  const [tools, setTools] = useState<TestTools>(() => empty(initial));
  const seeded = useRef(initial);
  const confirmed = useRef<TestTools>(empty(initial)); // what the server has
  const live = useRef({ send, onError, reload });
  live.current = { send, onError, reload };
  useEffect(() => {
    if (initial && initial !== seeded.current) {
      seeded.current = initial;
      confirmed.current = empty(initial);
      setTools(empty(initial));
    }
  }, [initial]);
  const keyOf = (u: ToolUpdate) => (u.tool === "eliminated" ? `e:${u.question}` : `h:${u.passage}`);
  const changes = useRef(new Map<string, number>()); // per key: bumped on every edit and every confirmed save
  const bump = (k: string) => changes.current.set(k, (changes.current.get(k) ?? 0) + 1);
  // Keys whose last outcome is unknown: a save timed out and may still land. Cleared by a save or a re-read.
  const uncertain = useRef(new Set<string>());
  const alive = useRef(true);
  const sleeps = useRef(new Set<ReturnType<typeof setTimeout>>());
  const [order] = useState(() => createTabOrder());
  const [save] = useState(() =>
    createKeyedSaver<ToolUpdate>({
      key: keyOf,
      // tab + seq: the server ignores a write older than this tab's last one for its key, so a slow save that timed out
      // here can't land later and undo a newer one.
      send: (u, signal) => live.current.send({ ...u, tab: order.tab, seq: order.next() }, signal),
      saved: (u, result) => {
        const k = keyOf(u);
        bump(k);
        uncertain.current.delete(k);
        // The PUT answers with the open unit's tools as stored: take the server's value for this key.
        const server = (result as { tools?: TestTools } | undefined)?.tools;
        confirmed.current = server ? restoreTool(confirmed.current, empty(server), u) : applyTool(confirmed.current, u);
        if (server && !save.busy(k)) setTools((t) => restoreTool(t, confirmed.current, u));
      },
      failed: (u, timedOut) => {
        const k = keyOf(u);
        const next = afterFailedSave(timedOut, uncertain.current.has(k));
        if (timedOut) uncertain.current.add(k);
        if (next.rollback) setTools((t) => restoreTool(t, confirmed.current, u));
        live.current.onError(u.tool === "eliminated" ? "That elimination didn't save." : "That highlight didn't save.");
        if (next.reread) void resync(u);
      },
    }),
  );
  useEffect(() => {
    alive.current = true;
    save.resume();
    return () => {
      // Leaving the page or the section: no more timers, state reads or setTools.
      alive.current = false;
      save.dispose();
      for (const t of sleeps.current) clearTimeout(t);
      sleeps.current.clear();
    };
  }, [save]);
  // After a timeout: show what the server really has for that question or passage, unless it changed since.
  const resync = (u: ToolUpdate) => {
    const k = keyOf(u);
    return resyncAfterTimeout<TestTools>({
      stamp: () => changes.current.get(k) ?? 0,
      alive: () => alive.current,
      sleep: (ms) => new Promise<void>((done) => {
        const t = setTimeout(() => {
          sleeps.current.delete(t);
          done();
        }, ms);
        sleeps.current.add(t);
      }),
      read: () => live.current.reload?.() ?? Promise.resolve(undefined),
      apply: (server) => {
        if (save.busy(k)) return;
        uncertain.current.delete(k);
        confirmed.current = restoreTool(confirmed.current, empty(server), u);
        setTools((t) => restoreTool(t, confirmed.current, u));
      },
    });
  };
  const update = useCallback((u: ToolUpdate) => {
    bump(keyOf(u));
    setTools((t) => applyTool(t, u));
    save(u);
  }, [save]);
  return { tools, update };
}

// ---------- Highlighter ----------

type HighlightRegistry = { set: (name: string, h: unknown) => void; delete: (name: string) => void };
const HL_NAME = "aptora-passage";

function registry(): HighlightRegistry | null {
  const css = (globalThis as { CSS?: { highlights?: HighlightRegistry } }).CSS;
  return css?.highlights && "Highlight" in globalThis ? css.highlights : null;
}

export const canHighlight = () => typeof window !== "undefined" && registry() !== null;

/** The paragraph text element `[data-para]` an offset counts within, and a DOM point for an offset in it. */
function pointAt(el: Element, offset: number): [Node, number] | null {
  const walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
  let left = offset;
  let last: Text | null = null;
  for (let n = walk.nextNode() as Text | null; n; n = walk.nextNode() as Text | null) {
    if (left <= n.data.length) return [n, left];
    left -= n.data.length;
    last = n;
  }
  return last ? [last, last.data.length] : null;
}

function offsetIn(el: Element, node: Node, offset: number) {
  const r = document.createRange();
  r.setStart(el, 0);
  r.setEnd(node, offset);
  return r.toString().length;
}

/** Paints `ranges` over the passage in `root` (CSS Custom Highlight API, so React's DOM is never touched) and
 * returns handlers for the highlight button and the passage's keyboard selection. */
export function usePassageHighlighter(root: RefObject<HTMLElement | null>, ranges: Range3[], onChange: (r: Range3[]) => void, anchor?: string) {
  useEffect(() => {
    const reg = registry();
    const el = root.current;
    if (!reg || !el) return;
    const HighlightCtor = (globalThis as unknown as { Highlight: new (...r: Range[]) => unknown }).Highlight;
    const doms: Range[] = [];
    for (const [p, s, e] of ranges) {
      const para = el.querySelector(`[data-para="${p}"]`);
      if (!para) continue;
      const a = pointAt(para, s);
      const b = pointAt(para, e);
      if (!a || !b) continue;
      const r = document.createRange();
      r.setStart(a[0], a[1]);
      r.setEnd(b[0], b[1]);
      doms.push(r);
    }
    reg.set(HL_NAME, new HighlightCtor(...doms));
    return () => reg.delete(HL_NAME);
  });

  /** Highlight the current selection (or remove it if it's all highlighted already). Returns false if nothing
   * in the passage is selected. */
  const apply = useCallback(() => {
    const el = root.current;
    const sel = window.getSelection();
    if (!el || !sel || sel.isCollapsed || !sel.rangeCount) return false;
    const r = sel.getRangeAt(0);
    if (!el.contains(r.commonAncestorContainer)) return false;
    const add: Range3[] = [];
    el.querySelectorAll("[data-para]").forEach((para) => {
      if (!r.intersectsNode(para)) return;
      const p = Number(para.getAttribute("data-para"));
      const s = para.contains(r.startContainer) ? offsetIn(para, r.startContainer, r.startOffset) : 0;
      const e = para.contains(r.endContainer) ? offsetIn(para, r.endContainer, r.endOffset) : (para.textContent || "").length;
      if (e > s) add.push([p, s, e]);
    });
    if (!add.length) return false;
    onChange(toggleRanges(ranges, add));
    sel.removeAllRanges();
    return true;
  }, [root, ranges, onChange]);

  /** Keyboard selection inside the focused passage: Shift+arrows select by word (left/right) or line
   * (up/down) starting at the current question's marker; H highlights; Escape clears the selection. */
  const onKeyDown = useCallback((ev: KeyboardEvent<HTMLElement>) => {
    const el = root.current;
    const sel = window.getSelection() as (Selection & { modify?: (a: string, d: string, g: string) => void }) | null;
    if (!el || !sel) return;
    const arrows: Record<string, [string, string]> = { ArrowRight: ["forward", "word"], ArrowLeft: ["backward", "word"], ArrowDown: ["forward", "line"], ArrowUp: ["backward", "line"] };
    if (ev.shiftKey && arrows[ev.key] && sel.modify) {
      ev.preventDefault();
      if (!sel.rangeCount || !el.contains(sel.anchorNode)) {
        const start = (anchor && el.querySelector(anchor)) || el.querySelector("[data-para]");
        const at = start && pointAt(start, 0);
        if (!at) return;
        sel.collapse(at[0], at[1]);
      }
      sel.modify("extend", ...arrows[ev.key]);
    } else if ((ev.key === "h" || ev.key === "H") && !ev.metaKey && !ev.ctrlKey && !ev.altKey) {
      if (apply()) ev.preventDefault();
    } else if (ev.key === "Escape" && sel.rangeCount && el.contains(sel.anchorNode)) {
      sel.removeAllRanges();
    }
  }, [root, anchor, apply]);

  return { apply, onKeyDown };
}

/** The passage with its highlighter bar. `children` renders the passage text, with each paragraph's text in
 * an element marked `data-para={index}`. */
export function HighlightablePassage({ passageRef, ranges, onChange, current, children }: {
  passageRef: string;
  ranges: Range3[];
  onChange: (ranges: Range3[]) => void;
  current?: number;
  children: ReactNode;
}) {
  const box = useRef<HTMLDivElement>(null);
  const [hint, setHint] = useState("");
  const { apply, onKeyDown } = usePassageHighlighter(box, ranges, onChange, current !== undefined ? `[data-q="${current}"]` : undefined);
  useEffect(() => setHint(""), [passageRef]);
  if (!canHighlight()) return <>{children}</>;
  const helpId = `hl-help-${passageRef}`;
  return (
    <div className="flex flex-col gap-2">
      <div className="flex flex-wrap items-center gap-2 border-b border-line pb-2" data-testid="highlighter">
        {/* mousedown would clear the selection before the click lands, so keep it */}
        <button type="button" className="btn btn-secondary btn-sm min-h-9" onMouseDown={(e) => e.preventDefault()}
          onClick={() => setHint(apply() ? "" : "Select some passage text first, then press Highlight.")} data-testid="highlight">
          <Highlighter className="size-4" aria-hidden="true" /> Highlight
        </button>
        {ranges.length > 0 && (
          <button type="button" className="btn btn-ghost btn-sm min-h-9" onClick={() => onChange([])} data-testid="clear-highlights">Clear highlights</button>
        )}
        <span className="text-xs text-slate" role="status">{hint}</span>
      </div>
      <p id={helpId} className="sr-only">Passage. To highlight from the keyboard, hold Shift and use the arrow keys to select text, then press H. Pressing H on highlighted text removes it.</p>
      <div ref={box} tabIndex={0} aria-describedby={helpId} onKeyDown={onKeyDown} data-testid="passage"
        className="rounded-lg outline-none focus-visible:ring-2 focus-visible:ring-blue-deep focus-visible:ring-offset-2">
        {children}
      </div>
    </div>
  );
}
