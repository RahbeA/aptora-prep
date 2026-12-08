import { Check, X } from "lucide-react";
import { useRef, type KeyboardEvent, type ReactNode } from "react";

/** Arrow keys move between the radios of a group and pick as they go, like native radio buttons. */
export function useRadioKeys(count: number, current: number | null, pick: (i: number) => void, disabled = false) {
  const refs = useRef<(HTMLElement | null)[]>([]);
  const onKeyDown = (i: number) => (e: KeyboardEvent) => {
    if (disabled) return;
    const step = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key];
    if (step === undefined && e.key !== "Home" && e.key !== "End") return;
    e.preventDefault();
    const next = e.key === "Home" ? 0 : e.key === "End" ? count - 1 : (i + (step ?? 0) + count) % count;
    pick(next);
    refs.current[next]?.focus();
  };
  const tabIndex = (i: number) => ((current ?? 0) === i ? 0 : -1);
  const ref = (i: number) => (el: HTMLElement | null) => void (refs.current[i] = el);
  return { onKeyDown, tabIndex, ref };
}

export type Mark = "none" | "selected" | "right" | "wrong" | "fine";

/** The tone of a row or card for a mark. Colour is never the only signal: pair it with MarkNote. */
export const tone = (m: Mark) =>
  ({
    none: "border-slate-300 bg-white",
    selected: "border-blue-deep bg-sky",
    right: "border-green-600 bg-green-50",
    wrong: "border-red-500 bg-red-50",
    fine: "border-slate-300 bg-canvas",
  })[m];

/** The round badge at the start of a row: a letter or number, or a check or cross once graded. */
export function Badge({ mark, children, square = false }: { mark: Mark; children: ReactNode; square?: boolean }) {
  const cls = {
    none: "border-[1.5px] border-slate-300 bg-white text-slate-600",
    selected: "bg-blue-deep text-white",
    right: "bg-green-700 text-white",
    wrong: "bg-red-600 text-white",
    fine: "bg-slate-100 text-slate-600",
  }[mark];
  return (
    <span className={`grid size-[30px] shrink-0 place-items-center text-[13px] font-bold ${square ? "rounded-[9px]" : "rounded-full"} ${cls}`} aria-hidden="true">
      {mark === "right" ? <Check className="size-4" strokeWidth={3} /> : mark === "wrong" ? <X className="size-4" strokeWidth={3} /> : children}
    </span>
  );
}

/** The words that go with a mark, e.g. "Your answer, correct". */
export function MarkNote({ mark, children }: { mark: Mark; children: ReactNode }) {
  if (!children) return null;
  const c = { none: "text-slate-600", selected: "text-blue-deep", right: "text-green-700", wrong: "text-red-700", fine: "text-slate-600" }[mark];
  return <span className={`shrink-0 text-[13px] font-semibold ${c}`}>{children}</span>;
}

/** A polite live region for "moved to position 3 of 5" style announcements. */
export function Say({ children }: { children: ReactNode }) {
  return <p aria-live="polite" className="min-h-[22px] text-sm leading-normal text-slate-600">{children}</p>;
}
