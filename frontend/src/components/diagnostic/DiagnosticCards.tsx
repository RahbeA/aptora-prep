import { ArrowRight, BookOpen, Calculator, Clock, FlaskConical, SpellCheck, type LucideIcon } from "lucide-react";
import { diagnostics } from "../../diagnostics";

export const subjectIcons: Record<string, LucideIcon> = {
  math: Calculator,
  english: SpellCheck,
  reading: BookOpen,
  science: FlaskConical,
};

/** One card per diagnostic. Used on the landing page and the /diagnostics hub. */
export function DiagnosticCards() {
  return (
    <ul className="grid gap-4 sm:grid-cols-2">
      {diagnostics.map((d) => {
        const Icon = subjectIcons[d.slug] ?? BookOpen;
        return (
          <li key={d.slug}>
            <a
              href={`/diagnostics/${d.slug}/`}
              className={`card group flex h-full flex-col p-5 transition hover:-translate-y-0.5 hover:border-blue sm:p-6 ${d.versusAce ? "ring-2 ring-blue/30" : ""}`}
            >
              <div className="flex items-center justify-between gap-3">
                <span className="grid size-11 place-items-center rounded-xl bg-sky text-blue-deep">
                  <Icon className="size-5" aria-hidden="true" />
                </span>
                {d.versusAce ? (
                  <span className="rounded-md bg-blue-deep px-2 py-0.5 text-xs font-semibold text-white">Beat Ace</span>
                ) : (
                  <span className="rounded-md bg-sky px-2 py-0.5 text-xs font-medium text-blue-deep">{d.subject}</span>
                )}
              </div>
              <h3 className="mt-4 text-xl font-bold">{d.title}</h3>
              <p className="mt-1.5 flex-1 text-sm leading-relaxed text-slate">{d.tagline}</p>
              <p className="mt-4 flex items-center justify-between text-sm">
                <span className="flex items-center gap-1.5 text-slate">
                  <Clock className="size-4" aria-hidden="true" /> {d.questions.length} questions · about {d.minutes} min
                </span>
                <span className="flex items-center gap-1 font-display font-semibold text-blue-deep">
                  Start <ArrowRight className="size-4 transition group-hover:translate-x-0.5" aria-hidden="true" />
                </span>
              </p>
            </a>
          </li>
        );
      })}
    </ul>
  );
}
