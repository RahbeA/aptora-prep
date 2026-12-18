import type { ReactNode } from "react";
import { Footer } from "./waitlist/Footer";
import { Logo } from "./Logo";

/** Header and footer for pages other than the landing page. */
export function PageShell({ children, back }: { children: ReactNode; back?: { href: string; label: string } }) {
  return (
    <>
      <a href="#main" className="sr-only focus:not-sr-only focus:fixed focus:left-3 focus:top-3 focus:z-50 focus:rounded-lg focus:bg-white focus:p-3">Skip to content</a>
      <header className="sticky top-0 z-40 border-b border-line bg-white/85 backdrop-blur-md">
        <nav className="wrap flex h-16 items-center justify-between gap-3" aria-label="Main">
          <Logo href="/" />
          <div className="flex items-center gap-4">
            {back && (
              <a href={back.href} className="hidden text-sm font-medium text-slate hover:text-navy sm:inline">
                {back.label}
              </a>
            )}
            <a href="/#waitlist" className="btn btn-primary min-h-10! px-4! text-sm!">Join Waitlist</a>
          </div>
        </nav>
      </header>
      <main id="main" className="min-h-[70svh]">{children}</main>
      <Footer />
    </>
  );
}
