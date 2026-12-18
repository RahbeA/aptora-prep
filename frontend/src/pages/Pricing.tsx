import { PlanCards } from "../components/home/Plans";
import { PublicPage } from "../components/PublicPage";

/**
 * @deprecated There is no Family plan at launch. Only Parents.tsx still reads this, for its Family plan block;
 * delete both once that block is removed (cross-lane request in docs/BUILD_STATUS.md).
 */
export const prices = {
  family: { monthly: "$29", yearly: "$18.75" },
};

const questions: [string, string][] = [
  ["Is there a free trial?", "No. The Free plan has no time limit, so you can use it for as long as you like before deciding on Pro."],
  ["What is the price lock?", "Pro is $25 a month, and your price stays at $25 for as long as your subscription stays active."],
  ["What is the Founding 100?", "The first 100 people to join the waitlist get Pro free, permanently. Create your Aptora account with the same email you used on the waitlist."],
  ["Do parents pay for their own account?", "No. Parent accounts are free."],
];

export default function Pricing() {
  return (
    <PublicPage>
      <section className="mx-auto flex max-w-[1200px] flex-col items-center gap-4 px-6 pb-10 pt-[72px] text-center">
        <h1 className="text-[clamp(40px,5.4vw,64px)] font-extrabold leading-[1.03] tracking-[-0.03em]">Start free. Go Pro when you're ready.</h1>
        <p className="max-w-[560px] text-lg leading-relaxed text-slate">Two plans: Free, and Pro at $25 a month with your price locked in. The first 100 people on the waitlist get Pro for good.</p>
      </section>

      <section className="mx-auto max-w-[1000px] px-6 pb-[72px] pt-4" aria-label="Plans">
        <PlanCards />
      </section>

      <section className="mx-auto max-w-[1000px] px-6 pb-[88px]" aria-labelledby="pricing-faq-title">
        <h2 id="pricing-faq-title" className="mb-5 text-[28px] font-extrabold">Pricing questions</h2>
        <dl className="divide-y divide-line rounded-2xl border border-line">
          {questions.map(([q, a]) => (
            <div key={q} className="px-[18px] py-4">
              <dt className="font-semibold">{q}</dt>
              <dd className="mt-1 text-[15px] leading-relaxed text-slate">{a}</dd>
            </div>
          ))}
        </dl>
      </section>
    </PublicPage>
  );
}
