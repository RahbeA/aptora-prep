import { ArrowRight } from "lucide-react";
import { paths } from "../../routes";
import { Ace } from "../Ace";
import { Pips } from "../ui";
import { LaunchLink } from "./Plans";

// An ACT example: SAT lessons come after launch. "Fix comma splices" is a real ACT English lesson (8 min).
const mastery = [
  { skill: "Conventions of Standard English", filled: 3 },
  { skill: "Production of Writing", filled: 2 },
  { skill: "Knowledge of Language", filled: 1 },
];

// The first screen is the viewport minus the 4rem nav and the 2.5rem Kentucky banner above the hero.
export function Hero() {
  return (
    <section className="overflow-hidden bg-linear-to-b from-white to-sky md:h-[calc(100svh-6.5rem)] md:min-h-[620px]">
      <div className="wrap flex h-full min-h-[calc(100svh-6.5rem)] flex-col items-center pt-[clamp(20px,4vh,56px)] text-center md:min-h-0">
        <Ace intro="wave" name="hero" className="size-[clamp(72px,12vh,120px)] shrink-0" />
        <h1 className="rise mt-[clamp(8px,1.6vh,16px)] max-w-[860px] text-[clamp(36px,min(6.4vw,7.4vh),76px)] font-extrabold leading-[1.02] tracking-[-0.03em]">
          Your next big score starts with a{" "}
          <span className="relative inline-block whitespace-nowrap text-blue">
            better plan.
            <svg viewBox="0 0 300 30" preserveAspectRatio="none" aria-hidden="true" className="underline-check absolute -bottom-2 left-0 h-4 w-full">
              <path pathLength={1} d="M4 15 L26 24 C90 10 190 6 296 4" fill="none" stroke="currentColor" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </span>
        </h1>
        <p className="rise mt-[clamp(14px,2.6vh,26px)] max-w-[600px] text-[clamp(16px,min(1.6vw,2.2vh),20px)] leading-relaxed text-slate [animation-delay:80ms]">
          ACT and SAT prep that teaches the concept first (ACT lessons now, SAT after launch), then proves you've learned it. Every skill is tracked to mastery, so you always know what to study next.
        </p>
        <div className="rise mt-[clamp(16px,3vh,30px)] flex flex-wrap justify-center gap-3 [animation-delay:160ms]">
          <LaunchLink
            to={paths.signup}
            className="btn btn-primary min-h-[52px] px-6 text-[17px]"
            waitlistLabel={<>Join the waitlist<ArrowRight className="size-[18px]" aria-hidden="true" /></>}
          >
            Start with a free diagnostic
            <ArrowRight className="size-[18px]" aria-hidden="true" />
          </LaunchLink>
          <a href="#how" className="btn btn-secondary min-h-[52px] px-[22px] text-[17px]">See how it works</a>
        </div>
        <p className="mt-3.5 text-[13px] text-slate">Free plan available · No credit card · For students and parents</p>

        <DashboardPeek />
      </div>
    </section>
  );
}

/** A glimpse of the student dashboard, cropped by the bottom of the hero. */
function DashboardPeek() {
  return (
    <div
      aria-hidden="true"
      className="mt-[clamp(20px,5vh,56px)] min-h-[150px] w-full max-w-[1040px] flex-1 basis-0 overflow-hidden rounded-t-[18px] border border-b-0 border-line bg-white text-left shadow-[0_30px_60px_-30px_rgba(37,99,235,0.35)] md:min-h-[110px]"
    >
      <div className="flex h-9 items-center gap-1.5 border-b border-line bg-slate-50 px-3.5">
        <span className="size-2.5 rounded-full bg-line" />
        <span className="size-2.5 rounded-full bg-line" />
        <span className="size-2.5 rounded-full bg-line" />
        <span className="ml-3.5 text-xs text-slate-400">aptoraprep.com/app/dashboard</span>
      </div>
      <div className="flex flex-wrap gap-4 bg-slate-50 p-5">
        <div className="sheet-dark flex min-w-0 flex-[2_1_380px] flex-col gap-2.5 rounded-[14px] bg-navy p-[18px] text-white">
          <span className="text-[11px] font-semibold uppercase tracking-[0.07em] text-blue-300">Today's plan · 30 min</span>
          <span className="font-display text-[22px] font-bold">Fix comma splices</span>
          <span className="h-1.5 rounded-full bg-white/15">
            <span className="block h-full w-3/5 rounded-full bg-blue" />
          </span>
          <span className="flex flex-wrap gap-2 text-xs">
            {["Lesson · 8 min", "8 practice questions", "3 mistakes to review"].map((t) => (
              <span key={t} className="rounded-lg bg-white/8 px-[9px] py-[5px]">{t}</span>
            ))}
          </span>
        </div>
        <div className="flex min-w-0 flex-[1_1_240px] flex-col gap-2.5 rounded-[14px] border border-line bg-white p-4">
          <span className="font-display text-[15px] font-bold">ACT English mastery</span>
          {mastery.map((m) => (
            <span key={m.skill} className="flex justify-between text-[13px]">
              <span>{m.skill}</span>
              <Pips filled={m.filled} color={m.filled === 3 ? "bg-navy" : "bg-blue"} />
            </span>
          ))}
        </div>
      </div>
    </div>
  );
}
