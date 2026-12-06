import { useInView } from "../../lib/hooks";
import { SectionHeading } from "../ui";

const steps = [
  { title: "Join Aptora", text: "Sign up for the waitlist and be among the first to hear about early access." },
  { title: "Find your path", text: "Choose your preparation goal and get organized around the topics you need to learn." },
  { title: "Learn, practice, improve", text: "Work through lessons, practice questions and progress tracking as you prepare for test day." },
];

export function HowItWorks() {
  const [ref, inView] = useInView<HTMLOListElement>(0.4);
  return (
    <section id="how-it-works" className="section" aria-labelledby="how-title">
      <div className="wrap">
        <SectionHeading id="how-title" center title="A simpler way to prepare." />
        <ol ref={ref} className="mt-14 grid gap-10 md:grid-cols-3 md:gap-8">
          {steps.map((s, i) => (
            <li key={s.title} className="relative flex gap-5 md:block md:text-center">
              {i < 2 && (
                <span aria-hidden="true" className="absolute left-6 top-12 h-[calc(100%-0.5rem)] w-0.5 bg-line md:left-[calc(50%+2rem)] md:top-6 md:h-0.5 md:w-[calc(100%-2rem)]">
                  <span className={`block size-full origin-top-left bg-blue transition-transform duration-700 md:origin-left ${inView ? "scale-100" : "scale-y-0 md:scale-x-0 md:scale-y-100"}`} style={{ transitionDelay: `${i * 600}ms` }} />
                </span>
              )}
              <span aria-hidden="true" className="relative grid size-12 shrink-0 place-items-center rounded-full border-2 border-blue bg-white font-display text-xl font-bold text-blue-deep md:mx-auto">{i + 1}</span>
              <div>
                <h3 className="text-2xl font-bold md:mt-5">{s.title}</h3>
                <p className="mt-2 leading-relaxed text-slate md:mx-auto md:max-w-xs">{s.text}</p>
              </div>
            </li>
          ))}
        </ol>
      </div>
    </section>
  );
}
