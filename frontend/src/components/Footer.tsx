import { navLinks, site } from "../config/site";
import { Logo } from "./Logo";

export function Footer() {
  const social = Object.entries(site.social).filter(([, url]) => url);
  return (
    <footer className="border-t border-line pb-28 pt-14 text-sm text-slate md:pb-10">
      <div className="wrap grid gap-10 md:grid-cols-[2fr_1fr_1fr]">
        <div>
          <Logo href="/#top" />
          <p className="mt-4 max-w-sm">ACT and SAT preparation built around structured learning, targeted practice and progress tracking. Coming soon to {site.domain}.</p>
        </div>
        <ul className="space-y-2">
          {navLinks.map((l) => (
            <li key={l.href}><a className="hover:text-navy" href={l.href.startsWith("#") ? `/${l.href}` : l.href}>{l.label}</a></li>
          ))}
        </ul>
        <ul className="space-y-2">
          <li>{site.contactEmail ? <a className="hover:text-navy" href={`mailto:${site.contactEmail}`}>{site.contactEmail}</a> : "Contact email coming soon"}</li>
          {social.length ? social.map(([name, url]) => (
            <li key={name}><a className="capitalize hover:text-navy" href={url} rel="noreferrer" target="_blank">{name}</a></li>
          )) : <li>Social accounts coming soon</li>}
          <li><a className="hover:text-navy" href="/privacy.html">Privacy Policy</a></li>
          <li><a className="hover:text-navy" href="/terms.html">Terms of Service</a></li>
        </ul>
      </div>
      <div className="wrap mt-10 space-y-2 border-t border-line pt-6 text-xs">
        <p>© 2026 Aptora. All rights reserved.</p>
        <p>SAT is a trademark of College Board and ACT is a trademark of ACT, Inc. Neither is affiliated with or endorses Aptora.</p>
      </div>
    </footer>
  );
}
