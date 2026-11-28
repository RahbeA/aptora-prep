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
