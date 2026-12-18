import type { ReactNode } from "react";
import { Link } from "react-router";
import { paths } from "../routes";
import { CHECK, LEFT, RIGHT } from "./logoPaths";

export function LogoMark({ className = "", animate = false }: { className?: string; animate?: boolean }) {
  return (
    <svg viewBox="230 255 780 725" className={`${animate ? "logo-animate" : ""} ${className}`} aria-hidden="true">
      <path className="logo-left" d={LEFT} fill="currentColor" />
      <path className="logo-right" d={RIGHT} fill="currentColor" />
      <path className="logo-check" d={CHECK} fill="currentColor" />
    </svg>
  );
}

/** A router link home by default; pass `href` (e.g. "#top") for an in-page anchor. */
function Wrap({ href, ...rest }: { href?: string; className: string; "aria-label": string; children: ReactNode }) {
  return href ? <a href={href} {...rest} /> : <Link to={paths.home} {...rest} />;
}

export function Logo({ light = false, href }: { light?: boolean; href?: string }) {
  return (
    <Wrap href={href} className="inline-flex items-center gap-2" aria-label="Aptora home">
      <LogoMark animate className={`h-8 w-auto ${light ? "text-white" : "text-blue"}`} />
      <span className={`font-display text-[1.6rem] font-bold leading-none tracking-tight ${light ? "text-white" : "text-navy"}`}>
        Aptora
      </span>
    </Wrap>
  );
}
