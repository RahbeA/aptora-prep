import { Ace } from "./Ace";
import { DiagnosticCards } from "./diagnostic/DiagnosticCards";
import { SectionHeading } from "./ui";

export function DiagnosticsSection() {
  return (
    <section id="diagnostics" className="section bg-sky" aria-labelledby="diagnostics-title">
      <div className="wrap">
        <div className="flex items-end justify-between gap-6">
          <SectionHeading id="diagnostics-title" title="Try a free diagnostic.">
            Ten questions, a few minutes, and a clear picture of where you stand. No account needed.
          </SectionHeading>
          <Ace mood="think" className="hidden w-28 shrink-0 md:block" label="Ace thinking" />
        </div>
        <div className="mt-10">
          <DiagnosticCards />
        </div>
      </div>
    </section>
  );
}
