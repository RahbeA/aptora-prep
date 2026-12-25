import { Clock, Gauge, PlayCircle, Target } from "lucide-react";
import { Link } from "react-router";
import { useLoad } from "../../lib/courses";
import { knowledgeApi, type Habit, type PredictedScore } from "../../lib/knowledge";
import { useStartSession } from "../../pages/app/Practice";

/** Progress page: the Aptora predicted score (ACT) and test habits, from the knowledge model. */
export function KnowledgeProgress({ exam, hasScore }: { exam: "sat" | "act"; hasScore: boolean }) {
  return (
    <>
      {exam === "act" && hasScore && <Predicted />}{/* no predicted card under "No ACT score yet" */}
      <Habits test={exam === "act" ? "ACT" : "SAT"} />
    </>
  );
}

function Predicted() {
  const { data, error } = useLoad("knowledge:predicted", knowledgeApi.predicted);
  if (error || !data) return null; // no reference form yet, or still loading: the rest of the page stands alone
  if (!data.ready) {
    return (
      <section className="flex flex-col gap-1.5 rounded-[20px] border border-line bg-white p-[22px]">
        <h2 className="text-lg font-bold">{data.label}</h2>
        <p className="text-sm leading-normal text-slate">Answer a few more questions in lessons or practice and your skill-based estimate shows up here.</p>
      </section>
    );
  }
  return <PredictedCard p={data} />;
}

function PredictedCard({ p }: { p: PredictedScore }) {
  const c = p.composite;
  return (
    <section aria-labelledby="predicted-h" className="flex flex-col gap-[18px] rounded-[20px] border border-line bg-white p-[22px]">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div className="flex flex-col gap-1">
          <h2 id="predicted-h" className="text-lg font-bold">{p.label}</h2>
          <span className="text-[13px] text-slate">Likely range {c.low}–{c.high} · from {p.answers} answer{p.answers === 1 ? "" : "s"} on {p.skills_seen} skill{p.skills_seen === 1 ? "" : "s"}</span>
        </div>
        <span className="font-display text-[44px] font-extrabold leading-none tracking-[-0.03em] tabular-nums" aria-label={`Predicted composite ${c.score}, range ${c.low} to ${c.high}`}>{c.score}</span>
      </div>
      <div className="grid grid-cols-[repeat(auto-fit,minmax(min(100%,200px),1fr))] gap-3">
        {p.sections.map((s) => {
          const top = s.top_skills.filter((t) => t.points >= 0.1).slice(0, 3); // under 0.1 rounds to nothing worth showing
          return (
          <div key={s.section} className="flex flex-col gap-2.5 rounded-2xl bg-slate-50 p-4">
            <div className="flex items-baseline justify-between gap-2">
              <span className="font-bold">{s.name}</span>
              <span className="text-sm tabular-nums"><strong className="text-[20px]">{s.score}</strong> <span className="text-slate">({s.low}–{s.high})</span></span>
            </div>
            {top.length > 0 && (
              <div className="flex flex-col gap-1.5">
                <span className="text-xs font-bold uppercase tracking-[0.07em] text-slate-400">Most points to gain</span>
                <ul className="flex flex-col gap-1 text-[13px]">
                  {top.map((t) => (
                    <li key={t.skill} className="flex justify-between gap-2">
                      <span className="min-w-0">{t.title}</span>
                      <span className="shrink-0 font-semibold tabular-nums text-blue-deep">+{t.points.toFixed(1)}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
          );
        })}
      </div>
      <p className="text-xs leading-normal text-slate">
        {p.note} It's a different measure from your Aptora score above, which comes from your diagnostic, so the two can differ until you've practiced more skills.
        {" "}"+" is about how much your section score could rise if you mastered that skill.
      </p>
    </section>
  );
}

const FIX_ICON = { strategy: Target, video: PlayCircle, timed_set: Clock } as const;

export const HABIT_MIN_ANSWERS = 10;

function Habits({ test }: { test: "ACT" | "SAT" }) {
  const { data, error } = useLoad(`knowledge:behaviors:${test}`, () => knowledgeApi.behaviors(test));
  if (error || !data) return null;
  // "Look fine" needs evidence: the pacing checks only start at 10 timed answers in a section (MIN_TIMED in
  // knowledge/behavior.py). With less than that and nothing flagged, there is nothing true to say yet.
  const enough = Object.values(data.sections).some((s) => s.items >= HABIT_MIN_ANSWERS);
  if (data.habits.length === 0 && !enough) return null;
  return (
    <section aria-labelledby="habits-h" className="flex flex-col gap-3.5 rounded-[20px] border border-line bg-white p-[22px]">
      <div className="flex flex-wrap items-baseline justify-between gap-3">
        <h2 id="habits-h" className="text-lg font-bold">Test habits</h2>
        <span className="text-[13px] text-slate">From your recent timed {test} answers</span>
      </div>
      {data.habits.length === 0 ? (
        <p className="flex items-center gap-2 text-sm text-slate"><Gauge className="size-4 text-green-600" aria-hidden="true" />Nothing flagged in your recent answers.</p>
      ) : (
        <ul className="flex flex-col gap-2.5">{data.habits.map((h) => <HabitRow key={`${h.section}:${h.flag}`} h={h} />)}</ul>
      )}
    </section>
  );
}

function HabitRow({ h }: { h: Habit }) {
  const Icon = h.fix ? FIX_ICON[h.fix.kind] : null;
  const { start, busy } = useStartSession();
  const label = h.fix && <>{Icon && <Icon className="size-4" aria-hidden="true" />}{h.fix.title}{h.fix.minutes ? ` · ${h.fix.minutes} min` : ""}</>;
  return (
    <li className="flex flex-wrap items-center gap-3 rounded-2xl bg-[#fff7ea] p-3.5">
      <div className="flex min-w-0 flex-[1_1_260px] flex-col gap-0.5">
        <span className="text-[13px] font-bold text-amber-700">{h.label} · {h.section_name}</span>
        <span className="text-sm leading-normal">{h.sentence}</span>
      </div>
      {h.fix && Icon && (h.fix.start ? (
        // A timed set opens the session directly, with its mode and subject, the same as the next-up card
        <button type="button" disabled={busy} onClick={() => h.fix?.start && start(h.fix.start)}
          className="btn btn-secondary flex min-h-10 cursor-pointer items-center gap-1.5 text-[13px]">{label}</button>
      ) : (
        <Link to={h.fix.to} className="btn btn-secondary flex min-h-10 items-center gap-1.5 text-[13px]">{label}</Link>
      ))}
    </li>
  );
}
