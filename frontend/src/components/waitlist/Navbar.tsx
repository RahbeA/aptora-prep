import { Menu, X } from "lucide-react";
import { useEffect, useState } from "react";
import { navLinks } from "../../config/site";
import { Logo } from "../Logo";
import { WaitlistLink } from "../ui";

export function Navbar() {
  const [open, setOpen] = useState(false);
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 8);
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
    <header className={`sticky top-0 z-40 border-b transition-colors ${scrolled || open ? "border-line bg-white/85 backdrop-blur-md" : "border-transparent bg-white"}`}>
      <nav className="wrap flex h-16 items-center justify-between gap-3" aria-label="Main">
        <Logo />
        <ul className="hidden items-center gap-7 text-sm font-medium text-slate lg:flex">
          {navLinks.map((l) => (
            <li key={l.href}>
              <a className="transition hover:text-navy" href={l.href}>{l.label}</a>
            </li>
          ))}
        </ul>
        <div className="flex items-center gap-2">
          <WaitlistLink location="nav" className="min-h-10! px-4! text-sm!">Join Waitlist</WaitlistLink>
          <button
            type="button"
            className="grid size-10 cursor-pointer place-items-center rounded-lg border border-line lg:hidden"
            aria-expanded={open}
            aria-controls="mobile-menu"
            aria-label={open ? "Close menu" : "Open menu"}
            onClick={() => setOpen(!open)}
          >
            {open ? <X className="size-5" /> : <Menu className="size-5" />}
          </button>
        </div>
      </nav>
      {open && (
        <ul id="mobile-menu" className="wrap border-t border-line pb-4 pt-2 lg:hidden">
          {navLinks.map((l) => (
            <li key={l.href}>
              <a className="block py-3 font-display text-lg font-semibold" href={l.href} onClick={() => setOpen(false)}>{l.label}</a>
            </li>
          ))}
        </ul>
      )}
    </header>
  );
}
