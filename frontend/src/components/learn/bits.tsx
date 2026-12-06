import { BookOpen, BookOpenText, ChevronRight, FlaskConical, Sigma, SpellCheck, type LucideIcon } from "lucide-react";
import { Fragment, useEffect, useState, type ReactNode } from "react";
import { Link } from "react-router";
import type { Box } from "../../lib/courses";
import { DataTable } from "../ds/table";

const ICONS: Record<string, LucideIcon> = { sigma: Sigma, "book-open-text": BookOpenText, "spell-check": SpellCheck, "book-open": BookOpen, "flask-conical": FlaskConical };
export const courseIcon = (name: string) => ICONS[name] ?? BookOpen;

/** True while the viewport is at least `px` wide. */
export function useMinWidth(px: number) {
  const query = `(min-width: ${px}px)`;
  const [match, setMatch] = useState(() => typeof window !== "undefined" && window.matchMedia(query).matches);
  useEffect(() => {
    const m = window.matchMedia(query);
    const on = () => setMatch(m.matches);
    on();
    m.addEventListener("change", on);
    return () => m.removeEventListener("change", on);
  }, [query]);
  return match;
}

/** Set the tab title once data has loaded. */
export function useTitle(title: string | undefined) {
  useEffect(() => {
    if (title) document.title = `${title} | Aptora`;
  }, [title]);
}

export function Crumbs({ items }: { items: { label: string; to?: string }[] }) {
  return (
    <nav aria-label="Breadcrumb" className="flex flex-wrap items-center gap-1.5 text-[13px] text-slate">
      {items.map((it, i) => (
        <Fragment key={it.label + i}>
          {i > 0 && <ChevronRight className="size-3.5" aria-hidden="true" />}
          {it.to ? (
            <Link to={it.to} className="text-slate hover:text-navy">{it.label}</Link>
          ) : (
            <span className={i === items.length - 1 ? "font-semibold text-navy" : ""} aria-current={i === items.length - 1 ? "page" : undefined}>{it.label}</span>
          )}
        </Fragment>
      ))}
    </nav>
  );
}

/** Three mastery segments in the design's card style. `invert` for navy (mastered) cards. */
export function Segs({ level, invert = false, size = "sm", muted = false, label }: { level: number; invert?: boolean; size?: "xs" | "sm" | "md" | "lg"; muted?: boolean; label?: string }) {
  const dim = { xs: "h-[5px] w-[13px]", sm: "h-1.5 w-3.5", md: "h-[7px] w-3.5", lg: "h-2.5 w-[22px]" }[size];
  const on = invert ? "bg-[#93c5fd]" : level === 3 ? "bg-navy" : "bg-blue";
  return (
    <span className="flex gap-[3px]" role="img" aria-label={label ?? `Mastery: ${["Not started", "Familiar", "Proficient", "Mastered"][level]}`}>
      {[1, 2, 3].map((i) => (
        <span key={i} className={`${dim} rounded-[2px] ${!muted && i <= level ? on : invert ? "bg-white/20" : "bg-line"}`} />
      ))}
    </span>
  );
}

/** Inline text with **bold** and [[highlight]]. */
export function Rich({ text, mark = "bg-[#dbe8fe]" }: { text: string; mark?: string }) {
  const parts = text.split(/(\*\*[^*]+\*\*|\[\[[^\]]+\]\])/g).filter(Boolean);
  return (
    <>
      {parts.map((p, i) =>
        p.startsWith("**") ? <strong key={i} className="font-semibold text-navy">{p.slice(2, -2)}</strong>
        : p.startsWith("[[") ? <mark key={i} className={`rounded px-1 text-inherit ${mark}`}>{p.slice(2, -2)}</mark>
        : <Fragment key={i}>{p}</Fragment>,
      )}
    </>
  );
}

/** Math lines, a passage, a table or plain text, as used in lesson steps. */
export function BoxView({ box, tone = "plain", children }: { box: Box; tone?: "plain" | "soft"; children?: ReactNode }) {
  const frame = `rounded-[14px] border border-line p-[18px] ${tone === "soft" ? "bg-canvas" : "bg-white"}`;
  if (box.table) return <div className={frame}><DataTable table={box.table} /></div>;
  if (box.quote) return <blockquote className={`${frame} font-passage text-[19px] leading-[1.7] text-navy`}><Rich text={box.quote} /></blockquote>;
  if (box.text) return <p className={`${frame} text-[17px] leading-relaxed`}><Rich text={box.text} /></p>;
  return (
    <div className={`${frame} font-mono text-[17px] leading-[2] text-navy`}>
      {(box.lines ?? []).map((l, i) => <MathLine key={i} line={l} />)}
      {children}
    </div>
  );
}

/** One monospace line. A line of dashes draws the "sum" rule. */
export function MathLine({ line, className = "" }: { line: string; className?: string }) {
  if (/^[—-]{3,}$/.test(line.trim())) return <div className="my-1 border-t-2 border-navy" aria-hidden="true" />;
  return <div className={`whitespace-pre-wrap ${className}`}><Rich text={line} /></div>;
}

export const statusSub = (status: string, level: number) =>
  status === "current" ? "You are here"
  : status === "locked" ? "Needs prerequisite"
  : ["Not started", "Familiar", "Proficient", "Mastered"][level];
