import { lazy, Suspense, useContext } from "react";
import { Link, useLocation } from "react-router";
import { Ace } from "../components/Ace";
import { InShell } from "../components/app/shellContext";
import { LaunchLink } from "../components/home/Plans";
import { PublicPage } from "../components/PublicPage";
import { useAuth, type User } from "../lib/auth";
import { homeFor, paths } from "../routes";

// The app frame loads on demand, so the public 404 (in the main bundle) doesn't pull in the app.
const AppShell = lazy(() => import("../components/app/AppShell").then((m) => ({ default: m.AppShell })));

const APP_PATH = /^\/(app|parent)(\/|$)/;
const Waiting = () => <div className="grid min-h-svh place-items-center text-slate" role="status">Loading…</div>;

/**
 * 404 for any URL without a page. Signed-in users inside the app (/app, /parent) get an in-app "not found"
 * in the app frame, with a link back to their dashboard; everyone else gets the public 404.
 */
export default function NotFound() {
  const inShell = useContext(InShell);
  const { status, user } = useAuth();
  const { pathname } = useLocation();
  if (inShell) return <AppNotFound user={user} />;
  if (APP_PATH.test(pathname)) {
    if (status === "loading") return <Waiting />;
    if (user?.email_verified) {
      return (
        <Suspense fallback={<Waiting />}>
          <AppShell role={user.role === "parent" ? "parent" : "student"}>
            <AppNotFound user={user} />
          </AppShell>
        </Suspense>
      );
    }
  }
  return (
    <PublicPage>
      <section className="sheet flex min-h-[70svh] flex-col items-center justify-center gap-3.5 px-8 py-16 text-center">
        <span className="font-display text-[120px] font-extrabold leading-[0.9] tracking-[-0.05em] text-blue" aria-hidden="true">404</span>
        <Ace mood="confused" intro="shake" className="-mt-[30px] size-[90px] shrink-0" />
        <h1 className="text-[28px] font-extrabold">This page skipped the test.</h1>
        <p className="max-w-[380px] text-slate">The link may be broken or the page may have moved. Try one of these instead.</p>
        <div className="flex flex-wrap justify-center gap-2.5">
          {user ? (
            <Link to={homeFor(user.role)} className="btn btn-primary min-h-[46px] px-[18px]">Go to dashboard</Link>
          ) : (
            <LaunchLink to={paths.signup} className="btn btn-primary min-h-[46px] px-[18px]" waitlistLabel="Join the waitlist">Get started free</LaunchLink>
          )}
          <Link to={paths.home} className="btn btn-secondary min-h-[46px] px-[18px]">Aptora home</Link>
        </div>
      </section>
    </PublicPage>
  );
}

/** The in-app "not found" state: no public header, just a way back to the dashboard. */
function AppNotFound({ user }: { user: User | null }) {
  return (
    <section className="flex min-h-[60svh] flex-col items-center justify-center gap-3.5 text-center" data-testid="app-not-found">
      <Ace mood="confused" intro="shake" className="size-[90px] shrink-0" />
      <h1 className="text-[28px] font-extrabold">We couldn't find that page.</h1>
      <p className="max-w-[380px] text-slate">The link may be broken, or the page may have moved.</p>
      <Link to={homeFor(user?.role)} className="btn btn-primary min-h-[46px] px-[18px]">Back to dashboard</Link>
    </section>
  );
}
