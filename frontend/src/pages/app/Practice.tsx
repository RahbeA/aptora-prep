import { ArrowRight, Bookmark, ChevronDown, ChevronRight, ChevronUp, List, RotateCcw, Search, SlidersHorizontal, Timer, X, Zap } from "lucide-react";
import { useEffect, useState, type ReactNode } from "react";
import { Link, useNavigate, useSearchParams } from "react-router";
import { Ace, AceEngine } from "../../components/Ace";
import { AppShell } from "../../components/app/AppShell";
import { SectionTabs } from "../../components/app/SectionTabs";
import { CardSkeleton, ErrorState, useToast } from "../../components/ds/feedback";
import { Segs, useTitle } from "../../components/learn/bits";
import { ApiError } from "../../lib/api";
import { levelName, useLoad } from "../../lib/courses";
import { fmtDate } from "../../lib/learning";
import { practiceApi, tutorApi, type PracticeHome, type ReviewData, type SearchResult, type StartOptions } from "../../lib/practice";
import { FEATURE_TUTOR } from "../../lib/features";
import { paths } from "../../routes";
import { kindFor } from "../../components/learn/questions/registry";

/** Start a practice session and open it. Shows a toast if there's nothing to practice. */
export function useStartSession() {
  const navigate = useNavigate();
  const toast = useToast();
  const [busy, setBusy] = useState(false);
  const start = async (o: StartOptions) => {
    if (busy) return;
    setBusy(true);
    try {
      const { id } = await practiceApi.start(o);
      navigate(`/app/practice/session/${id}`);
    } catch (e) {
      toast.show({ tone: "dark", text: e instanceof ApiError ? e.message : "Couldn't start practice. Try again." });
    } finally {
      setBusy(false);
    }
  };
  return { start, busy };
}

/** Open a chat with Ace about a question. */
export function useAskAce() {
  const navigate = useNavigate();
  const toast = useToast();
  return async (question: number) => {
    try {
      const { id } = await tutorApi.start("mistake", { question });
      navigate(`${paths.tutor}/${id}`);
    } catch {
      toast.show({ tone: "dark", text: "Couldn't open a chat with Ace. Try again." });
    }
  };
}

const MINUTES: Record<number, number> = { 5: 6, 10: 12, 20: 25 };

export default function PracticePage() {
  return (
    <AppShell role="student">
      <div className="mx-auto flex w-full max-w-[880px] flex-col gap-5">
        <SectionTabs group="practice" />
        <h1 className="text-[clamp(28px,3.6vw,38px)] font-extrabold tracking-[-0.025em]">Practice</h1>
        <PracticeBody />
      </div>
    </AppShell>
  );
}

function PracticeBody() {
  const { data, error, reload } = useLoad("practice-home", practiceApi.home);
  const [q, setQ] = useState("");
  const [browse, setBrowse] = useState(false);
  useTitle("Practice");
  const searching = !!q.trim() || browse;
  return (
    <>
      <label className="flex h-[52px] items-center gap-2.5 rounded-2xl border border-line bg-white pl-4 pr-2 text-slate-400 focus-within:border-blue focus-within:ring-4 focus-within:ring-blue/20">
        <Search className="size-[19px] shrink-0" aria-hidden="true" />
        <input value={q} onChange={(e) => setQ(e.target.value)} aria-label="Search questions"
          placeholder={data ? `Search ${data.total} questions by skill or topic` : "Search questions by skill or topic"}
          className="min-w-0 flex-1 bg-transparent text-base text-navy outline-none" />
        {searching && (
          <button type="button" onClick={() => (setQ(""), setBrowse(false))} aria-label="Clear search" className="grid size-9 cursor-pointer place-items-center rounded-[10px] bg-slate-100 text-slate-600">
            <X className="size-4" aria-hidden="true" />
          </button>
        )}
      </label>
      {searching ? (
        <SearchResults q={q} onClear={() => (setQ(""), setBrowse(false))} />
      ) : error ? (
        <ErrorState title="Couldn't load practice" onRetry={reload} />
      ) : !data ? (
        <CardSkeleton />
      ) : (
        <Home data={data} onBrowse={() => setBrowse(true)} />
      )}
    </>
  );
}

function Home({ data, onBrowse }: { data: PracticeHome; onBrowse: () => void }) {
  const [params, setParams] = useSearchParams();
  const skillSlug = params.get("skill");
  const preset = skillSlug ? data.subjects.flatMap((s) => s.skills).find((s) => s.slug === skillSlug) : undefined;
  const { start, busy } = useStartSession();
  const [custom, setCustom] = useState(false);
  const DEF = { subject: "both", focus: "weak", length: 10, level: "mixed" } as const;
  const [set, setSet] = useState<null | { subject: string; focus: StartOptions["focus"]; length: number; level: StartOptions["level"] }>(null);
  const cur = set ?? DEF;
  const [tab, setTab] = useState(data.subjects[0]?.slug ?? "");
  const subject = data.subjects.find((s) => s.slug === tab) ?? data.subjects[0];

  const knobs: { key: keyof typeof cur; label: string; opts: { v: string | number; l: string }[] }[] = [
    { key: "subject", label: "SUBJECT", opts: [{ v: "both", l: "Both" }, ...data.subjects.map((s) => ({ v: s.slug, l: s.title.replace(/^(SAT|ACT) /, "") }))] },
    { key: "focus", label: "FOCUS", opts: [{ v: "weak", l: "Weak skills" }, { v: "mistakes", l: "Mistakes" }, { v: "new", l: "New material" }, { v: "any", l: "Anything" }] },
    { key: "length", label: "LENGTH", opts: [{ v: 5, l: "5" }, { v: 10, l: "10" }, { v: 20, l: "20" }] },
    { key: "level", label: "LEVEL", opts: [{ v: "mixed", l: "Mixed" }, { v: "easy", l: "Easy" }, { v: "medium", l: "Medium" }, { v: "hard", l: "Hard" }] },
  ];

  let hero: { kicker: string; title: string; meta: string; go: () => void; disabled?: boolean };
  if (preset) {
    hero = preset.questions
      ? { kicker: `ONE SKILL · ${MINUTES[Math.min(10, preset.questions) >= 10 ? 10 : 5]} MIN`, title: `${Math.min(10, preset.questions)} questions on ${preset.name}`, meta: `${preset.unit} · ${levelName(preset.level)}`, go: () => start({ mode: "skill", skill: preset.slug, length: 10 }) }
      : { kicker: "ONE SKILL", title: `No practice questions for ${preset.name} yet`, meta: "New questions are added often. Try a mix of your weak skills for now.", go: () => {}, disabled: true };
  } else if (set) {
    const subj = knobs[0].opts.find((o) => o.v === cur.subject)?.l ?? "Both";
    hero = { kicker: `YOUR SET · ${MINUTES[cur.length]} MIN`, title: `${cur.length} questions · ${subj === "Both" ? `${data.exam_label} mixed` : subj}`,
      meta: `${knobs[1].opts.find((o) => o.v === cur.focus)?.l} · ${knobs[3].opts.find((o) => o.v === cur.level)?.l} difficulty`,
      go: () => start({ mode: "custom", subject: cur.subject, focus: cur.focus, length: cur.length, level: cur.level }) };
  } else {
    // The count and time come from the server, which builds the set: never promise more than Start delivers.
    const n = data.pick.skills.length;
    const len = data.pick.length;
    const qs = `${len} question${len === 1 ? "" : "s"}`;
    hero = len
      ? { kicker: `PICKED FOR YOU · ABOUT ${data.pick.minutes} MIN`, title: n ? `${qs}, weakest skills first` : `${qs}, mixed`,
        meta: data.pick.skills.join(" · "), go: () => start({ mode: "pick" }) }
      : { kicker: "PICKED FOR YOU", title: "No practice questions yet", meta: "New questions are added often.", go: () => {}, disabled: true };
  }

  return (
    <>
      <section className="overflow-hidden rounded-3xl bg-navy bg-[radial-gradient(rgba(147,197,253,0.14)_1.5px,transparent_1.5px)] bg-size-[22px_22px] text-white" aria-label="Recommended practice">
        <div className="flex flex-wrap items-center gap-[22px] p-[clamp(20px,3vw,28px)]">
          <Ace skin="student" mood="encouraging" name="prac" intro="wave" className="size-[110px] shrink-0" />
          <div className="flex min-w-0 flex-[1_1_260px] flex-col gap-2">
            <span className="text-xs font-bold tracking-[0.08em] text-[#93c5fd]">{hero.kicker}</span>
            <span className="font-display text-[clamp(22px,2.6vw,28px)] font-extrabold leading-[1.15]">{hero.title}</span>
            <span className="text-sm text-slate-300">{hero.meta}</span>
          </div>
          <div className="flex flex-col items-center gap-2.5">
            <button type="button" onClick={hero.go} disabled={hero.disabled || busy} aria-busy={busy} className="btn btn-primary min-h-[52px] rounded-[14px] px-6 text-[17px] font-bold shadow-[0_4px_0_#1b46a8]">
              Start<ArrowRight className="size-[18px]" aria-hidden="true" />
            </button>
            {preset ? (
              <button type="button" onClick={() => setParams({})} className="cursor-pointer p-1 text-[13px] font-semibold text-[#93c5fd]">Back to Ace's pick</button>
            ) : (
              <button type="button" onClick={() => setCustom((c) => !c)} aria-expanded={custom} className="flex cursor-pointer items-center gap-1.5 p-1 text-[13px] font-semibold text-[#93c5fd]">
                <SlidersHorizontal className="size-3.5" aria-hidden="true" />{custom ? "Done" : "Customize"}
              </button>
            )}
          </div>
        </div>
        {custom && !preset && (
          <div className="mx-2 mb-2 flex flex-col gap-3 rounded-[18px] bg-white px-[18px] py-4 text-navy">
            {knobs.map((k) => (
              <div key={k.key} className="flex flex-wrap items-center gap-3" role="group" aria-label={k.label}>
                <span className="w-[86px] shrink-0 text-xs font-bold tracking-[0.06em] text-slate-400">{k.label}</span>
                <div className="flex flex-wrap gap-1.5">
                  {k.opts.map((o) => {
                    const on = cur[k.key] === o.v;
                    return (
                      <button key={String(o.v)} type="button" aria-pressed={on}
                        onClick={() => { setSet({ ...cur, [k.key]: o.v } as typeof cur); AceEngine.emit("perk", { target: "prac" }); }}
                        className={`min-h-[34px] cursor-pointer rounded-full border px-3 text-[13px] font-semibold ${on ? "border-navy bg-navy text-white" : "border-line bg-white text-slate-600 hover:border-slate-300"}`}>
                        {o.l}
                      </button>
                    );
                  })}
                </div>
              </div>
            ))}
            <button type="button" onClick={() => { setSet(null); AceEngine.emit("nod", { target: "prac" }); }} className="cursor-pointer self-start py-0.5 text-[13px] font-semibold text-blue-deep">Back to Ace's pick</button>
          </div>
        )}
      </section>

      <div className="grid grid-cols-[repeat(auto-fit,minmax(min(100%,220px),1fr))] gap-3">
        <ModeCard icon={<RotateCcw className="size-[22px]" aria-hidden="true" />} tint="bg-red-50 text-red-600" title="Fix my mistakes"
          desc={data.to_review ? `${data.due} missed question${data.due === 1 ? "" : "s"} due. Get each right twice, on different days, to clear it.` : "No missed questions yet. Anything you miss lands here."}
          to={paths.review} />
        <ModeCard icon={<Timer className="size-[22px]" aria-hidden="true" />} tint="bg-[#eef4ff] text-blue-deep" title="Timed set"
          desc={`${data.timed.questions} questions in about ${data.timed.minutes} minutes, at real test pace. Answers show at the end.`}
          onClick={() => start({ mode: "timed" })} />
        <ModeCard icon={<Zap className="size-[22px]" aria-hidden="true" />} tint="bg-[#fff7ea] text-[#ea8a0c]" title="Quick 5"
          desc="Five questions from your weak skills. Good for a short break." onClick={() => start({ mode: "quick" })} />
      </div>

      <section className="rounded-[20px] border border-line bg-white p-2" aria-labelledby="skills-title">
        <div className="flex flex-wrap items-center justify-between gap-3 px-3.5 pb-2 pt-3">
          <h2 id="skills-title" className="text-lg font-bold">Pick a skill</h2>
          <div role="tablist" aria-label="Subject" className="flex rounded-[10px] bg-slate-100 p-[3px]">
            {data.subjects.map((s) => (
              <button key={s.slug} type="button" role="tab" aria-selected={s.slug === subject?.slug} onClick={() => setTab(s.slug)}
                className={`cursor-pointer rounded-lg px-3.5 py-[7px] text-[13px] font-bold ${s.slug === subject?.slug ? "bg-white text-navy shadow-[0_1px_3px_rgba(16,28,56,0.12)]" : "text-slate"}`}>
                {s.title.replace(/^(SAT|ACT) /, "")}
              </button>
            ))}
          </div>
        </div>
        <ul role="tabpanel">
          {subject?.skills.map((s) => (
            <li key={s.slug}>
              <button type="button" disabled={!s.questions || busy} onClick={() => start({ mode: "skill", skill: s.slug })}
                className="flex w-full cursor-pointer items-center gap-3.5 rounded-[14px] px-3.5 py-3 text-left text-navy hover:bg-canvas disabled:cursor-default disabled:hover:bg-transparent">
                <span className="flex min-w-0 flex-1 flex-col gap-0.5">
                  <span className={`text-[15px] font-semibold ${s.questions ? "" : "text-slate-400"}`}>{s.name}</span>
                  <span className="text-[13px] text-slate">{s.unit} · {s.questions ? `${s.questions} question${s.questions === 1 ? "" : "s"}` : "Questions coming soon"}</span>
                </span>
                <Segs level={s.level} size="md" />
                <span className="w-[84px] text-right text-xs font-semibold text-slate max-sm:hidden">{levelName(s.level)}</span>
                <ChevronRight className={`size-[18px] ${s.questions ? "text-slate-400" : "text-transparent"}`} aria-hidden="true" />
              </button>
            </li>
          ))}
        </ul>
      </section>
      <button type="button" onClick={onBrowse} className="flex cursor-pointer items-center gap-1.5 self-center text-sm font-semibold text-blue-deep">
        <List className="size-[15px]" aria-hidden="true" />Browse all questions
      </button>
    </>
  );
}

function ModeCard({ icon, tint, title, desc, to, onClick }: { icon: ReactNode; tint: string; title: string; desc: string; to?: string; onClick?: () => void }) {
  const body = (
    <>
      <span className={`grid size-11 place-items-center rounded-[14px] ${tint}`}>{icon}</span>
      <span className="font-display text-lg font-bold">{title}</span>
      <span className="text-[13px] leading-normal text-slate">{desc}</span>
    </>
  );
  const cls = "flex cursor-pointer flex-col gap-2.5 rounded-[20px] border border-line bg-white p-[18px] text-left text-navy hover:border-[#93c5fd]";
  return to ? <Link to={to} className={cls}>{body}</Link> : <button type="button" onClick={onClick} className={cls}>{body}</button>;
}

const DOT = { easy: "bg-green-600", medium: "bg-amber-600", hard: "bg-red-600" } as const;

function SearchResults({ q, onClear }: { q: string; onClear: () => void }) {
  const [term, setTerm] = useState(q);
  useEffect(() => {
    const t = setTimeout(() => setTerm(q.trim()), 250);
    return () => clearTimeout(t);
  }, [q]);
  const { data, error, reload } = useLoad(`search:${term}`, () => practiceApi.search(term));
  const [open, setOpen] = useState<number | null>(null);
  const [saved, setSaved] = useState<Record<number, boolean>>({});
  const { start, busy } = useStartSession();
  if (error) return <ErrorState title="Search didn't work" onRetry={reload} />;
  if (!data) return <CardSkeleton />;
  const rows: SearchResult[] = data.results;
  return (
    <>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <span className="text-sm text-slate" aria-live="polite"><strong className="text-navy">{rows.length}{rows.length === 40 ? "+" : ""}</strong> {term ? "matching question" : "question"}{rows.length === 1 ? "" : "s"}</span>
      </div>
      <div className="flex flex-col gap-2">
        {rows.map((r) => {
          const isOpen = open === r.id;
          const isSaved = saved[r.id] ?? r.saved;
          return (
            <div key={r.id} className={`overflow-hidden rounded-[18px] border bg-white ${isOpen ? "border-[#93c5fd]" : "border-line"}`}>
              <button type="button" onClick={() => setOpen(isOpen ? null : r.id)} aria-expanded={isOpen}
                className="flex w-full cursor-pointer items-center gap-3.5 px-[18px] py-4 text-left text-navy">
                <span className={`size-2.5 shrink-0 rounded-full ${DOT[r.difficulty]}`} aria-hidden="true" />
                <span className="flex min-w-0 flex-1 flex-col gap-1">
                  <span className="text-[15px] leading-[1.45]">{r.preview}</span>
                  <span className="text-xs text-slate">{r.exam} · {r.skill.name} · <span className="capitalize">{r.difficulty}</span></span>
                </span>
                {r.status && (
                  <span className={`shrink-0 rounded-full px-[9px] py-[3px] text-xs font-semibold ${r.status === "missed" ? "bg-red-50 text-red-600" : "bg-green-50 text-green-600"}`}>
                    {r.status === "missed" ? "Missed" : "Correct"}
                  </span>
                )}
                {isOpen ? <ChevronUp className="size-[18px] text-slate-400" aria-hidden="true" /> : <ChevronDown className="size-[18px] text-slate-400" aria-hidden="true" />}
              </button>
              {isOpen && (
                <div className="flex flex-col gap-2.5 pb-[18px] pl-[42px] pr-[18px]">
                  {r.passage && <p className="whitespace-pre-line text-sm text-slate-700">{r.prompt}</p>}
                  {r.choices.length > 0 && (
                    <div className="grid grid-cols-[repeat(auto-fit,minmax(160px,1fr))] gap-2">
                      {r.choices.map((c, i) => (
                        <span key={i} className="flex items-center gap-2.5 rounded-xl border border-line px-3 py-2.5 text-sm">
                          <span className="grid size-6 shrink-0 place-items-center rounded-full border border-slate-300 text-xs font-bold text-slate">{"ABCD"[i]}</span>{c}
                        </span>
                      ))}
                    </div>
                  )}
                  {r.spr && <p className="text-sm text-slate">Student-produced response: you type the answer.</p>}
                  {r.kind !== "mcq" && r.kind !== "spr" && <p className="text-sm text-slate">{kindFor(r.kind).kicker}: answer it to try this one.</p>}
                  <div className="flex gap-2">
                    <button type="button" disabled={busy} onClick={() => start({ mode: "question", question: r.id })} className="btn btn-primary btn-sm">Answer it</button>
                    <button type="button" aria-pressed={isSaved}
                      onClick={() => { setSaved((s) => ({ ...s, [r.id]: !isSaved })); void practiceApi.save(r.id, !isSaved); }}
                      className={`btn btn-secondary btn-sm ${isSaved ? "text-blue-deep" : ""}`}>
                      <Bookmark className="size-4" fill={isSaved ? "currentColor" : "none"} aria-hidden="true" />{isSaved ? "Saved" : "Save"}
                    </button>
                  </div>
                </div>
              )}
            </div>
          );
        })}
        {rows.length === 0 && (
          <div className="flex flex-col items-center gap-2.5 rounded-[18px] border border-dashed border-slate-300 bg-white px-5 py-12 text-center">
            <Ace skin="student" mood="confused" intro="shake" className="size-16 shrink-0" />
            <p className="font-display text-lg font-bold">No questions match that search</p>
            <button type="button" onClick={onClear} className="btn btn-secondary btn-sm">Clear search</button>
          </div>
        )}
      </div>
    </>
  );
}

// ============================================================================================
// Mistake review
// ============================================================================================

export function ReviewPage() {
  return (
    <AppShell role="student">
      <div className="flex flex-col gap-5">
        <SectionTabs group="practice" />
        <div>
          <h1 className="text-[34px] font-extrabold tracking-[-0.025em]">Mistake review</h1>
          <p className="mt-1.5 text-slate">Every question you miss lands here. Get it right twice, on different days, and it clears.</p>
        </div>
        <ReviewBody />
      </div>
    </AppShell>
  );
}

const when = (iso: string | null) => {
  if (!iso) return "";
  const d = new Date(`${iso}T12:00:00`), t = new Date();
  const days = Math.round((new Date(t.toDateString()).getTime() - new Date(d.toDateString()).getTime()) / 864e5);
  return days === 0 ? "Today" : days === 1 ? "Yesterday" : fmtDate(iso, { month: "short", day: "numeric" });
};

function ReviewBody() {
  const { data, error, reload } = useLoad("review", practiceApi.review);
  const [tab, setTab] = useState<"all" | "recent" | "repeat" | "saved">("all");
  const [exam, setExam] = useState("All");
  const { start, busy } = useStartSession();
  const ask = useAskAce();
  useTitle("Mistake review");
  if (error) return <ErrorState title="Couldn't load your mistakes" onRetry={reload} />;
  if (!data) return <CardSkeleton />;
  const d: ReviewData = data;
  const all = d.items.filter((m) => exam === "All" || m.exam === exam);
  const by = { all: all.filter((m) => m.missed), recent: all.filter((m) => m.missed && m.recent), repeat: all.filter((m) => m.missed && m.times > 1), saved: all.filter((m) => m.saved) };
  const list = by[tab];
  const n = Math.min(10, d.due); // only what is due: a second right answer on the same day doesn't count toward clearing
  const waiting = d.due === 0 && d.to_review > 0; // all answered right today, back tomorrow
  const max = Math.max(1, ...d.skills.map((s) => s.count));
  const delta = d.cleared_week - d.cleared_prev_week;
  return (
    <>
      <section className="flex flex-wrap gap-3.5">
        <div className="flex min-w-0 flex-[2_1_420px] flex-wrap items-center gap-[18px] rounded-2xl bg-navy p-5 text-white">
          <Ace skin="student" mood={d.to_review ? "encouraging" : "happy"} name="review" className="size-16 shrink-0" />
          <div className="flex flex-[1_1_240px] flex-col gap-1">
            <span className="text-xs font-semibold text-[#93c5fd]">{n ? `Recommended review · about ${Math.max(2, Math.round(n * 1.3))} min` : waiting ? "Done for today" : "All caught up"}</span>
            <span className="font-display text-xl font-bold leading-[1.25]">
              {waiting ? `You got ${d.to_review === 1 ? "your open question" : `all ${d.to_review} open questions`} right today. ${d.to_review === 1 ? "It comes" : "They come"} back tomorrow: a second right answer on a different day clears ${d.to_review === 1 ? "it" : "them"}.`
                : d.focus && d.focus.misses > 1 ? `You've missed ${d.focus.skill} ${d.focus.misses} times this week. Start there.`
                : d.to_review ? "Clear today's questions while the explanations are fresh." : "Nothing to review. Missed questions will show up here."}
            </span>
          </div>
          {n > 0 && (
            <button type="button" disabled={busy} onClick={() => start({ mode: "review", length: 10 })} className="btn btn-primary min-h-[46px]">
              Review {n} question{n === 1 ? "" : "s"}
            </button>
          )}
        </div>
        <div className="flex-[1_1_140px] rounded-2xl border border-line bg-white p-[18px]">
          <p className="text-[13px] text-slate">To review</p>
          <p className="mt-1 font-display text-[30px] font-extrabold">{d.to_review}</p>
          <p className="mt-0.5 text-xs text-slate">{d.due} due today</p>
        </div>
        <div className="flex-[1_1_140px] rounded-2xl border border-line bg-white p-[18px]">
          <p className="text-[13px] text-slate">Cleared this week</p>
          <p className="mt-1 font-display text-[30px] font-extrabold">{d.cleared_week}</p>
          <p className={`mt-0.5 text-xs font-semibold ${delta > 0 ? "text-green-600" : "text-slate"}`}>
            {delta > 0 ? `Up from ${d.cleared_prev_week}` : delta < 0 ? `Down from ${d.cleared_prev_week}` : d.cleared_week ? "Same as last week" : "Right twice to clear one"}
          </p>
        </div>
      </section>

      <div className="flex flex-wrap items-center justify-between gap-2.5">
        <div role="tablist" aria-label="Filter" className="flex flex-wrap gap-1 border-b border-line">
          {([["all", "All missed"], ["recent", "Recently missed"], ["repeat", "Repeated"], ["saved", "Saved"]] as const).map(([k, l]) => (
            <button key={k} type="button" role="tab" aria-selected={tab === k} onClick={() => setTab(k)}
              className={`cursor-pointer px-3.5 py-2.5 text-sm font-semibold ${tab === k ? "text-navy shadow-[inset_0_-2px_0_#2563eb]" : "text-slate"}`}>
              {l} <span className="text-xs text-slate-400">{by[k].length}</span>
            </button>
          ))}
        </div>
        <div className="flex gap-1.5" role="group" aria-label="Exam">
          {["All", "SAT", "ACT"].map((l) => (
            <button key={l} type="button" aria-pressed={exam === l} onClick={() => setExam(l)}
              className={`cursor-pointer rounded-lg border px-3 py-1.5 text-[13px] font-semibold ${exam === l ? "border-navy bg-navy text-white" : "border-line bg-white text-slate-600"}`}>{l}</button>
          ))}
        </div>
      </div>

      <div className="flex flex-wrap items-start gap-4">
        <section className="flex min-w-0 flex-[2_1_520px] flex-col gap-2.5" aria-label="Questions">
          {list.map((m) => (
            <article key={m.id} className="flex flex-col gap-2.5 rounded-[14px] border border-line bg-white p-4">
              <div className="flex flex-wrap items-center gap-2 text-xs">
                <span className="font-bold text-blue-deep">{m.exam}</span>
                <Link to={paths.skill(m.skill.slug)} className="text-slate hover:text-navy">{m.skill.name}</Link>
                <span className="flex-1" />
                {m.times > 1 && <span className="rounded-md border border-[#fde7c2] bg-[#fffaf0] px-[7px] py-0.5 font-bold text-amber-700">Missed {m.times}×</span>}
                {m.progress > 0 && m.missed && <span className="rounded-md bg-green-50 px-[7px] py-0.5 font-semibold text-green-700">{m.progress} of 2 right</span>}
                <span className="text-slate-400">{when(m.when)}</span>
              </div>
              <p className="whitespace-pre-line text-[15px] leading-normal">{m.text}</p>
              {m.prompt && <p className="text-sm text-slate-600">{m.prompt}</p>}
              <div className="flex flex-wrap gap-2.5 text-[13px]">
                {m.yours && <span className="rounded-lg bg-red-50 px-[9px] py-[5px] text-red-700">You: {m.yours}</span>}
                <span className="rounded-lg bg-green-50 px-[9px] py-[5px] text-green-700">Correct: {m.correct}</span>
              </div>
              <div className="flex flex-wrap items-center justify-between gap-2.5 border-t border-slate-100 pt-2.5">
                <span className="min-w-0 flex-[1_1_200px] text-[13px] text-slate">{m.why}</span>
                <span className="flex gap-2">
                  {FEATURE_TUTOR && <button type="button" onClick={() => ask(m.question)} className="btn btn-secondary btn-sm">Ask Ace</button>}
                  <button type="button" disabled={busy} onClick={() => start({ mode: "question", question: m.question })} className="btn btn-primary btn-sm">Retry</button>
                </span>
              </div>
            </article>
          ))}
          {list.length === 0 && (
            <div className="flex flex-col items-center gap-2.5 rounded-2xl border border-dashed border-slate-300 bg-white px-5 py-12 text-center">
              <Ace skin="student" mood="happy" intro="hop" className="size-16 shrink-0" />
              <p className="font-display text-lg font-bold">Nothing to review here</p>
              <p className="text-sm text-slate">{tab === "saved" ? "Save a question from practice and it shows up here." : "No missed questions match this filter. Nice."}</p>
            </div>
          )}
        </section>
        <aside className="flex min-w-0 flex-[1_1_280px] flex-col gap-3 rounded-2xl border border-line bg-white p-[18px]">
          <h2 className="text-[17px] font-extrabold">Skills behind your mistakes</h2>
          {d.skills.length ? (
            <div className="flex flex-col gap-2.5">
              {d.skills.map((s) => (
                <Link key={s.slug} to={paths.skill(s.slug)} className="flex flex-col gap-[5px] text-navy">
                  <span className="flex justify-between text-sm font-semibold">{s.name}<span className="font-medium text-slate">{s.count}</span></span>
                  <span className="h-1.5 rounded bg-slate-100"><span className="block h-full rounded bg-red-500" style={{ width: `${(100 * s.count) / max}%`, opacity: 0.45 + (0.55 * s.count) / max }} /></span>
                </Link>
              ))}
            </div>
          ) : (
            <p className="text-sm text-slate-600">When you miss questions, the skills behind them show up here.</p>
          )}
        </aside>
      </div>
    </>
  );
}
