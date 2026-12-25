import { BookOpen } from "lucide-react";
import { useState } from "react";
import { Dialog } from "../ds/feedback";

const FORMULAS: [string, string][] = [
  ["Circle", "A = πr², C = 2πr"],
  ["Rectangle", "A = ℓw"],
  ["Triangle", "A = ½bh"],
  ["Pythagorean theorem", "c² = a² + b²"],
  ["Right triangle with 30° and 60° angles", "sides x, x√3 and 2x"],
  ["Right triangle with two 45° angles", "sides s, s and s√2"],
  ["Rectangular prism", "V = ℓwh"],
  ["Cylinder", "V = πr²h"],
  ["Sphere", "V = (4/3)πr³"],
  ["Cone", "V = (1/3)πr²h"],
  ["Pyramid", "V = (1/3)ℓwh"],
];

const FACTS = [
  "A circle has 360 degrees of arc, which is 2π radians.",
  "The angles of a triangle add up to 180°.",
];

/** Math formulas, opened from the test header. */
export function ReferenceSheet({ className = "" }: { className?: string }) {
  const [open, setOpen] = useState(false);
  return (
    <>
      <button type="button" className={`btn btn-secondary btn-sm min-h-9 ${className}`} onClick={() => setOpen(true)} data-testid="reference-open">
        <BookOpen className="size-4" aria-hidden="true" /> Reference
      </button>
      {/* Mounted only while open: the page's other Dialog uses the same title id. */}
      {open && <Dialog open onClose={() => setOpen(false)} title="Reference sheet"
        actions={<button type="button" className="btn btn-primary btn-sm" onClick={() => setOpen(false)}>Close</button>}>
        <dl className="grid gap-x-6 gap-y-2 text-sm sm:grid-cols-[auto_1fr]" data-testid="reference-sheet">
          {FORMULAS.map(([name, f]) => (
            <div key={name} className="contents">
              <dt className="font-semibold text-navy">{name}</dt>
              <dd className="font-display tabular-nums">{f}</dd>
            </div>
          ))}
        </dl>
        <ul className="mt-3 flex list-disc flex-col gap-1 pl-5 text-sm text-slate-600">
          {FACTS.map((f) => <li key={f}>{f}</li>)}
        </ul>
      </Dialog>}
    </>
  );
}
