import { Ace } from "../Ace";
import { WaitlistForm } from "./WaitlistForm";

export function HeroSection() {
  return (
    <section id="top" className="bg-gradient-to-b from-white to-sky" aria-labelledby="hero-title">
      <div className="wrap rise flex min-h-[calc(100svh-4rem)] flex-col items-center justify-center py-6 text-center sm:py-10 lg:max-h-[52rem]">
        <Ace mood="wave" className="w-24 sm:w-36" />
        <h1 id="hero-title" className="mt-3 max-w-3xl text-[clamp(2.1rem,11vw,2.75rem)] sm:mt-5 font-extrabold leading-[1.03] tracking-[-0.025em] sm:text-7xl">
          Your next big score starts with a{" "}
          <span className="relative inline-block whitespace-nowrap text-blue">
            better plan.
            <svg viewBox="0 0 300 30" preserveAspectRatio="none" className="underline-check absolute -bottom-2 left-0 h-4 w-full" aria-hidden="true">
              <path pathLength={1} d="M4 15 L26 24 C90 10 190 6 296 4" fill="none" stroke="currentColor" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </span>
        </h1>
        <p className="lead mt-5 max-w-xl text-base! sm:mt-6 sm:text-xl!">ACT and SAT prep courses, coming soon. For students and parents.</p>
        <div className="mt-6 w-full max-w-2xl sm:mt-8">
          <WaitlistForm location="hero" compact />
        </div>
        <a
          href="/actillion"
          className="mt-6 inline-flex min-h-11 items-center gap-2 rounded-full border border-line bg-white px-4 py-2 text-sm font-semibold text-navy shadow-sm transition hover:border-blue hover:text-blue-deep"
        >
          <span className="rounded-full bg-navy px-2 py-0.5 font-mono text-[0.7rem] font-bold tracking-wider text-[#ffc53d]">NEW</span>
          Play Actillion, the free daily ACT &amp; SAT game <span aria-hidden="true">→</span>
        </a>
        <a href="#preview" className="mt-4 text-sm font-semibold text-blue-deep hover:underline">
          See What's Coming
        </a>
      </div>
    </section>
  );
}
