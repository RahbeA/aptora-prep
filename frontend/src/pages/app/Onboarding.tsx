import { useEffect, useState } from "react";
import { useLocation, useNavigate, useSearchParams } from "react-router";
import { Ace, AceEngine, type AceMood } from "../../components/Ace";
import { Guard } from "../../components/app/AppShell";
import { CardSkeleton, ErrorState } from "../../components/ds/feedback";
import { LogoMark } from "../../components/Logo";
import { track } from "../../lib/analytics";
import { ApiError } from "../../lib/api";
import { fmtDate, learning, loadSummary, monthCountdown, type ExamGoal, type ProfileResponse, type StudyProfile } from "../../lib/learning";
import { paths } from "../../routes";

const STEPS = 4;
const EXAMS: { value: ExamGoal; name: string; desc: string }[] = [
  { value: "act", name: "ACT", desc: "English, Math and Reading · Science coming soon" },
  { value: "sat", name: "SAT", desc: "Digital SAT · Reading and Writing, Math" },
  { value: "both", name: "Both", desc: "Prepare for both. You'll choose which diagnostic to take first." },
  { value: "unsure", name: "Not sure yet", desc: "You'll choose a diagnostic first. You can switch later." },
];
const MINUTES = [[15, "Light"], [30, "Recommended"], [45, "Focused"], [60, "Intensive"]] as const;
const DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
const DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];

const ACE: Record<number, [AceMood, string, string]> = {
  1: ["idle", "Hi, I’m Ace. Let’s set up your plan. This takes about two minutes.", "Which test are you preparing for?"],
  2: ["thinking", "Your test date sets your countdown. Your target gives you something to aim for.", "When is your test, and what are you aiming for?"],
  3: ["curious", "Short, regular sessions work better than long ones. Pick what you can keep up.", "When do you want to study?"],
  4: ["focused", "This tells me where to start, so you don’t spend time on skills you already know.", "Take the diagnostic"],
};

const daysUntil = (iso: string) => Math.round((new Date(`${iso}T12:00:00`).getTime() - new Date().setHours(12, 0, 0, 0)) / 86_400_000);

export default function Onboarding() {
  return <Guard role="student" allowUnboarded>{() => <OnboardingFlow />}</Guard>;
}

function OnboardingFlow() {
  const nav = useNavigate();
  const [params, setParams] = useSearchParams();
  const [data, setData] = useState<ProfileResponse | null>(null);
  const [loadError, setLoadError] = useState(false);
  // The step lives in the URL (?step=N), so reload and the browser's back button keep the student's place.
  const step = Math.min(STEPS, Math.max(1, Math.floor(Number(params.get("step"))) || 1));
  const withStep = (n: number) => (q: URLSearchParams) => { const next = new URLSearchParams(q); next.set("step", String(n)); return next; };
  // Each move forward notes the step it came from, so Back can tell whether the browser's previous entry is that step.
  const setStep = (n: number) => setParams(withStep(n), { state: { fromStep: step } });
  const cameFrom = (useLocation().state as { fromStep?: number } | null)?.fromStep;
  /** The in-page Back: the same as the browser's back when the entry behind this one is the previous step (so the
   *  history doesn't grow); otherwise the previous step takes this entry's place. */
  const back = () => (cameFrom === step - 1 ? nav(-1) : setParams(withStep(step - 1), { replace: true }));
  const [p, setP] = useState<StudyProfile | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    learning.profile().then((r) => {
      setData(r);
      setP({ ...r.profile, target_score: r.profile.target_score ?? (r.profile.exam === "act" ? 28 : 1400) });
    }, () => setLoadError(true));
  }, []);

  const update = (patch: Partial<StudyProfile>) => setP((cur) => (cur ? { ...cur, ...patch } : cur));
  const [lead, setLead] = useState<"sat" | "act" | "">("");
  const isAct = p?.exam === "act" || ((p?.exam === "both" || p?.exam === "unsure") && (lead || p?.lead_exam) === "act");
  // Set when "ACT first" or "SAT first" moved a Both / Not sure student to the other calendar: step 2 shows again.
  const [releaded, setReleaded] = useState<"" | "sat" | "act">("");
  /** Step 4's lead choice. If it changes which test's scores and dates apply, reset them (as the exam switch does) and go back to step 2. */
  const chooseLead = (ex: "sat" | "act") => {
    setLead(ex);
    if ((ex === "act") === isAct) return update({ lead_exam: ex });
    update({ lead_exam: ex, target_score: ex === "act" ? 28 : 1400, current_score: null, test_date: null, test_preset: "" });
    setReleaded(ex);
    setStep(2);
  };
  const needsChoose = p?.exam === "both" || p?.exam === "unsure";
  const dates = data && p ? data.test_dates[isAct ? "act" : "sat"] : [];
  const presets = (data?.presets ?? []).filter((x) => x.exam === (isAct ? "act" : "sat"));
  const preset = presets.find((x) => x.key === p?.test_preset);
  // The select's value: a preset key, a national date, or "not_booked".
  const dateChoice = preset ? preset.key : p?.test_date ?? "not_booked";
  const pickDate = (v: string) => {
    const pre = presets.find((x) => x.key === v);
    if (pre) update({ test_preset: pre.key, test_date: pre.date });
    else if (v === "not_booked") update({ test_preset: "not_booked", test_date: null });
    else update({ test_preset: "national", test_date: v });
  };
  const scoreRange = isAct ? [1, 36] : [400, 1600];
  const dx = data && p ? data.diagnostic[isAct ? "act" : "sat"] : null;
  const dayCount = p ? [...p.study_days].filter((d) => d === "1").length : 0;
  const weekly = p ? dayCount * p.daily_minutes : 0;

  async function save(finish = false) {
    if (!p) return false;
    setBusy(true);
    setError("");
    try {
      await learning.saveProfile({ ...p, finish });
      return true;
    } catch (err) {
      const e = err instanceof ApiError ? err : null;
      setError(e ? Object.values(e.fields)[0] || e.message : "Something went wrong. Please try again.");
      return false;
    } finally {
      setBusy(false);
    }
  }

  /** onboarding_step: which step was finished, and what kind of answer (never the school name or a score). */
  const trackStep = (extra: Record<string, string | number | boolean> = {}) => {
    if (!p) return;
    track("onboarding_step", {
      step, exam: p.exam,
      ...(step === 2 ? { test_preset: p.test_preset || "none", has_current_score: p.current_score !== null, has_school: Boolean(p.school) } : {}),
      ...extra,
    });
  };

  async function next() {
    if (!(await save())) return;
    trackStep();
    setStep(step + 1);
    setTimeout(() => AceEngine.emit(step === 1 ? "hop" : "nod", { target: "onboard" }), 40);
  }

  async function finish(startDiagnostic: boolean) {
    if (!p) return;
    const chosen = (lead || p.lead_exam || (p.exam === "act" ? "act" : "sat")) as "sat" | "act";
    if (needsChoose) update({ lead_exam: chosen });
    setBusy(true);
    setError("");
    try {
      await learning.saveProfile({ ...p, lead_exam: chosen, finish: true });
    } catch (err) {
      const e = err instanceof ApiError ? err : null;
      setError(e ? Object.values(e.fields)[0] || e.message : "Something went wrong. Please try again.");
      setBusy(false);
      return;
    }
    setBusy(false);
    trackStep({ start_diagnostic: startDiagnostic });
    await loadSummary(true);
    if (!startDiagnostic) return nav(paths.dashboard);
    setBusy(true);
    try {
      if (chosen === "act") {
        const r = await learning.startActDiagnostic();
        if (r.review) nav(`/app/results/${r.id}`);
        else nav(paths.actDiagnostic);
      } else {
        const { id } = await learning.startDiagnostic("sat");
        nav(`${paths.assessments}/${id}`);
      }
    } catch {
      setError("We couldn't start the diagnostic. Please try again.");
      setBusy(false);
    }
  }

  const [mood, says, title] = ACE[step];

  return (
    <div className="flex min-h-svh flex-col bg-canvas">
      <header className="flex h-16 items-center justify-between border-b border-line bg-white px-6">
        <span className="inline-flex items-center gap-2">
          <LogoMark className="h-[26px] w-auto text-blue" />
          <span className="font-display text-[22px] font-bold">Aptora</span>
        </span>
        <span className="text-[13px] font-medium text-slate">Step {step} of {STEPS}</span>
      </header>
      <div className="h-1 bg-line" role="progressbar" aria-label="Setup progress" aria-valuemin={1} aria-valuemax={STEPS} aria-valuenow={step}>
        <div className="h-full bg-blue-deep transition-[width] duration-300" style={{ width: `${(step / STEPS) * 100}%` }} />
      </div>
      <main id="main" className="flex flex-1 justify-center px-5 pb-16 pt-12">
        <div className="flex w-full max-w-[640px] flex-col gap-7">
          {loadError ? (
            <ErrorState title="Couldn't load your setup" body="Check your connection and refresh the page." onRetry={() => location.reload()} />
          ) : !p || !data ? (
            <CardSkeleton />
          ) : (
            <>
              <div className="flex items-end gap-4">
                <Ace skin="student" mood={mood} name="onboard" className="size-16 shrink-0" />
                <div className="rounded-[16px_16px_16px_4px] border border-line bg-white px-4 py-3.5 text-[15px] leading-normal" aria-live="polite">{says}</div>
              </div>
              <h1 className="text-[clamp(28px,4vw,38px)] font-extrabold tracking-[-0.02em]">{title}</h1>

              {step === 1 && (
                <div role="radiogroup" aria-label="Exam" className="grid grid-cols-[repeat(auto-fit,minmax(260px,1fr))] gap-3">
                  {EXAMS.map((x) => (
                    <button
                      key={x.value}
                      type="button"
                      role="radio"
                      aria-checked={p.exam === x.value}
                      onClick={() => {
                        const switching = (x.value === "act") !== (p.exam === "act");
                        update({ exam: x.value, ...(switching ? { target_score: x.value === "act" ? 28 : 1400, current_score: null, test_date: null, test_preset: "" } : {}) });
                        AceEngine.emit("perk", { target: "onboard" });
                      }}
                      className={`flex cursor-pointer flex-col gap-1.5 rounded-2xl border-2 p-5 text-left text-navy transition ${p.exam === x.value ? "border-blue-deep bg-sky" : "border-line bg-white hover:border-slate-300"}`}
                    >
                      <span className="font-display text-2xl font-extrabold">{x.name}</span>
                      <span className="text-sm text-slate">{x.desc}</span>
                    </button>
                  ))}
                </div>
              )}

              {step === 2 && (
                <div className="flex flex-col gap-[22px] rounded-2xl border border-line bg-white p-6">
                  {releaded && (
                    <p className="rounded-xl bg-sky px-3.5 py-2.5 text-[15px] text-navy" data-testid="relead-note">
                      You're starting with the {releaded.toUpperCase()}, so pick your {releaded.toUpperCase()} test date and target score.
                    </p>
                  )}
                  <label className="flex flex-col gap-2 text-sm font-semibold">
                    Test date
                    <select className="input" value={dateChoice} onChange={(e) => pickDate(e.target.value)}>
                      <option value="not_booked">Not booked yet</option>
                      {presets.map((x) => <option key={x.key} value={x.key}>{x.label}</option>)}
                      {dates.map((d) => {
                        const n = daysUntil(d);
                        return <option key={d} value={d}>{fmtDate(d)} · {n} day{n === 1 ? "" : "s"}{n < 30 ? ", tight" : ""}</option>;
                      })}
                    </select>
                    {preset && !preset.date && (
                      <span className="text-[13px] font-normal text-slate" data-testid="preset-note">
                        We'll add the exact day once it's announced{monthCountdown(preset.month) ? `. For now: ${monthCountdown(preset.month)}.` : "."}
                      </span>
                    )}
                  </label>
                  <div className="flex flex-col gap-2.5">
                    <label htmlFor="target" className="flex justify-between text-sm font-semibold">
                      Target score
                      <span className="font-display text-[22px] font-extrabold text-blue-deep">{p.target_score}</span>
                    </label>
                    <input
                      id="target"
                      type="range"
                      min={isAct ? 20 : 1000}
                      max={isAct ? 36 : 1600}
                      step={isAct ? 1 : 10}
                      value={p.target_score ?? 0}
                      onChange={(e) => update({ target_score: Number(e.target.value) })}
                      className="w-full accent-blue-deep"
                    />
                    <span className="flex justify-between text-xs text-slate-400"><span>{isAct ? 20 : 1000}</span><span>{isAct ? 36 : 1600}</span></span>
                  </div>
                  <p className="rounded-[10px] bg-slate-50 px-3 py-2.5 text-[13px] text-slate">
                    Not sure? Students often aim for the middle 50% at the schools they're considering. You can change this later.
                  </p>
                  <div className="grid gap-4 sm:grid-cols-2">
                    <label className="flex flex-col gap-2 text-sm font-semibold">
                      <span>Current score <span className="font-normal text-slate">(optional)</span></span>
                      <input
                        className="input" type="number" inputMode="numeric" min={scoreRange[0]} max={scoreRange[1]} step={isAct ? 1 : 10}
                        placeholder={isAct ? "e.g. 21" : "e.g. 1150"} value={p.current_score ?? ""}
                        onChange={(e) => update({ current_score: e.target.value === "" ? null : Number(e.target.value) })}
                      />
                      <span className="text-xs font-normal text-slate">Your latest real or practice {isAct ? "ACT" : "SAT"} score, if you have one.</span>
                    </label>
                    <label className="flex flex-col gap-2 text-sm font-semibold">
                      <span>School <span className="font-normal text-slate">(optional)</span></span>
                      <input className="input" type="text" maxLength={120} autoComplete="organization" value={p.school} onChange={(e) => update({ school: e.target.value })} />
                    </label>
                  </div>
                </div>
              )}

              {step === 3 && (
                <div className="flex flex-col gap-[22px] rounded-2xl border border-line bg-white p-6">
                  <fieldset className="flex flex-col gap-2.5">
                    <legend className="mb-2.5 text-sm font-semibold">Which days can you study?</legend>
                    <div className="grid grid-cols-4 gap-1.5 min-[520px]:grid-cols-7">
                      {DAYS.map((d, i) => {
                        const on = p.study_days[i] === "1";
                        return (
                          <button
                            key={i}
                            type="button"
                            aria-pressed={on}
                            aria-label={DAY_NAMES[i]}
                            onClick={() => update({ study_days: [...p.study_days].map((c, j) => (j === i ? (c === "1" ? "0" : "1") : c)).join("") })}
                            className={`h-12 min-w-11 cursor-pointer rounded-xl border-[1.5px] text-[15px] font-bold transition ${on ? "border-blue-deep bg-blue-deep text-white" : "border-line bg-white text-slate"}`}
                          >
                            {d}
                          </button>
                        );
                      })}
                    </div>
                  </fieldset>
                  <fieldset className="flex flex-col gap-2.5">
                    <legend className="mb-2.5 text-sm font-semibold">Daily goal</legend>
                    <div className="flex flex-wrap gap-2">
                      {MINUTES.map(([v, label]) => (
                        <button
                          key={v}
                          type="button"
                          aria-pressed={p.daily_minutes === v}
                          onClick={() => update({ daily_minutes: v })}
                          className={`flex flex-[1_1_100px] cursor-pointer flex-col gap-0.5 rounded-xl border-[1.5px] p-3.5 text-left text-navy ${p.daily_minutes === v ? "border-blue-deep bg-sky" : "border-line bg-white"}`}
                        >
                          <span className="font-display text-xl font-extrabold">{v} min</span>
                          <span className="text-xs text-slate">{label}</span>
                        </button>
                      ))}
                    </div>
                  </fieldset>
                  <p className="text-sm text-slate-600">
                    {dayCount ? (
                      <>That's about <strong>{Math.floor(weekly / 60)}h{weekly % 60 ? ` ${weekly % 60}m` : ""}</strong> a week.</>
                    ) : (
                      <strong className="text-red-600">Pick at least one day.</strong>
                    )}
                  </p>
                </div>
              )}

              {step === 4 && needsChoose && !lead && !p.lead_exam && (
                <div className="grid grid-cols-[repeat(auto-fit,minmax(240px,1fr))] gap-3" data-testid="choose-first">
                  {(["sat", "act"] as const).map((ex) => (
                    <button
                      key={ex}
                      type="button"
                      onClick={() => chooseLead(ex)}
                      className="flex cursor-pointer flex-col gap-1.5 rounded-2xl border-2 border-line bg-white p-5 text-left hover:border-blue-deep"
                    >
                      <span className="font-display text-2xl font-extrabold">{ex.toUpperCase()} first</span>
                      <span className="text-sm text-slate">The other diagnostic stays available from your dashboard.</span>
                    </button>
                  ))}
                </div>
              )}

              {step === 4 && dx && (!needsChoose || lead || p.lead_exam) && (
                <div className="flex flex-col gap-4 rounded-2xl border border-line bg-white p-6" data-testid="dx-intro">
                  <div className="flex flex-wrap gap-4">
                    {isAct
                      ? [["Length", "About 30 min"], ["Questions", String(dx.questions)], ["Score", "Estimate"]].map(([k, v]) => (
                          <div key={k} className="flex-[1_1_140px] rounded-xl bg-slate-50 p-3.5">
                            <p className="text-xs text-slate">{k}</p>
                            <p className="mt-0.5 font-display text-[22px] font-extrabold">{v}</p>
                          </div>
                        ))
                      : [["Length", `${dx.minutes} min`], ["Questions", String(dx.questions)], ["Covers", `${dx.domains} domains`]].map(([k, v]) => (
                          <div key={k} className="flex-[1_1_140px] rounded-xl bg-slate-50 p-3.5">
                            <p className="text-xs text-slate">{k}</p>
                            <p className="mt-0.5 font-display text-[22px] font-extrabold">{v}</p>
                          </div>
                        ))}
                  </div>
                  <ul className="list-disc pl-[18px] text-sm leading-[1.8] text-slate-600">
                    {isAct ? (
                      <>
                        <li>This is a short diagnostic, not a full ACT. The score is an estimate, not an official score.</li>
                        <li>You can pause and come back. Your answers and remaining time are saved.</li>
                      </>
                    ) : (
                      <>
                        <li>Four short timed modules. The second module of each section adapts to how you did on the first, like the digital SAT.</li>
                        <li>It's a starting point, not a grade, so it's okay to miss some.</li>
                        <li>Have a calculator ready for Math, just like on the real test.</li>
                        <li>You can pause and come back. Your answers save automatically.</li>
                      </>
                    )}
                  </ul>
                </div>
              )}

              {error && <p role="alert" className="rounded-xl border border-red-200 bg-red-50 px-3.5 py-3 text-sm text-red-700">{error}</p>}

              <div className="flex items-center gap-3">
                {step > 1 && (
                  <button type="button" onClick={back} className="btn btn-secondary" data-testid="onboarding-back">Back</button>
                )}
                <span className="flex-1" />
                {step === 4 ? (
                  needsChoose && !lead && !p.lead_exam ? (
                    <span className="text-sm text-slate">Choose SAT or ACT to continue.</span>
                  ) : (
                  <>
                    <button type="button" onClick={() => finish(false)} disabled={busy} className="min-h-11 cursor-pointer px-4 font-semibold text-slate hover:text-navy" data-testid="skip-dx">Skip for now</button>
                    <button type="button" onClick={() => finish(true)} disabled={busy} aria-busy={busy} className="btn btn-primary min-h-[50px] px-[26px]" data-testid="start-dx">
                      {busy ? "Starting…" : "Start"}
                    </button>
                  </>
                  )
                ) : (
                  <button type="button" onClick={next} disabled={busy || (step === 3 && !dayCount)} aria-busy={busy} className="btn btn-primary min-h-[50px] px-[26px]">
                    Continue
                  </button>
                )}
              </div>
            </>
          )}
        </div>
      </main>
    </div>
  );
}
