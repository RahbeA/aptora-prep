import { Ace } from "../Ace";
import { PageShell } from "../PageShell";
import { DiagnosticCards } from "./DiagnosticCards";

export function DiagnosticsHub() {
  return (
    <PageShell back={{ href: "/", label: "Back to home" }}>
      <section className="sheet bg-gradient-to-b from-white to-sky" aria-labelledby="hub-title">
        <div className="wrap rise py-12 sm:py-16">
          <div className="flex flex-col items-center text-center">
            <Ace mood="wave" className="w-24 sm:w-28" />
            <h1 id="hub-title" className="mt-3 max-w-2xl text-4xl font-extrabold leading-[1.05] tracking-[-0.02em] sm:text-6xl">
              Free ACT and SAT diagnostics
            </h1>
            <p className="lead mt-4 max-w-xl">Pick a subject. Ten questions each, with an explanation after every answer and a skill breakdown at the end.</p>
          </div>
          <div className="mx-auto mt-10 max-w-4xl">
            <DiagnosticCards />
          </div>
        </div>
      </section>
    </PageShell>
  );
}
