import { ArrowRight, Check, Lock } from "lucide-react";
import { Link } from "react-router";
import { Ace } from "../components/Ace";
import { FaqList } from "../components/FaqList";
import { LogoMark } from "../components/Logo";
import { PublicPage } from "../components/PublicPage";
import { LaunchLink } from "../components/home/Plans";
import { Eyebrow } from "../components/ui";
import { parentFaqs } from "../content/faq";
import { paths } from "../routes";

const h2 = "text-[clamp(32px,4vw,48px)] font-extrabold leading-[1.05] tracking-[-0.025em]";
const parentSignup = `${paths.signup}?role=parent`;

// Example data for the illustrations (a fictional student).
const week = [65, 38, 85, 0, 58, 100, 28];

export default function Parents() {
  return (
    <PublicPage>
      <section className="flex min-h-[calc(100svh-4rem)] items-center bg-linear-to-b from-white to-sky">
        <div className="mx-auto flex w-full max-w-[1200px] flex-wrap items-center gap-[clamp(32px,5vw,56px)] px-6 pb-[clamp(32px,6vh,64px)] pt-[clamp(24px,4vh,48px)]">
          <div className="flex min-w-0 flex-[1_1_440px] flex-col gap-5">
            <Eyebrow>For parents</Eyebrow>
            <h1 className="text-[clamp(40px,min(5.6vw,8vh),68px)] font-extrabold leading-[1.02] tracking-[-0.03em]">See the progress without hovering over it.</h1>
            <p className="max-w-[540px] text-[clamp(17px,1.6vw,19px)] leading-relaxed text-slate">
              Parents connect to a student's account only after the student accepts, and see only the areas the student chooses to share. You get a weekly email summary.
            </p>
            <div className="mt-1.5 flex flex-wrap gap-3">
              <LaunchLink
                to={parentSignup}
                className="btn btn-primary min-h-[52px] px-6 text-[17px]"
                waitlistLabel={<>Join the waitlist<ArrowRight className="size-[18px]" aria-hidden="true" /></>}
              >
                Create a parent account
                <ArrowRight className="size-[18px]" aria-hidden="true" />
              </LaunchLink>
              <a href="#how" className="btn btn-secondary min-h-[52px] px-[22px] text-[17px]">How connecting works</a>
            </div>
            <p className="text-[13px] text-slate">Free to create · The student stays in control of what's shared</p>
          </div>
          <div className="flex min-w-0 flex-[1_1_400px] justify-center">
            <article aria-label="Example weekly summary email" className="w-full max-w-[440px] overflow-hidden rounded-[20px] border border-line bg-white shadow-[0_30px_60px_-30px_rgba(37,99,235,0.4)]">
              <div className="flex items-center gap-2.5 border-b border-line bg-slate-50 px-[18px] py-3.5">
                <LogoMark className="h-[22px] w-auto text-blue" />
                <span className="flex min-w-0 flex-1 flex-col">
                  <span className="text-[13px] font-semibold">Week of November 23</span>
                  <span className="text-xs text-slate">Sunday summary from Aptora</span>
                </span>
              </div>
              <div className="flex flex-col gap-4 px-[18px] py-5">
                <div className="flex items-center gap-3">
                  <Ace mood="happy" intro="wave" name="pHero" className="size-16 shrink-0" />
                  <p className="text-[15px] leading-normal">Jordan studied <strong>4h 03m on 6 days</strong> this week. They finished 3 lessons and mastered 3 skills.</p>
                </div>
                <div className="grid grid-cols-2 gap-2.5">
                  <div className="rounded-xl bg-slate-50 p-3">
                    <p className="text-xs text-slate">Study time</p>
                    <p className="mt-0.5 font-display text-[22px] font-extrabold">4h 03m</p>
                    <p className="text-xs font-semibold text-green-600">+22% vs last week</p>
                  </div>
                  <div className="rounded-xl bg-slate-50 p-3">
                    <p className="text-xs text-slate">Skills mastered</p>
                    <p className="mt-0.5 font-display text-[22px] font-extrabold">+3</p>
                    <p className="text-xs text-slate">31 total</p>
                  </div>
                </div>
                <div className="rounded-xl border border-[#fde7c2] bg-[#fffaf0] p-3 text-sm leading-normal">
                  <strong>Areas for improvement:</strong> Expression of Ideas, 58% correct on 12 medium and hard questions this week.
                </div>
                <p className="text-[13px] leading-normal text-slate">Example email. Areas for improvement appear only if your student shares them.</p>
              </div>
            </article>
          </div>
        </div>
      </section>

      <section id="how" className="mx-auto max-w-[1200px] scroll-mt-[90px] px-6 py-24" aria-labelledby="how-title">
        <div className="flex flex-wrap items-end justify-between gap-6">
          <div className="max-w-[640px]">
            <Eyebrow>How connecting works</Eyebrow>
            <h2 id="how-title" className={`mt-3 ${h2}`}>Three steps, and your student decides what you see.</h2>
          </div>
          <Ace onView="point" dir={-1} name="pHow" className="size-[120px] shrink-0" />
        </div>
        <ol className="mt-12 grid grid-cols-[repeat(auto-fit,minmax(250px,1fr))] border-t-2 border-navy">
          {[
            ["Create your account", "Sign up as a parent and send an invite to the email your student uses for Aptora."],
            ["Your student accepts", "They choose which areas to share. Nothing is visible until they accept, and they can change it later."],
            ["Get the Sunday summary", "A short weekly email, plus a dashboard you can check any time. No daily alerts unless you turn them on."],
          ].map(([title, body], i) => (
            <li key={title} className="flex flex-col gap-2.5 pr-6 pt-6">
              <span className="font-display text-sm font-bold text-blue">0{i + 1}</span>
              <h3 className="text-[22px] font-bold">{title}</h3>
              <p className="text-[15px] leading-relaxed text-slate">{body}</p>
            </li>
          ))}
        </ol>
      </section>

      <section className="bg-sky" aria-labelledby="privacy-title">
        <div className="mx-auto flex max-w-[1200px] flex-col gap-10 px-6 py-24">
          <div className="max-w-[680px]">
            <Eyebrow>Privacy by default</Eyebrow>
            <h2 id="privacy-title" className={`mt-3 ${h2}`}>Enough to help. Not enough to hover.</h2>
          </div>
          <div className="flex flex-wrap gap-4">
            <div className="flex flex-[1_1_320px] flex-col gap-3 rounded-[18px] border border-line bg-white p-[26px]">
              <h3 className="text-[19px] font-bold">Parents can see</h3>
              {["Study time and streaks", "Course and skill progress", "Diagnostic results", "Goals and milestones"].map((t) => (
                <span key={t} className="flex items-center gap-2.5 text-[15px]"><Check className="size-[18px] text-green-600" aria-hidden="true" />{t}</span>
              ))}
            </div>
            <div className="flex flex-[1_1_320px] flex-col gap-3 rounded-[18px] border border-line bg-white p-[26px]">
              <h3 className="text-[19px] font-bold">Stays private</h3>
              {["Notes and bookmarks", "Individual answers", "Anything the student turns off"].map((t) => (
                <span key={t} className="flex items-center gap-2.5 text-[15px] text-slate"><Lock className="size-[18px]" aria-hidden="true" />{t}</span>
              ))}
            </div>
          </div>
        </div>
      </section>

      <section className="mx-auto flex max-w-[1200px] flex-wrap items-center gap-14 px-6 py-24" aria-labelledby="dash-title">
        <div className="flex min-w-0 flex-[1_1_380px] flex-col gap-4">
          <Eyebrow>The parent dashboard</Eyebrow>
          <h2 id="dash-title" className={h2}>One page for the whole week.</h2>
          <p className="lead">Study time by day, course progress, the latest diagnostic score, and, if your student shares it, the one or two areas with the lowest accuracy.</p>
        </div>
        <div aria-hidden="true" className="flex min-w-0 flex-[1_1_460px] flex-col gap-3.5 rounded-[20px] border border-line bg-slate-50 p-5 shadow-[0_18px_40px_-24px_rgba(37,99,235,0.28)]">
          <div className="flex items-center gap-3">
            <span className="grid size-11 place-items-center rounded-full bg-[#dbe8fe] font-display font-extrabold text-blue-deep">JR</span>
            <div className="flex-1">
              <p className="font-display text-lg font-extrabold">Jordan</p>
              <p className="text-[13px] text-slate">Grade 11 · SAT on Mar 13 · 104 days</p>
            </div>
            <span className="rounded-lg bg-green-50 px-[9px] py-[5px] text-xs font-bold text-green-700">6-day streak</span>
          </div>
          <div className="flex flex-col gap-2.5 rounded-[14px] border border-line bg-white p-4">
            <span className="text-[13px] font-semibold">Study this week</span>
            <div className="grid h-24 grid-cols-7 items-end gap-2">
              {week.map((h, i) => (
                <div
                  key={i}
                  className={h ? `rounded-t-[5px] rounded-b-[2px] ${i === 6 ? "bg-blue-300" : "bg-blue"}` : "h-[3px] rounded-[3px] bg-line"}
                  style={h ? { height: `${h}%` } : undefined}
                />
              ))}
            </div>
            <div className="grid grid-cols-7 gap-2 text-center text-[11px] text-slate">
              {["M", "T", "W", "T", "F", "S", "S"].map((d, i) => <span key={i}>{d}</span>)}
            </div>
          </div>
          <div className="grid grid-cols-[repeat(auto-fit,minmax(150px,1fr))] gap-2.5">
            <div className="flex flex-col gap-1.5 rounded-[14px] border border-line bg-white p-3.5">
              <span className="text-xs text-slate">SAT Math</span>
              <span className="font-display text-xl font-extrabold">46%</span>
              <span className="flex h-1.5 overflow-hidden rounded-[5px] bg-sky"><span className="w-[30%] bg-navy" /><span className="w-[16%] bg-blue" /></span>
            </div>
            <div className="flex flex-col gap-1.5 rounded-[14px] border border-line bg-white p-3.5">
              <span className="text-xs text-slate">Diagnostic range</span>
              <span className="font-display text-xl font-extrabold">1250–1330</span>
              <span className="text-xs text-slate">Goal 1450</span>
            </div>
          </div>
        </div>
      </section>

      <section className="px-6 pb-24">
        <div className="mx-auto flex max-w-[1152px] flex-wrap items-center justify-between gap-8 rounded-3xl border border-line bg-slate-50 px-[clamp(24px,5vw,56px)] py-10">
          <div className="flex flex-[1_1_420px] flex-col gap-2.5">
            <Eyebrow>Pricing</Eyebrow>
            <h2 className="text-[clamp(28px,3.4vw,40px)] font-extrabold leading-[1.1] tracking-[-0.025em]">Parent accounts are free.</h2>
            <p className="text-[17px] leading-relaxed text-slate">
              Students can use Aptora on the Free plan, or on Pro at $25 a month with the price locked while subscribed.
            </p>
          </div>
          <Link to={paths.pricing} className="btn btn-secondary min-h-[52px] px-[22px] text-[17px]">
            See pricing
            <ArrowRight className="size-[18px]" aria-hidden="true" />
          </Link>
        </div>
      </section>

      <section className="mx-auto flex max-w-[880px] flex-col gap-6 px-6 pb-24" aria-labelledby="pfaq-title">
        <h2 id="pfaq-title" className="text-center text-[clamp(32px,4vw,44px)] font-extrabold tracking-[-0.025em]">Questions from parents</h2>
        <FaqList items={parentFaqs} />
      </section>

      <section className="px-6 pb-24">
        <div className="sheet-light mx-auto flex max-w-[1152px] flex-wrap items-center gap-8 rounded-3xl bg-blue-deep px-[clamp(24px,5vw,64px)] py-14 text-white">
          <div className="flex flex-[1_1_420px] flex-col gap-3.5">
            <h2 className={h2}>Set it up in two minutes.</h2>
            <p className="text-lg leading-relaxed text-blue-100">Create a parent account and send your student an invite. You'll get the first summary next Sunday.</p>
            <div className="mt-2">
              <LaunchLink to={parentSignup} className="btn min-h-[52px] bg-white px-6 text-[17px] font-bold text-navy shadow-[0_3px_0_#1b46a8] hover:bg-sky" waitlistLabel="Join the waitlist">Create a parent account</LaunchLink>
            </div>
          </div>
          <Ace mood="happy" onView="wave" name="pCta" className="size-[170px] shrink-0 drop-shadow-[0_10px_20px_rgba(16,28,56,0.3)]" />
        </div>
      </section>
    </PublicPage>
  );
}
