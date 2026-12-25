import { Check, X } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router";
import { mmss, type Finish } from "../../lib/practice";
import { goalLine, skillLines } from "../../lib/practiceSummary";
import { paths } from "../../routes";

/** The end-of-set numbers: score, time, XP actually earned, today's goal, and one line per skill practised. */
export function SummaryStats({ result }: { result: Finish }) {
  const tiles: [string, string][] = [["Correct", `${result.correct} / ${result.total}`], ["Time", mmss(result.seconds)]];
  if (result.xp > 0) tiles.push(["XP earned", `+${result.xp}`]);
  const skills = skillLines(result.skills ?? []);
  return (
    <>
      <div className="flex w-full gap-2.5">
        {tiles.map(([l, v]) => (
          <div key={l} className="min-w-0 flex-1 rounded-[14px] border border-line p-4">
            <p className="text-sm text-slate">{l}</p>
            <p className="mt-1 font-display text-[26px] font-extrabold tabular-nums">{v}</p>
          </div>
        ))}
      </div>
      {result.goal && result.answered > 0 && (
        <p className="w-full rounded-[14px] bg-[#eef4ff] px-4 py-3 text-[15px] font-semibold text-navy" data-testid="summary-goal">{goalLine(result.goal)}</p>
      )}
      {skills.length > 0 && (
        <ul className="flex w-full flex-col divide-y divide-line rounded-[14px] border border-line px-4 text-left" aria-label="Skills you practised" data-testid="summary-skills">
          {skills.map((s) => (
            <li key={s.name} className="flex min-h-11 items-center justify-between gap-3 py-2 text-[15px]">
              <span className="min-w-0 font-semibold">{s.name}</span>
              <span className={`shrink-0 tabular-nums ${s.clean ? "font-semibold text-green-700" : "text-slate-600"}`}>{s.score}</span>
            </li>
          ))}
        </ul>
      )}
    </>
  );
}

/** What next: another set first, then a look at the misses. `listed` means the answers are already shown above. */
export function SummaryActions({ result, listed, busy, onNext }: { result: Finish; listed: boolean; busy: boolean; onNext: () => void }) {
  const [show, setShow] = useState(false);
  const missed = result.results.filter((r) => r.correct === false);
  return (
    <>
      <div className="flex w-full flex-wrap justify-center gap-2.5">
        <button type="button" disabled={busy} aria-busy={busy} onClick={onNext} className="btn btn-primary min-h-[50px] px-[22px]">Next set</button>
        {missed.length > 0 && !listed && (
          <button type="button" onClick={() => setShow(!show)} aria-expanded={show} className="btn btn-secondary min-h-[50px] px-5">
            {show ? "Hide what I missed" : "Review what I missed"}
          </button>
        )}
      </div>
      {show && !listed && (
        <ol className="flex w-full flex-col gap-2 text-left" data-testid="summary-missed">
          {missed.map((r) => (
            <li key={r.id} className="flex flex-col gap-1.5 rounded-xl border border-line p-3 text-[15px]">
              <span className="flex items-start gap-2.5">
                <span className="mt-0.5 grid size-6 shrink-0 place-items-center rounded-full bg-red-500 text-white"><X className="size-3.5" aria-label="Incorrect" /></span>
                <span className="min-w-0 font-semibold">{r.prompt}</span>
              </span>
              {r.reveal && (
                <>
                  <span className="text-slate-700">You: <strong>{r.reveal.yours}</strong></span>
                  <span className="flex items-center gap-1.5 text-slate-700"><Check className="size-4 shrink-0 text-green-700" aria-hidden="true" />Answer: <strong>{r.reveal.answer_label}</strong></span>
                  <span className="leading-relaxed text-slate-600">{r.reveal.why || r.reveal.explanation}</span>
                </>
              )}
            </li>
          ))}
        </ol>
      )}
      <Link to={paths.dashboard} className="flex min-h-11 items-center px-3 text-[15px] font-semibold text-blue-deep underline-offset-2 hover:underline">Back to dashboard</Link>
    </>
  );
}
