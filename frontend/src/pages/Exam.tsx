import { BookOpen, CircleCheck, ListOrdered, Network, PencilLine, TrendingUp } from "lucide-react";
import { Link } from "react-router";
import { Ace } from "../components/Ace";
import { PublicPage } from "../components/PublicPage";
import { LaunchLink } from "../components/home/Plans";
import { Eyebrow, Pips } from "../components/ui";
import { exams, type ExamKey } from "../content/exams";
import { paths } from "../routes";

const h2 = "text-[clamp(30px,3.8vw,44px)] font-extrabold leading-[1.08] tracking-[-0.025em]";

/** /sat and /act. */
export default function Exam({ exam }: { exam: ExamKey }) {
  const d = exams[exam];
  const sample = d.sample;
  return (
    <PublicPage>
      <section className="sheet bg-sky">
        <div className="mx-auto flex max-w-[1200px] flex-wrap items-end gap-12 px-6 pb-16 pt-[72px]">
          <div className="flex min-w-0 flex-[1_1_520px] flex-col gap-[18px]">
            <nav aria-label="Exam" className="flex gap-1.5 self-start rounded-[10px] border border-line bg-white p-1">
              {(["sat", "act"] as const).map((k) => (
                <Link
                  key={k}
                  to={k === "sat" ? paths.sat : paths.act}
                  aria-current={k === exam ? "page" : undefined}
                  className={`rounded-[7px] px-4 py-1.5 text-sm font-bold ${k === exam ? "bg-navy text-white" : "text-slate hover:text-navy"}`}
                >
                  {exams[k].name}
                </Link>
              ))}
            </nav>
            <h1 className="text-[clamp(40px,5.6vw,68px)] font-extrabold leading-[1.02] tracking-[-0.03em]">{d.title}</h1>
            <p className="max-w-[580px] text-[19px] leading-relaxed text-slate">{d.lead}</p>
            <div className="mt-1.5 flex flex-wrap gap-3">
              <LaunchLink to={paths.signup} className="btn btn-primary min-h-[52px] px-6 text-[17px]" waitlistLabel="Join the waitlist">{d.cta}</LaunchLink>
              {d.sample && <a href="#sample" className="btn btn-secondary min-h-[52px] px-5 text-[17px]">See a sample lesson</a>}
            </div>
          </div>
          <dl className="grid flex-[0_1_380px] grid-cols-2 gap-px overflow-hidden rounded-2xl border border-line bg-line">
            {d.facts.map((f) => (
              <div key={f.k} className="bg-white p-[18px]">
                <dt className="text-xs font-medium text-slate">{f.k}</dt>
                <dd className="mt-1 font-display text-2xl font-extrabold">{f.v}</dd>
              </div>
            ))}
          </dl>
        </div>
      </section>

      <section className="mx-auto flex max-w-[1200px] flex-col gap-9 px-6 py-[88px]" aria-labelledby="course-title">
        <div className="max-w-[700px]">
          <Eyebrow>The course</Eyebrow>
          <h2 id="course-title" className={`mt-3 ${h2}`}>{d.courseHead}</h2>
        </div>
        <div className="grid grid-cols-[repeat(auto-fit,minmax(min(100%,300px),1fr))] gap-4">
          {d.sections.map((s) => (
            <div key={s.name} className="flex flex-col gap-3.5 rounded-[18px] border border-line bg-white p-6">
              <div className="flex items-baseline justify-between gap-2">
                <h3 className="text-2xl font-extrabold">{s.name}</h3>
                <span className="whitespace-nowrap text-[13px] text-slate">{s.meta}</span>
              </div>
              <p className="text-sm leading-relaxed text-slate">{s.desc}</p>
              <ul className="border-t border-line">
                {s.domains.map((dm) => (
                  <li key={dm.n} className="flex justify-between gap-3 border-b border-slate-100 py-2.5 text-sm">
                    <span className="font-semibold">{dm.n}</span>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      </section>

      {sample && (
        <section id="sample" className="scroll-mt-20 bg-navy text-white" aria-labelledby="sample-title">
          <div className="mx-auto flex max-w-[1200px] flex-wrap items-center gap-12 px-6 py-[88px]">
            <div className="flex min-w-0 flex-[1_1_380px] flex-col gap-4">
              <Eyebrow light>Sample learning experience</Eyebrow>
              <h2 id="sample-title" className={h2}>Every lesson is built around one skill.</h2>
              <p className="text-[17px] leading-relaxed text-slate-300">A short explanation, a worked example, a try-it question, then a check.</p>
              <ul className="mt-2 flex flex-col gap-2.5 text-[15px]">
                {[
                  [BookOpen, "A short concept explanation"],
                  [ListOrdered, "Worked example, one step at a time"],
                  [CircleCheck, "A check that counts toward your mastery"],
                ].map(([Icon, text]) => {
                  const I = Icon as typeof BookOpen;
                  return (
                    <li key={text as string} className="flex items-center gap-2.5">
                      <I className="size-[18px] text-blue-300" aria-hidden="true" />
                      {text as string}
                    </li>
                  );
                })}
              </ul>
            </div>
            <div className="min-w-0 flex-[1_1_460px] overflow-hidden rounded-[18px] bg-white text-navy" aria-label="Sample lesson step">
              <div className="flex items-center justify-between border-b border-line px-5 py-3.5 text-[13px]">
                <span className="text-slate">{sample.crumb}</span>
                <span className="font-semibold text-blue-deep">Step 2 of 5</span>
              </div>
              <div className="flex flex-col gap-3.5 p-6">
                <h3 className="text-[22px] font-bold">{sample.title}</h3>
                <p className="leading-[1.7] text-slate-700">{sample.body}</p>
                <div className="overflow-x-auto rounded-xl border border-line bg-slate-50 p-4 font-mono text-[15px] leading-[1.9]">
                  {sample.work.map((line, i) => <div key={i} className="whitespace-pre">{line}</div>)}
                </div>
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <span className="flex items-center gap-1.5 text-xs text-slate">
                    <Pips filled={1} />
                    {sample.skill}
                  </span>
                  <span className="rounded-[10px] bg-blue-deep px-3.5 py-2 font-display text-sm font-semibold text-white shadow-[0_3px_0_#1b46a8]">Check yourself</span>
                </div>
              </div>
            </div>
          </div>
        </section>
      )}

      <section className="mx-auto grid max-w-[1200px] grid-cols-[repeat(auto-fit,minmax(260px,1fr))] gap-8 px-6 py-[88px]">
        {[
          { Icon: Network, title: "Skill-based learning", body: d.skillText },
          { Icon: PencilLine, title: "Practice and assessments", body: d.practiceText },
          { Icon: TrendingUp, title: "Diagnostics and tracking", body: "Start with a diagnostic to see where you stand in each section, then track every skill's mastery level. Aptora scores are estimates, not official scores." },
        ].map(({ Icon, title, body }) => (
          <div key={title} className="flex flex-col gap-2.5">
            <span className="grid size-11 place-items-center rounded-xl bg-sky text-blue-deep"><Icon className="size-[22px]" aria-hidden="true" /></span>
            <h3 className="text-[21px] font-bold">{title}</h3>
            <p className="leading-relaxed text-slate">{body}</p>
          </div>
        ))}
      </section>

      <section className="px-6 pb-24">
        <div className="mx-auto flex max-w-[1152px] flex-wrap items-center justify-between gap-6 rounded-3xl border border-line bg-sky px-[clamp(24px,5vw,56px)] py-12">
          <div className="flex items-center gap-5">
            <Ace mood="happy" name={`exam-${exam}`} className="size-20 shrink-0" />
            <h2 className="max-w-[520px] text-[clamp(26px,3vw,36px)] font-extrabold tracking-[-0.02em]">{d.ctaHead}</h2>
          </div>
          <LaunchLink to={paths.signup} className="btn btn-primary min-h-[52px] px-6 text-[17px]" waitlistLabel="Join the waitlist">Get started free</LaunchLink>
        </div>
      </section>
    </PublicPage>
  );
}
