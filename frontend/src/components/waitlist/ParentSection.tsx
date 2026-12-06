import { Check } from "lucide-react";
import { useInView } from "../../lib/hooks";
import { Bar, SectionHeading, WaitlistLink } from "../ui";

const points = ["Visibility into learning activity", "Progress and completion tracking", "Insight into strengths and areas needing attention", "A more organized preparation experience"];

export function ParentSection() {
  const [ref, inView] = useInView<HTMLDivElement>();
  return (
    <section id="parents" className="section border-t border-line bg-slate-50" aria-labelledby="parents-title">
      <div className="wrap grid items-center gap-14 lg:grid-cols-[1.1fr_.9fr]">
        <figure ref={ref} className={`grow card order-2 p-5 sm:p-7 lg:order-1 ${inView ? "in" : ""}`}>
          <figcaption className="flex flex-wrap items-baseline justify-between gap-2 border-b border-line pb-4">
            <span className="font-display text-lg font-bold">Jordan's overview</span>
            <span className="text-xs text-slate">Planned parent view, sample data</span>
          </figcaption>
          <div className="grid gap-6 pt-5 sm:grid-cols-2">
            <div>
              <p className="text-sm text-slate">Course completion</p>
              <p className="mt-3 text-sm font-medium">ACT Mathematics</p>
              <Bar value={42} className="mt-1" />
              <p className="mt-3 text-sm font-medium">ACT English</p>
              <Bar value={18} className="mt-1" />
              <p className="mt-6 text-sm text-slate">Recent activity</p>
              <ul className="mt-2 space-y-1.5 text-sm">
                <li>Tuesday: finished a Functions lesson</li>
                <li>Thursday: practiced punctuation</li>
                <li>Saturday: reviewed missed questions</li>
              </ul>
            </div>
            <div>
              <p className="text-sm text-slate">Topic progress</p>
              <ul className="mt-2 divide-y divide-line text-sm">
                {[["Algebra", "Strong"], ["Grammar", "Strong"], ["Functions", "Improving"], ["Geometry", "Needs practice"]].map(([t, s]) => (
                  <li key={t} className="flex justify-between py-2.5">
                    <span className="font-medium">{t}</span>
                    <span className={s === "Strong" ? "text-green-700" : s === "Improving" ? "text-blue-deep" : "text-amber-700"}>{s}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </figure>
        <div className="order-1 lg:order-2">
          <SectionHeading id="parents-title" title="Support their goals. Understand their progress.">
            Parents shouldn't have to guess how preparation is going. Aptora is being designed to make student progress easier to understand.
          </SectionHeading>
          <ul className="mt-7 space-y-3">
            {points.map((p) => (
              <li key={p} className="flex items-start gap-3 font-medium">
                <Check className="mt-0.5 size-5 shrink-0 text-blue" aria-hidden="true" />
                {p}
              </li>
            ))}
          </ul>
          <WaitlistLink location="parents" className="mt-8">Join the Waitlist</WaitlistLink>
        </div>
      </div>
    </section>
  );
}
