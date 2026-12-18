import { withRadicals } from "../ds/prose";
import { DataTable } from "../ds/table";
import type { ActDxReviewItem } from "../../lib/learning";

/** A reviewed question's passage and stem, with the ACT's numbered boxes and underlines ({{n}}, {{n|text}}).
 * Shared by the diagnostic results page and the full-length test review. */
export function markedText(text: string) {
  const parts = text.split(/(\{\{\d+(?:\|[^}]*)?\}\})/g);
  return parts.map((part, i) => {
    const m = part.match(/^\{\{(\d+)(?:\|([^}]*))?\}\}$/);
    if (!m) return <span key={i}>{withRadicals(part)}</span>;
    if (m[2] !== undefined) {
      return (
        <span key={i} className="underline decoration-2 underline-offset-2">
          {m[2]}
          <sup className="ml-0.5 font-sans text-[10px] font-bold no-underline">{m[1]}</sup>
        </span>
      );
    }
    return (
      <span key={i} className="mx-0.5 inline-flex size-5 items-center justify-center rounded border border-navy align-text-bottom text-[11px] font-bold">{m[1]}</span>
    );
  });
}

export function ReviewPassage({ passage }: { passage: NonNullable<ActDxReviewItem["passage"]> }) {
  const paras = passage.paragraphs?.length ? passage.paragraphs : (passage.parts || []).flatMap((p) => p.paragraphs || []);
  const tables = passage.tables || (passage.table ? [passage.table] : []);
  return (
    <article className="mt-2 flex flex-col gap-3 text-[15px] leading-[1.8]">
      {passage.title && <h3 className="font-display text-lg font-extrabold">{passage.title}</h3>}
      {paras.map((p, i) => (
        <p key={i} className="font-passage">{markedText(p)}</p>
      ))}
      {tables.map((t, i) => (
        <div key={i} className="max-w-full overflow-x-auto"><DataTable table={t} /></div>
      ))}
    </article>
  );
}
