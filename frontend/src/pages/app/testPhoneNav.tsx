import { BookOpen, ChevronDown, X } from "lucide-react";
import { useEffect, useId, useRef, useState } from "react";

/** Phone layout (under 800px) for the ACT and SAT test runners: the question grid folds into one
 * "Question 4 of 27" button that opens a sheet, and the passage becomes a panel the student can hide. */

export type NavItem = { key: number; label: number; answered: boolean; flagged: boolean };

/** Is the passage open on phones? Remembered for this tab under `key` (one per section or module). */
export function usePassageOpen(key: string) {
  const [open, setOpen] = useState(() => {
    try {
      return sessionStorage.getItem(key) !== "0";
    } catch {
      return true;
    }
  });
  const toggle = () => {
    const next = !open;
    try {
      sessionStorage.setItem(key, next ? "1" : "0");
    } catch {
      // Private mode: the choice still holds until the page reloads.
    }
    setOpen(next);
  };
  return [open, toggle] as const;
}

/** The phone row under the test header: where you are, the question list, and the passage switch. */
export function PhoneTestBar({ items, current, onGo, passage }: {
  items: NavItem[];
  current: number;
  onGo: (idx: number) => void;
  /** Left out when the question has no passage. `controls` is the passage panel's id. */
  passage?: { open: boolean; onToggle: () => void; controls: string };
}) {
  const [listOpen, setListOpen] = useState(false);
  const ref = useRef<HTMLDialogElement>(null);
  const titleId = useId();
  useEffect(() => {
    const d = ref.current;
    if (!d) return;
    if (listOpen && !d.open) d.showModal();
    if (!listOpen && d.open) d.close();
  }, [listOpen]);
  const close = () => setListOpen(false);
  const done = items.filter((it) => it.answered).length;
  const flagged = items.filter((it) => it.flagged).length;

  return (
    <>
    <div className="order-last flex w-full items-center justify-between gap-2 min-[800px]:hidden" data-testid="phone-test-bar">
      <button type="button" aria-haspopup="dialog" onClick={() => setListOpen(true)}
        className="btn btn-secondary btn-sm min-h-11 min-w-0" data-testid="nav-open">
        <span className="truncate">Question {items[current]?.label} of {items.length}</span>
        <span className="sr-only">, open the question list</span>
        <ChevronDown className="size-4 shrink-0" aria-hidden="true" />
      </button>
      {passage && (
        <button type="button" aria-expanded={passage.open} aria-controls={passage.controls} onClick={passage.onToggle}
          className="btn btn-secondary btn-sm min-h-11 shrink-0" data-testid="passage-toggle">
          <BookOpen className="size-4" aria-hidden="true" /> {passage.open ? "Hide passage" : "Show passage"}
        </button>
      )}
    </div>
      {/* A native modal dialog: focus stays inside, Escape closes it, and focus goes back to the button.
          Outside the phone-only row, so widening the window with it open can't hide a modal that is still up. */}
      <dialog ref={ref} onClose={close} onCancel={close} onClick={(e) => e.target === ref.current && close()}
        aria-labelledby={titleId} data-testid="nav-sheet"
        className="mx-auto mt-auto mb-0 w-full max-w-[480px] rounded-t-2xl border border-line p-0 text-navy backdrop:bg-navy/40">
        <div className="flex flex-col gap-3 p-4">
          <div className="flex items-center justify-between gap-2">
            <h2 id={titleId} className="text-lg font-extrabold">Questions</h2>
            <button type="button" onClick={close} aria-label="Close the question list"
              className="grid size-11 cursor-pointer place-items-center rounded-full border border-line bg-white">
              <X className="size-5" aria-hidden="true" />
            </button>
          </div>
          <p className="text-sm text-slate-600" data-testid="nav-counts">
            {done} of {items.length} answered{flagged ? `, ${flagged} flagged` : ""}. Tap a number to go to it.
          </p>
          <nav className="flex flex-wrap gap-2" aria-label="Question navigator">
            {items.map((it, idx) => {
              const cls = it.flagged ? "border-amber-500 bg-amber-50" : it.answered ? "border-blue-deep bg-sky" : "border-line bg-white";
              return (
                <button key={it.key} type="button" aria-current={idx === current ? "step" : undefined}
                  aria-label={`Question ${it.label}${it.answered ? ", answered" : ", blank"}${it.flagged ? ", flagged" : ""}`}
                  onClick={() => { close(); onGo(idx); }}
                  className={`size-11 cursor-pointer rounded-lg border text-sm font-bold ${cls} ${idx === current ? "ring-2 ring-blue-deep" : ""}`}>
                  {it.label}
                </button>
              );
            })}
          </nav>
        </div>
      </dialog>
    </>
  );
}
