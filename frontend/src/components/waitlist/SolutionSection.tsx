import { Check, Lock, Play } from "lucide-react";
import type { ReactNode } from "react";
import { useInView } from "../../lib/hooks";
import { Ace } from "../Ace";
import { grammarQuestion, SampleQuestion } from "./SampleQuestion";
import { Bar, SectionHeading } from "../ui";

const lessons = [
  { name: "Linear equations", state: "done" },
  { name: "Systems of equations", state: "done" },
  { name: "Functions and graphs", state: "now" },
  { name: "Quadratics", state: "next" },
] as const;

function Roadmap() {
  return (
    <div className="card relative p-6">
      <p className="font-display font-semibold">Algebra roadmap</p>
      <ol className="mt-4">
        {lessons.map((l, i) => (
          <li key={l.name} className="relative flex items-center gap-4 pb-5 last:pb-0">
            {i < lessons.length - 1 && <span className={`absolute left-[17px] top-9 h-[calc(100%-2.25rem)] w-0.5 ${l.state === "done" ? "bg-blue" : "bg-line"}`} />}
            <span className={`grid size-9 shrink-0 place-items-center rounded-full ${l.state === "done" ? "bg-blue text-white" : l.state === "now" ? "border-2 border-blue text-blue ring-4 ring-blue/15" : "border-2 border-line text-slate-400"}`}>
              {l.state === "done" ? <Check className="size-4" /> : l.state === "now" ? <Play className="size-4" /> : <Lock className="size-4" />}
            </span>
            <span className={l.state === "next" ? "text-slate" : "font-medium"}>{l.name}</span>
          </li>
        ))}
      </ol>
      <Ace mood="idle" className="absolute -bottom-6 -right-3 w-28" />
    </div>
  );
}

function ProgressCard() {
  const [ref, inView] = useInView<HTMLDivElement>();
  return (
    <div ref={ref} className={`grow card p-6 ${inView ? "in" : ""}`}>
      <div className="flex items-baseline justify-between">
        <p className="font-display font-semibold">Accuracy by topic</p>
        <p className="text-xs text-slate">Sample data</p>
      </div>
      <ul className="mt-4 space-y-3">
        {([["Algebra", 86], ["Functions", 71], ["Geometry", 48], ["Punctuation", 64]] as const).map(([n, v]) => (
          <li key={n} className="grid grid-cols-[6.5rem_1fr_2.5rem] items-center gap-3 text-sm">
            {n}
            <Bar value={v} />
            <span className="text-right text-xs font-semibold text-slate">{v}%</span>
          </li>
        ))}
      </ul>
      <p className="mt-5 rounded-xl bg-navy p-3 text-sm text-white">Next session: Geometry, circles and angles</p>
    </div>
  );
}

const pillars: { title: string; text: string; visual: ReactNode }[] = [
  { title: "Learn with structure", text: "Follow organized learning paths that help you build understanding one topic at a time.", visual: <Roadmap /> },
  { title: "Practice with purpose", text: "Move beyond random practice. Focus on the concepts and question types that deserve your attention.", visual: <div className="card p-6"><SampleQuestion q={grammarQuestion} /></div> },
  { title: "Understand your progress", text: "See what you've completed, spot areas that need attention and make your next study session count.", visual: <ProgressCard /> },
];

export function SolutionSection() {
  return (
    <section className="section bg-sky" aria-labelledby="solution-title">
      <div className="wrap">
        <SectionHeading id="solution-title" center title="One platform. A clearer path to your goals.">
          Lessons, practice and progress live together, so each study session picks up where the last one ended.
        </SectionHeading>
        <div className="mt-16 space-y-20">
          {pillars.map((p, i) => (
            <div key={p.title} className="grid items-center gap-8 md:grid-cols-2 md:gap-16">
              <div className={i % 2 ? "md:order-2" : ""}>
                <h3 className="text-3xl font-bold tracking-tight">{p.title}</h3>
                <p className="lead mt-3 max-w-md">{p.text}</p>
              </div>
              <div className="mx-auto w-full max-w-md">{p.visual}</div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
