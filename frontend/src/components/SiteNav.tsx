import { Menu, X } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, NavLink, useLocation } from "react-router";
import { paths } from "../routes";
import { LaunchLink } from "./home/Plans";
import { LogoMark } from "./Logo";

export const siteNavLinks = [
  { label: "SAT", to: paths.sat },
  { label: "ACT", to: paths.act },
  { label: "For parents", to: paths.parents },
  { label: "Pricing", to: paths.pricing },
  { label: "About", to: paths.about },
  { label: "FAQ", to: paths.faq },
];

/**
 * Public site header. Full width at the top of the page; once you scroll (or open the menu)
 * it lifts into a floating rounded bar. The active link comes from the URL.
 */
export function SiteNav() {
  const [open, setOpen] = useState(false);
  const [top, setTop] = useState(true);
  const { pathname } = useLocation();
  const floating = !top || open;

  useEffect(() => setOpen(false), [pathname]);

  useEffect(() => {
    const onScroll = () => setTop(window.scrollY < 8);
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && setOpen(false);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("keydown", onKey);
    return () => {
      window.removeEventListener("scroll", onScroll);
      window.removeEventListener("keydown", onKey);
    };
  }, []);

  return (
    <>
      <div aria-hidden="true" className="h-16 w-full" />
      <header
        className={`fixed z-40 mx-auto overflow-hidden border border-b-line backdrop-blur-[14px] transition-all duration-250 ease-out ${
          floating
            ? "inset-x-3 top-3 max-w-[1224px] rounded-[18px] border-line bg-white/86 shadow-[0_14px_34px_-18px_rgba(16,28,56,0.28)]"
            : "inset-x-0 top-0 max-w-full rounded-none border-x-transparent border-t-transparent bg-white/96"
        }`}
      >
        <nav
          aria-label="Main"
          className={`mx-auto flex h-16 max-w-[1200px] items-center justify-between gap-4 transition-[padding] duration-250 ${
            floating ? "pl-5 pr-3" : "px-6"
          }`}
        >
          <Link to={paths.home} aria-label="Aptora home" className="inline-flex items-center gap-2">
            <LogoMark animate className="h-[30px] w-auto text-blue" />
            <span className="font-display text-[25px] font-bold leading-none tracking-[-0.02em] text-navy">Aptora</span>
          </Link>
          <ul className="hidden gap-7 text-sm font-medium min-[900px]:flex">
            {siteNavLinks.map((l) => (
              <li key={l.to}>
                <NavLink
                  to={l.to}
                  className={({ isActive }) => (isActive ? "font-semibold text-blue-deep" : "text-slate hover:text-navy")}
                >
                  {l.label}
                </NavLink>
              </li>
            ))}
          </ul>
          <div className="flex items-center gap-2">
            <Link to={paths.login} className="hidden px-3 text-sm font-semibold text-navy hover:text-blue-deep min-[900px]:block">
              Log in
            </Link>
            <LaunchLink to={paths.signup} className="btn btn-primary min-h-10! rounded-xl px-4! text-sm!" waitlistLabel="Join the waitlist">
              Get started free
            </LaunchLink>
            <button
              type="button"
              onClick={() => setOpen(!open)}
              aria-label={open ? "Close menu" : "Open menu"}
              aria-expanded={open}
              aria-controls="site-menu"
              className="grid size-10 cursor-pointer place-items-center rounded-[10px] border border-line bg-white text-navy min-[900px]:hidden"
            >
              {open ? <X className="size-5" /> : <Menu className="size-5" />}
            </button>
          </div>
        </nav>
        {open && (
          <ul id="site-menu" className="max-h-[calc(100vh-100px)] overflow-y-auto border-t border-line px-5 pb-4 pt-2 min-[900px]:hidden">
            {siteNavLinks.map((l) => (
              <li key={l.to}>
                <Link to={l.to} className="block py-3 font-display text-[19px] font-semibold text-navy">{l.label}</Link>
              </li>
            ))}
            <li>
              <Link to={paths.login} className="block py-3 font-display text-[19px] font-semibold text-blue-deep">Log in</Link>
            </li>
          </ul>
        )}
      </header>
    </>
  );
}
