import { Check } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router";
import { PublicPage } from "../components/PublicPage";
import { paths } from "../routes";

// Placeholder prices in USD (from the design). Change here; the Parents page quotes the Family price too.
export const prices = {
  premium: { monthly: "$19", yearly: "$12.42" },
  family: { monthly: "$29", yearly: "$18.75" },
};

const compare = [
  ["Courses", "First unit each", "All", "All"],
  ["Practice questions", "20 / day", "Unlimited", "Unlimited"],
  ["Full-length practice tests", "Diagnostic only", "8 SAT · 6 ACT", "8 SAT · 6 ACT"],
  ["Ace tutor", "5 messages / day", "Unlimited", "Unlimited"],
  ["Students", "1", "1", "Up to 3"],
  ["Parent reports", "—", "Weekly", "Weekly and monthly"],
];

function Features({ items }: { items: string[] }) {
  return (
    <ul className="flex flex-col gap-2.5 text-sm">
      {items.map((t) => (
        <li key={t} className="flex gap-2.5">
          <Check className="mt-px size-[17px] shrink-0 text-blue-deep" aria-hidden="true" />
          {t}
        </li>
      ))}
    </ul>
  );
}

export default function Pricing() {
  const [yearly, setYearly] = useState(false);
  const period = yearly ? "yearly" : "monthly";
  const per = yearly ? "/ mo, billed yearly" : "/ month";
  const toggle = (on: boolean) =>
    `flex cursor-pointer items-center gap-2 rounded-[9px] px-[18px] py-[9px] text-sm font-semibold text-navy transition ${on ? "bg-white shadow-[0_1px_3px_rgba(16,28,56,0.12)]" : ""}`;
  const price = "font-display text-5xl font-extrabold tracking-[-0.02em]";
  const perClass = "font-sans text-base font-medium text-slate";

  return (
    <PublicPage>
      <section className="mx-auto flex max-w-[1200px] flex-col items-center gap-4 px-6 pb-10 pt-[72px] text-center">
        <h1 className="text-[clamp(40px,5.4vw,64px)] font-extrabold leading-[1.03] tracking-[-0.03em]">Start free. Upgrade when you're ready.</h1>
        <p className="max-w-[560px] text-lg leading-relaxed text-slate">The diagnostic and the first unit of every course are free. Premium unlocks everything.</p>
        <div role="group" aria-label="Billing period" className="mt-2.5 flex rounded-xl bg-slate-100 p-1">
          <button type="button" aria-pressed={!yearly} onClick={() => setYearly(false)} className={toggle(!yearly)}>Monthly</button>
          <button type="button" aria-pressed={yearly} onClick={() => setYearly(true)} className={toggle(yearly)}>
            Yearly<span className="text-[11px] font-bold text-green-600">Save 35%</span>
          </button>
        </div>
      </section>

      <section className="mx-auto flex max-w-[1200px] flex-wrap items-stretch gap-4 px-6 pb-[72px] pt-4">
        <div className="flex flex-[1_1_300px] flex-col gap-[18px] rounded-[20px] border border-line p-7">
          <div><h2 className="text-[22px] font-bold">Free</h2><p className="mt-1.5 text-sm text-slate">Try the method before you commit.</p></div>
          <p className={price}>$0</p>
          <Link to={paths.signup} className="btn btn-secondary w-full">Create free account</Link>
          <Features items={["Full diagnostic for SAT or ACT", "First unit of every course", "20 practice questions per day", "Daily game challenge and streaks"]} />
        </div>
        <div className="relative flex flex-[1_1_300px] flex-col gap-[18px] rounded-[20px] border-2 border-blue-deep p-7 shadow-[0_24px_50px_-28px_rgba(37,99,235,0.5)]">
          <span className="absolute -top-[13px] left-7 rounded-full bg-blue-deep px-3 py-1 text-xs font-bold text-white">Most students</span>
          <div><h2 className="text-[22px] font-bold">Premium</h2><p className="mt-1.5 text-sm text-slate">Everything one student needs.</p></div>
          <p className={price}>{prices.premium[period]}<span className={perClass}> {per}</span></p>
          <Link to={paths.signup} className="btn btn-primary w-full">Start 7-day free trial</Link>
          <Features items={["Every SAT and ACT course", "Unlimited practice and full-length tests", "Ace tutor and mistake analysis", "Personalized daily plan", "One connected parent"]} />
        </div>
        <div className="flex flex-[1_1_300px] flex-col gap-[18px] rounded-[20px] border border-line bg-slate-50 p-7">
          <div><h2 className="text-[22px] font-bold">Family</h2><p className="mt-1.5 text-sm text-slate">For households with more than one student.</p></div>
          <p className={price}>{prices.family[period]}<span className={perClass}> {per}</span></p>
          <Link to={`${paths.signup}?role=parent`} className="btn btn-secondary w-full">Start as a parent</Link>
          <Features items={["Premium for up to 3 students", "Parent dashboard for each student", "Weekly and monthly reports", "One bill, managed by the parent"]} />
        </div>
      </section>

      <section className="mx-auto max-w-[1000px] px-6 pb-[88px]" aria-labelledby="compare-title">
        <h2 id="compare-title" className="mb-5 text-[28px] font-extrabold">Compare plans</h2>
        <div className="overflow-x-auto rounded-2xl border border-line">
          <table className="w-full min-w-[560px] border-collapse text-left text-sm">
            <thead>
              <tr className="bg-slate-50">
                <th scope="col" className="px-[18px] py-3.5"><span className="sr-only">Feature</span></th>
                <th scope="col" className="px-[18px] py-3.5 font-display text-base">Free</th>
                <th scope="col" className="px-[18px] py-3.5 font-display text-base text-blue-deep">Premium</th>
                <th scope="col" className="px-[18px] py-3.5 font-display text-base">Family</th>
              </tr>
            </thead>
            <tbody>
              {compare.map(([label, free, premium, family]) => (
                <tr key={label} className="border-t border-line">
                  <th scope="row" className="px-[18px] py-3.5 font-medium">{label}</th>
                  <td className="px-[18px] py-3.5 text-slate">{free}</td>
                  <td className="px-[18px] py-3.5">{premium}</td>
                  <td className="px-[18px] py-3.5">{family}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="mt-5 text-[13px] text-slate">
          Placeholder prices in USD. Cancel anytime from Settings; Premium stays active through the end of the billing period.{" "}
          <Link to={paths.faq} className="text-blue-deep">Billing questions</Link>
        </p>
      </section>
    </PublicPage>
  );
}
