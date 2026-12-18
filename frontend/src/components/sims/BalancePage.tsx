import { Scale } from "lucide-react";
import { useCallback, useRef, useState } from "react";
import { track } from "../../lib/analytics";
import { recordContentSource } from "../../lib/source";
import { paths } from "../../routes";
import { Ace } from "../Ace";
import { PageShell } from "../PageShell";
import { WaitlistForm } from "../waitlist/WaitlistForm";
import BalanceSim from "./balance";

export const BALANCE_SOURCE = "simulator_balance";

/** The balance-scale simulator from the course, as a free standalone challenge. */
const config = {
  problems: [
    { left: [1, 3], right: [0, 7] },
    { left: [3, 2], right: [1, 8] },
    { left: [2, -3], right: [0, 5] },
  ],
  goals: [
    { text: "Solve x + 3 = 7", when: { solved: true, problem: 0 } },
    { text: "Solve 3x + 2 = x + 8", when: { solved: true, problem: 1 } },
    { text: "Solve 2x − 3 = 5", when: { solved: true, problem: 2 } },
  ],
  win: "All three solved. You kept the scale level every step, which is exactly how algebra works.",
};

export function BalancePage() {
  const [done, setDone] = useState(false);
  const cta = useRef<HTMLElement>(null);
  const started = useRef(false);

  const complete = useCallback(() => {
    recordContentSource(BALANCE_SOURCE, "3/3");
    track("diagnostic_complete", { content: BALANCE_SOURCE, score: "3" });
    setDone(true);
    setTimeout(() => cta.current?.scrollIntoView({ behavior: "smooth", block: "center" }), 900);
  }, []);

  return (
    <PageShell back={{ href: paths.diagnostics, label: "All diagnostics" }}>
      <div className="sheet bg-gradient-to-b from-white to-sky">
        <div className="wrap py-8 sm:py-12">
          <header className="rise mx-auto max-w-2xl text-center">
            <p className="inline-flex items-center gap-1.5 rounded-lg bg-white px-3 py-1 text-sm font-medium text-blue-deep shadow-sm">
              <Scale className="size-4" aria-hidden="true" /> Free simulator from the Aptora course
            </p>
            <h1 className="mt-4 text-4xl font-extrabold leading-[1.05] tracking-[-0.02em] sm:text-6xl">The Balance Scale</h1>
            <p className="lead mx-auto mt-4 max-w-xl">
              An equation is a scale that has to stay level. Take things off, add things, divide, but do it to both sides. Solve all three equations to finish.
            </p>
          </header>

          <div
            className="mx-auto mt-8 max-w-5xl"
            onPointerDown={() => {
              if (!started.current) {
                started.current = true;
                track("diagnostic_start", { content: BALANCE_SOURCE });
              }
            }}
          >
            <BalanceSim
              config={config}
              title="Keep the scale level"
              prompt="Pick an equation, then do the same thing to both sides until one x box is left by itself."
              onComplete={complete}
            />
          </div>

          {done && (
            <section ref={cta} className="success mx-auto mt-8 grid max-w-5xl items-center gap-6 rounded-3xl bg-navy p-6 text-white sm:p-8 lg:grid-cols-[1fr_1.1fr]" aria-labelledby="sim-done-title">
              <div>
                <Ace mood="cheer" className="w-24" label="Ace celebrating" />
                <h2 id="sim-done-title" className="mt-3 text-3xl font-extrabold leading-tight sm:text-4xl">You solved all three. Want more like this?</h2>
                <p className="mt-3 leading-relaxed text-slate-300">
                  This simulator is one piece of Aptora's ACT and SAT courses, with interactive lessons for algebra, geometry, data, grammar and more. Join the waitlist for early access.
                </p>
              </div>
              <div className="rounded-2xl bg-white p-5 text-navy sm:p-6">
                <WaitlistForm location="simulator_balance_results" submitLabel="Get Early Access" source={{ content: BALANCE_SOURCE, score: "3/3" }} />
              </div>
            </section>
          )}
        </div>
      </div>
    </PageShell>
  );
}
