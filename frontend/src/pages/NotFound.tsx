import { Link } from "react-router";
import { Ace } from "../components/Ace";
import { LaunchLink } from "../components/home/Plans";
import { PublicPage } from "../components/PublicPage";
import { useAuth } from "../lib/auth";
import { homeFor, paths } from "../routes";

/** 404 for any URL without a page. */
export default function NotFound() {
  const { user } = useAuth();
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
