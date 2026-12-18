import { PlanCards } from "../home/Plans";
import { SectionHeading } from "../ui";

/** Launch pricing on the waitlist landing. */
export function PricingSection() {
  return (
    <section id="pricing" className="section" aria-labelledby="pricing-title">
      <div className="wrap">
        <SectionHeading id="pricing-title" title="Simple pricing, starting free.">
          Free, or Pro at $25 a month with your price locked in. The first 100 people on the waitlist get Pro free, for good, while spots remain.
        </SectionHeading>
        <div className="mt-10">
          <PlanCards headingLevel={3} />
        </div>
      </div>
    </section>
  );
}
