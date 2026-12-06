import { Link } from "react-router";
import { paths } from "../routes";
import { LogoMark } from "./Logo";

const columns = [
  {
    title: "Prep",
    links: [
      { label: "SAT", to: paths.sat },
      { label: "ACT", to: paths.act },
      { label: "Pricing", to: paths.pricing },
      { label: "For parents", to: paths.parents },
    ],
  },
  {
    title: "Company",
    links: [
      { label: "About", to: paths.about },
      { label: "Blog", to: paths.blog },
      { label: "FAQ", to: paths.faq },
      { label: "Contact", to: paths.contact },
    ],
  },
  {
    title: "Legal",
    links: [
      { label: "Terms of Service", to: paths.terms },
      { label: "Privacy Policy", to: paths.privacy },
    ],
  },
];

/** Public site footer, shared by every marketing page. */
export function SiteFooter() {
  return (
    <footer className="border-t border-line bg-white pb-10 pt-14 text-sm text-slate">
      <div className="mx-auto grid max-w-[1200px] grid-cols-[repeat(auto-fit,minmax(160px,1fr))] gap-10 px-6">
        <div className="col-span-2 min-w-0">
          <Link to={paths.home} className="inline-flex items-center gap-2" aria-label="Aptora home">
            <LogoMark className="h-7 w-auto text-blue" />
            <span className="font-display text-2xl font-bold tracking-[-0.02em] text-navy">Aptora</span>
          </Link>
          <p className="mt-4 max-w-[340px] leading-relaxed">
            ACT and SAT preparation built around structured learning, targeted practice and measurable skill mastery.
          </p>
        </div>
        {columns.map((col) => (
          <div key={col.title} className="flex flex-col gap-2.5">
            <p className="mb-1 text-xs font-semibold uppercase tracking-[0.06em] text-navy">{col.title}</p>
            {col.links.map((l) => (
              <Link key={l.label} to={l.to} className="text-slate hover:text-navy">{l.label}</Link>
            ))}
          </div>
        ))}
      </div>
      <div className="mx-auto mt-10 flex max-w-[1200px] flex-col gap-1.5 border-t border-line px-6 pt-6 text-xs leading-relaxed">
        <p>© 2026 Aptora. All rights reserved.</p>
        <p>SAT is a trademark of College Board and ACT is a trademark of ACT, Inc. Neither is affiliated with or endorses Aptora.</p>
      </div>
    </footer>
  );
}
