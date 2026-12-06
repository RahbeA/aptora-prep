import { Search } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router";
import { Ace } from "../components/Ace";
import { FaqList } from "../components/FaqList";
import { PublicPage } from "../components/PublicPage";
import { faqCategories, faqs } from "../content/faq";
import { paths } from "../routes";

export default function FAQ() {
  const [cat, setCat] = useState<string>("All");
  const [query, setQuery] = useState("");
  const q = query.trim().toLowerCase();
  const items = faqs.filter((f) => (cat === "All" || f.cat === cat) && (!q || (f.q + f.a).toLowerCase().includes(q)));

  return (
    <PublicPage>
      <section className="mx-auto flex max-w-[1100px] flex-col gap-[18px] px-6 pb-8 pt-[72px]">
        <h1 className="text-[clamp(38px,5vw,60px)] font-extrabold tracking-[-0.03em]">Frequently asked questions</h1>
        <label className="flex h-[50px] max-w-[520px] items-center gap-2.5 rounded-xl border border-slate-300 px-3.5 text-slate focus-within:border-blue focus-within:ring-4 focus-within:ring-blue/20">
          <Search className="size-[18px] shrink-0" aria-hidden="true" />
          <span className="sr-only">Search questions</span>
          <input
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search questions"
            className="flex-1 bg-transparent text-base text-navy outline-none"
          />
        </label>
      </section>
      <section className="mx-auto flex max-w-[1100px] flex-wrap items-start gap-6 px-6 pb-24 pt-4 md:gap-10">
        <nav aria-label="Question categories" className="-mx-6 flex w-[calc(100%+3rem)] gap-1 overflow-x-auto px-6 md:sticky md:top-[88px] md:mx-0 md:w-auto md:flex-[0_0_220px] md:flex-col md:gap-0.5 md:overflow-visible md:px-0">
          {faqCategories.map((c) => (
            <button
              key={c}
              type="button"
              aria-pressed={cat === c}
              onClick={() => setCat(c)}
              className={`shrink-0 cursor-pointer whitespace-nowrap rounded-[9px] px-3 py-[9px] text-left text-sm transition ${cat === c ? "bg-sky font-semibold text-blue-deep" : "font-medium text-slate-600 hover:bg-slate-50"}`}
            >
              {c}
            </button>
          ))}
        </nav>
        <div className="flex min-w-0 flex-[1_1_480px] flex-col">
          {items.length ? (
            <FaqList key={`${cat}|${q}`} items={items} showCategory topBorder={false} />
          ) : (
            <div className="flex flex-col items-center gap-2.5 py-12 text-center" role="status">
              <Ace mood="confused" intro="shake" className="size-[72px] shrink-0 opacity-90" />
              <p className="font-display text-xl font-bold">No questions match "{query}"</p>
              <Link to={paths.contact} className="font-semibold text-blue-deep">Ask us directly</Link>
            </div>
          )}
          <div className="mt-8 flex flex-wrap items-center justify-between gap-4 rounded-2xl bg-sky p-[22px]">
            <p className="font-semibold">Still have a question?</p>
            <Link to={paths.contact} className="btn btn-primary min-h-11 px-[18px]">Contact us</Link>
          </div>
        </div>
      </section>
    </PublicPage>
  );
}
