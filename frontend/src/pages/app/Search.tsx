import { ArrowUpRight, BookOpen, History, Layers, Network, PencilLine, Search as SearchIcon, X, type LucideIcon } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router";
import { Ace } from "../../components/Ace";
import { AppShell } from "../../components/app/AppShell";
import { Skeleton } from "../../components/ds/feedback";
import { useTitle } from "../../components/learn/bits";
import { accountApi, type SearchGroup, type SearchItem } from "../../lib/account";
import { paths } from "../../routes";
import { useStartSession } from "./Practice";
import { FEATURE_TUTOR } from "../../lib/features";

const ICON: Record<SearchGroup["key"], LucideIcon> = { lessons: BookOpen, skills: Network, questions: PencilLine, flashcards: Layers };
const KEY = "aptora-recent-searches";
const SUGGESTED = ["systems", "transitions", "commas", "slope"];

function readRecent(): string[] {
  try {
    const v = JSON.parse(localStorage.getItem(KEY) || "[]");
    return Array.isArray(v) ? v.filter((x) => typeof x === "string").slice(0, 6) : [];
  } catch {
    return [];
  }
}
function remember(q: string) {
  try {
    localStorage.setItem(KEY, JSON.stringify([q, ...readRecent().filter((x) => x.toLowerCase() !== q.toLowerCase())].slice(0, 6)));
  } catch {
    /* storage unavailable */
  }
}

export default function SearchPage() {
  useTitle("Search");
  return (
    <AppShell role="student">
      <Body />
    </AppShell>
  );
}

function Body() {
  const [params, setParams] = useSearchParams();
  const [q, setQ] = useState(params.get("q") ?? "");
  const [res, setRes] = useState<{ q: string; groups: SearchGroup[] } | null>(null);
  const [failed, setFailed] = useState(false);
  const [recent, setRecent] = useState<string[]>(readRecent);
  const term = q.trim();
  const { start, busy } = useStartSession();

  useEffect(() => {
    if (term.length < 2) return;
    let live = true;
    const t = setTimeout(() => {
      setParams(term ? { q: term } : {}, { replace: true });
      accountApi.search(term)
        .then((r) => {
          if (!live) return;
          setRes(r);
          setFailed(false);
          if (r.groups.length) {
            remember(term);
            setRecent(readRecent());
          }
        })
        .catch(() => live && setFailed(true));
    }, 250);
    return () => {
      live = false;
      clearTimeout(t);
    };
  }, [term, setParams]);

  const fresh = res && res.q.toLowerCase() === term.toLowerCase() ? res : null;
  const loading = term.length >= 2 && !fresh && !failed;
  const total = fresh?.groups.reduce((n, g) => n + g.items.length, 0) ?? 0;
  const chips = recent.length ? recent : SUGGESTED;

  const row = (g: SearchGroup, r: SearchItem, i: number) => {
    const Icon = ICON[g.key];
    const inner = (
      <>
        <Icon className="size-[17px] shrink-0 text-blue-deep" aria-hidden="true" />
        <span className="min-w-0 flex-1">
          <span className="block text-sm font-semibold">{r.title}</span>
          <span className="text-xs text-slate">{r.meta}</span>
        </span>
        <ArrowUpRight className="size-[15px] shrink-0 text-slate-400" aria-hidden="true" />
      </>
    );
    const cls = "flex w-full items-center gap-3 border-b border-slate-100 px-4 py-3 text-left text-navy last:border-0 hover:bg-slate-50";
    return r.question
      ? <button key={i} type="button" disabled={busy} onClick={() => start({ mode: "question", question: r.question })} className={`${cls} cursor-pointer`}>{inner}</button>
      : <Link key={i} to={r.to ?? paths.dashboard} className={cls}>{inner}</Link>;
  };

  return (
    <div className="flex max-w-[860px] flex-col gap-[18px]">
      <h1 className="sr-only">Search</h1>
      <label className="flex h-14 items-center gap-3 rounded-[14px] border-2 border-blue-deep bg-white px-[18px] text-slate shadow-[0_0_0_4px_rgba(52,120,246,0.15)]">
        <SearchIcon className="size-5 shrink-0" aria-hidden="true" />
        <input autoFocus value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search lessons, skills, questions, flashcards" aria-label="Search"
          className="min-w-0 flex-1 bg-transparent text-lg text-navy outline-none" />
        {q && <button type="button" onClick={() => { setQ(""); setRes(null); setParams({}, { replace: true }); }} aria-label="Clear" className="flex cursor-pointer text-slate-400 hover:text-navy"><X className="size-[18px]" /></button>}
      </label>

      {term.length < 2 && (
        <section className="flex flex-col gap-2.5">
          <p className="text-[11px] font-bold tracking-[0.07em] text-slate-400">{recent.length ? "RECENT SEARCHES" : "TRY"}</p>
          <div className="flex flex-wrap gap-2">
            {chips.map((t) => (
              <button key={t} type="button" onClick={() => setQ(t)} className="flex cursor-pointer items-center gap-1.5 rounded-[10px] border border-line bg-white px-3 py-2 text-sm text-navy hover:border-blue">
                {recent.length ? <History className="size-3.5 text-slate" aria-hidden="true" /> : <SearchIcon className="size-3.5 text-slate" aria-hidden="true" />}{t}
              </button>
            ))}
          </div>
        </section>
      )}

      {loading && <div className="flex flex-col gap-2"><Skeleton className="h-4 w-32" /><Skeleton className="h-28 w-full rounded-[14px]" /></div>}
      {failed && <p className="text-sm text-slate" role="alert">Search isn't available right now. Check your connection and try again.</p>}
      {fresh && <p className="sr-only" aria-live="polite">{total} result{total === 1 ? "" : "s"}</p>}

      {fresh?.groups.map((g) => (
        <section key={g.key} className="flex flex-col gap-2" aria-label={g.label}>
          <p className="text-[11px] font-bold tracking-[0.07em] text-slate-400">{g.label.toUpperCase()} · {g.items.length}</p>
          <div className="overflow-hidden rounded-[14px] border border-line bg-white">{g.items.map((r, i) => row(g, r, i))}</div>
        </section>
      ))}

      {fresh && !fresh.groups.length && (
        <div className="flex flex-col items-center gap-2.5 rounded-2xl border border-dashed border-slate-300 bg-white px-5 py-12 text-center">
          <Ace mood="confused" skin="student" interactive={false} className="size-[60px]" />
          <p className="font-display text-lg font-bold">No results for “{term}”</p>
          <p className="text-sm text-slate">Try a skill name like “slope” or “commas”{FEATURE_TUTOR ? <>, or <Link to={paths.tutor} className="font-semibold text-blue-deep">ask Ace</Link></> : null}.</p>
        </div>
      )}
    </div>
  );
}
