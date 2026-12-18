import { Link } from "react-router";
import { paths } from "../../routes";
import { FaqList, type Faq } from "../FaqList";

/** Homepage questions. Every answer must match what the app does today. */
const homeFaqs: Faq[] = [
  { q: "Is Aptora for the SAT, the ACT, or both?", a: "Both. You pick your exam during onboarding, or choose both and pick which diagnostic to take first. You can add the other exam later in your account." },
  { q: "How is this different from a question bank?", a: "Questions are one part. Skills have lessons with worked examples and checks, and your daily plan points you to the next lesson and to practice on your weakest skill." },
  { q: "Is my Aptora score my real SAT or ACT score?", a: "No. It's an estimate from Aptora's diagnostic. It's useful for tracking improvement, but it isn't an official or guaranteed score." },
  { q: "What can parents see?", a: "Only what the student agrees to share, such as study time, course progress, goals and diagnostic results. Notes, bookmarks and individual answers stay private." },
  { q: "How much does it cost?", a: "Aptora has a Free plan, and Pro at $25 a month with the price locked while you stay subscribed. The first 100 people on the waitlist get Pro free, for good. There's no free trial and no card needed to start." },
];

export function HomeFAQ() {
  return (
    <section className="mx-auto flex max-w-[880px] flex-col gap-6 px-6 pb-24 pt-10" aria-labelledby="home-faq-title">
      <h2 id="home-faq-title" className="text-center text-[clamp(32px,4vw,44px)] font-extrabold tracking-[-0.025em]">Common questions</h2>
      <FaqList items={homeFaqs} />
      <Link to={paths.faq} className="self-center font-semibold text-blue-deep hover:text-[#1d54d0]">See all questions</Link>
    </section>
  );
}
