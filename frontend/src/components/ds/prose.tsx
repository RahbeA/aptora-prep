import { Fragment, type ReactNode } from "react";

/** A fill-in blank ("______") that screen readers announce as "blank". */
function withBlanks(text: string): ReactNode {
  const parts = text.split(/_{3,}/);
  if (parts.length === 1) return text;
  return parts.map((p, k) => (
    <Fragment key={k}>
      {p}
      {k < parts.length - 1 && <><span aria-hidden="true">______</span><span className="sr-only">blank</span></>}
    </Fragment>
  ));
}

/**
 * Question text from the content files: keeps line breaks, turns runs of "•" lines into a real list,
 * and makes blanks readable by screen readers.
 */
export function Prose({ text, className = "", id, paras = false }: { text: string; className?: string; id?: string; paras?: boolean }) {
  // paras: each line and list item's text is marked data-para={index}, counted in order, for the passage highlighter.
  let n = 0;
  const mark = (x: string) => (paras ? <span data-para={n++}>{withBlanks(x)}</span> : withBlanks(x));
  const blocks: ({ list: string[] } | { line: string })[] = [];
  for (const line of text.split("\n")) {
    const bullet = line.match(/^\s*•\s*(.*)$/);
    const last = blocks[blocks.length - 1];
    if (bullet) {
      if (last && "list" in last) last.list.push(bullet[1]);
      else blocks.push({ list: [bullet[1]] });
    } else blocks.push({ line });
  }
  return (
    <div id={id} className={`flex flex-col gap-2 ${className}`}>
      {blocks.map((b, k) =>
        "list" in b ? (
          <ul key={k} className="my-1 list-disc pl-6">{b.list.map((x, j) => <li key={j}>{mark(x)}</li>)}</ul>
        ) : b.line.trim() ? (
          <p key={k}>{mark(b.line)}</p>
        ) : null,
      )}
    </div>
  );
}

/**
 * Plain-text math with square roots drawn properly: "√13" and "√(x + 1)" get a vinculum over the
 * radicand, and screen readers hear "square root of".
 */
export function withRadicals(text: string): ReactNode {
  const re = /√(\(([^()]*)\)|[\w.]+)/g;
  if (!re.test(text)) return text;
  re.lastIndex = 0;
  const out: ReactNode[] = [];
  let at = 0;
  for (let m = re.exec(text); m; m = re.exec(text)) {
    if (m.index > at) out.push(text.slice(at, m.index));
    const inner = m[2] ?? m[1];
    out.push(
      <span key={m.index} className="whitespace-nowrap">
        <span aria-hidden="true">√<span className="border-t border-current pt-px">{inner}</span></span>
        <span className="sr-only">square root of {inner}</span>
      </span>,
    );
    at = m.index + m[0].length;
  }
  out.push(text.slice(at));
  return out;
}
