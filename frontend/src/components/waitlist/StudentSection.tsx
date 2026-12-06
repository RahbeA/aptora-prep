import { Check } from "lucide-react";
import { Ace } from "../Ace";
import { SectionHeading, WaitlistLink } from "../ui";

const points = ["Learn at your own pace", "Know what to study next", "Practice with exam-style questions", "Track your progress", "Build consistent study habits"];

export function StudentSection() {
  return (
    <section id="students" className="section" aria-labelledby="students-title">
      <div className="wrap grid items-center gap-14 lg:grid-cols-2">
        <div>
          <SectionHeading id="students-title" title="Take control of your preparation.">
            Whether you're starting months ahead or getting ready for your next test date, Aptora is designed to help you study with more structure and confidence.
          </SectionHeading>
          <ul className="mt-7 space-y-3">
            {points.map((p) => (
              <li key={p} className="flex items-center gap-3 font-medium">
                <span className="grid size-6 place-items-center rounded-full bg-blue text-white"><Check className="size-3.5" aria-hidden="true" /></span>
                {p}
              </li>
            ))}
          </ul>
          <WaitlistLink location="students" className="mt-8">Get Early Access</WaitlistLink>
        </div>

        <div className="relative mx-auto w-full max-w-md rounded-3xl bg-blue-deep p-5 sm:p-7">
          <Ace mood="wave" className="absolute -top-16 right-2 w-28" />
          <p className="font-display text-2xl font-bold text-white">This week's plan</p>
          <p className="text-sm text-blue-100">Concept preview</p>
          <div className="mt-5 grid grid-cols-7 gap-1.5" role="img" aria-label="Sample study week with four of seven days completed">
            {[..."MTWTFSS"].map((d, i) => (
              <div key={i} className={`rounded-lg py-2 text-center text-xs font-bold ${i < 4 ? "bg-white text-blue-deep" : "bg-white/15 text-white"}`}>
                {d}
                <div className="mt-1 flex justify-center">{i < 4 ? <Check className="size-3.5" /> : <span className="size-3.5" />}</div>
              </div>
            ))}
          </div>
          <ul className="mt-5 space-y-2">
            {[["Lesson: Quadratic functions", "15 min"], ["Practice: Comma rules", "10 questions"], ["Review: Missed questions", "5 questions"]].map(([t, m]) => (
              <li key={t} className="flex items-center justify-between gap-3 rounded-xl bg-white p-3.5 text-sm">
                <span className="font-semibold">{t}</span>
                <span className="shrink-0 text-slate">{m}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}
