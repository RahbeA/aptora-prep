import type { AnchorHTMLAttributes, ReactNode } from "react";
import { track } from "../lib/analytics";

export function goToWaitlist(location: string) {
  track("waitlist_cta_click", { location });
  const section = document.getElementById("waitlist");
  section?.scrollIntoView({ block: "start" });
  section?.querySelector<HTMLInputElement>("input[name=firstName]")?.focus({ preventScroll: true });
}

export function WaitlistLink({
  location,
  children,
  className = "",
  ...rest
}: { location: string; children: ReactNode } & AnchorHTMLAttributes<HTMLAnchorElement>) {
  return (
    <a
      href="#waitlist"
      className={`btn btn-primary ${className}`}
      onClick={(e) => {
        e.preventDefault();
        goToWaitlist(location);
      }}
      {...rest}
    >
      {children}
    </a>
  );
}

export function SectionHeading({
  id,
  title,
  children,
  center = false,
}: {
  id?: string;
  title: ReactNode;
  children?: ReactNode;
  center?: boolean;
}) {
  return (
    <div className={`max-w-2xl ${center ? "mx-auto text-center" : ""}`}>
      <h2 id={id} className="h2">
        {title}
      </h2>
      {children && <p className="lead mt-4">{children}</p>}
    </div>
  );
}

export function Bar({ value, className = "" }: { value: number; className?: string }) {
  return (
    <div className={`h-2 overflow-hidden rounded-full bg-sky ${className}`}>
      <div className="bar-fill h-full rounded-full bg-blue" style={{ width: `${value}%` }} />
    </div>
  );
}

/** Skill-level pips: three segments, `filled` of them colored. Used for mastery everywhere. */
export function Pips({
  filled,
  color = "bg-blue",
  size = "sm",
  label,
}: {
  filled: number;
  color?: string;
  size?: "sm" | "md";
  label?: string;
}) {
  const dim = size === "md" ? "h-[9px] w-[18px]" : "h-2 w-4";
  return (
    <span className="flex gap-[3px]" role={label ? "img" : undefined} aria-label={label} aria-hidden={label ? undefined : true}>
      {[0, 1, 2].map((i) => (
        <span key={i} className={`${dim} rounded-[2px] ${i < filled ? color : "bg-line"}`} />
      ))}
    </span>
  );
}

/** Small uppercase label above a section heading. */
export function Eyebrow({ children, light = false }: { children: ReactNode; light?: boolean }) {
  return (
    <p className={`text-[13px] font-semibold uppercase tracking-[0.07em] ${light ? "text-blue-300" : "text-blue-deep"}`}>
      {children}
    </p>
  );
}
