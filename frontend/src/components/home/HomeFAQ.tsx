import { Link } from "react-router";
import { homeFaqs } from "../../content/faq";
import { paths } from "../../routes";
import { FaqList } from "../FaqList";

export function HomeFAQ() {
  return (
    <section className="mx-auto flex max-w-[880px] flex-col gap-6 px-6 pb-24 pt-10" aria-labelledby="home-faq-title">
      <h2 id="home-faq-title" className="text-center text-[clamp(32px,4vw,44px)] font-extrabold tracking-[-0.025em]">Common questions</h2>
      <FaqList items={homeFaqs} />
      <Link to={paths.faq} className="self-center font-semibold text-blue-deep hover:text-[#1d54d0]">See all questions</Link>
    </section>
  );
}
