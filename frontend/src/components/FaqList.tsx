import { Minus, Plus } from "lucide-react";
import { useId, useState } from "react";

export type Faq = { q: string; a: string; cat?: string };

/** Accordion of questions. One open at a time; `defaultOpen` = index open on load (-1 for none). */
export function FaqList({ items, defaultOpen = 0, showCategory = false, topBorder = true }: { items: Faq[]; defaultOpen?: number; showCategory?: boolean; topBorder?: boolean }) {
  const [open, setOpen] = useState<string>(items[defaultOpen]?.q ?? "");
  const id = useId();
  return (
    <div className={topBorder ? "border-t border-line" : ""}>
      {items.map((f, i) => {
        const isOpen = open === f.q;
        return (
          <div key={f.q} className="border-b border-line">
            <h3>
              <button
                type="button"
                id={`${id}-q${i}`}
                aria-expanded={isOpen}
                aria-controls={`${id}-a${i}`}
                onClick={() => setOpen(isOpen ? "" : f.q)}
                className="flex w-full cursor-pointer items-center justify-between gap-4 py-5 text-left text-navy"
              >
                <span className="flex flex-col gap-1">
                  {showCategory && f.cat && <span className="font-sans text-xs font-semibold text-blue-deep">{f.cat}</span>}
                  <span className="font-display text-lg font-semibold">{f.q}</span>
                </span>
                {isOpen ? <Minus className="size-5 shrink-0" aria-hidden="true" /> : <Plus className="size-5 shrink-0" aria-hidden="true" />}
              </button>
            </h3>
            <div id={`${id}-a${i}`} role="region" aria-labelledby={`${id}-q${i}`} className={`faq-body ${isOpen ? "open" : ""}`}>
              <p className="min-h-0 overflow-hidden">
                <span className="block max-w-[720px] pb-5 leading-[1.7] text-slate">{f.a}</span>
              </p>
            </div>
          </div>
        );
      })}
    </div>
  );
}
