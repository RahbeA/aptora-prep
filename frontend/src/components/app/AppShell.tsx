import { useEffect, useState } from "react";
import type { ReactNode } from "react";
import { Navigate, useLocation } from "react-router";
import { useAuth, type User } from "../../lib/auth";
import { useSummary } from "../../lib/learning";
import { useStudentSummary } from "../../lib/student";
import { stashInviteToken } from "../../lib/family";
import { homeFor, paths } from "../../routes";
import { CardSkeleton, OfflineBanner } from "../ds/feedback";
import { AppNav } from "./AppNav";
import { DetailsNudge } from "./DetailsNudge";
import { InShell } from "./shellContext";

type Role = "student" | "parent";

function Loading() {
  return (
    <div className="mx-auto flex min-h-svh max-w-xl flex-col justify-center gap-4 p-6 text-left">
      <CardSkeleton />
    </div>
  );
}

/**
 * Renders children only for a signed-in, verified user of `role`. Otherwise redirects: to log in
 * (and back afterwards), to email verification, or to the user's own area. Students who haven't
 * finished onboarding go there first, unless `allowUnboarded`.
 */
export function Guard({ role, allowUnboarded = false, children }: { role: Role; allowUnboarded?: boolean; children: (user: User) => ReactNode }) {
  const { status, user } = useAuth();
  const { pathname, search } = useLocation();
  stashInviteToken(); // keep a parent invite token (#parent=...) across the sign-in and onboarding redirects
  const student = !!user && user.email_verified && user.role !== "parent";
  const summary = useSummary(role === "student" && student);

  if (status === "loading") return <Loading />;
  if (!user) return <Navigate to={`${paths.login}?next=${encodeURIComponent(pathname + search)}`} replace />;
  if (!user.email_verified) return <Navigate to={paths.verify} replace />;
  const userRole: Role = user.role === "parent" ? "parent" : "student";
  if (userRole !== role) return <Navigate to={homeFor(userRole)} replace />;
  if (role === "student" && !allowUnboarded) {
    if (!summary.data) return summary.status === "error" ? <>{children(user)}</> : <Loading />;
    if (!summary.data.onboarded && pathname !== paths.onboarding) return <Navigate to={paths.onboarding} replace />;
  }
  return <>{children(user)}</>;
}

/** Frame for signed-in pages with the app navigation. */
export function AppShell({ role, children, bleed = false }: { role: Role; children: ReactNode; bleed?: boolean }) {
  return (
    <Guard role={role}>
      {(user) => <ShellFrame user={user} bleed={bleed}>{children}</ShellFrame>}
    </Guard>
  );
}

/** `bleed`: the page draws its own full-width background and padding (e.g. Ask Ace). */
function ShellFrame({ user, children, bleed }: { user: User; children: ReactNode; bleed: boolean }) {
  const summary = useStudentSummary(user.role !== "parent");
  return (
    <div className="flex min-h-svh flex-col bg-canvas min-[900px]:flex-row">
      <AppNav user={user} summary={summary} />
      <div className="flex min-w-0 flex-1 flex-col">
        <OfflineBanner />
        <Announcement role={user.role === "parent" ? "parent" : "student"} />
        <DetailsNudge user={user} />
        <main id="main" className={bleed ? "flex min-w-0 flex-1 flex-col max-[899px]:pb-16" : "mx-auto w-full max-w-[1120px] flex-1 px-4 pb-28 pt-6 sm:px-6 min-[900px]:px-10 min-[900px]:pb-16 min-[900px]:pt-9"}>
          <InShell.Provider value={true}>{children}</InShell.Provider>
        </main>
      </div>
    </div>
  );
}

/** Page title row used at the top of app pages. */
export function PageHeader({ title, sub, actions }: { title: ReactNode; sub?: ReactNode; actions?: ReactNode }) {
  return (
    <div className="mb-6 flex flex-wrap items-end justify-between gap-4">
      <div className="flex flex-col gap-1">
        <h1 className="text-[34px] font-extrabold tracking-[-0.025em]">{title}</h1>
        {sub && <p className="text-slate">{sub}</p>}
      </div>
      {actions}
    </div>
  );
}


type SiteStatus = { banner: { text: string; audience: string; tone: string } | null; flags: string[] };
let statusPromise: Promise<SiteStatus | null> | null = null;
/** Public site status (announcement banner, feature flags), fetched once per page load. */
export const siteStatus = () =>
  (statusPromise ??= fetch("/api/status/", { credentials: "include" }).then((r) => (r.ok ? r.json() : null)).catch(() => null));

function Announcement({ role }: { role: Role }) {
  const [b, setB] = useState<SiteStatus["banner"]>(null);
  const [closed, setClosed] = useState(false);
  useEffect(() => {
    void siteStatus().then((s) => s?.banner && (s.banner.audience === "all" || s.banner.audience === role) && setB(s.banner));
  }, [role]);
  if (!b || closed) return null;
  return (
    <div role="status" className={`flex items-center gap-3 px-4 py-2 text-sm font-medium ${b.tone === "warning" ? "bg-amber-50 text-amber-900" : "bg-sky text-blue-deep"}`}>
      <span className="flex-1">{b.text}</span>
      <button type="button" onClick={() => setClosed(true)} aria-label="Dismiss" className="cursor-pointer text-current opacity-70 hover:opacity-100">×</button>
    </div>
  );
}
