import { Ace } from "../Ace";
import { WaitlistForm } from "./WaitlistForm";

export function WaitlistSection() {
  return (
    <section id="waitlist" className="section scroll-mt-0 bg-navy text-white" aria-labelledby="waitlist-title">
      <div className="wrap grid items-center gap-10 lg:grid-cols-2 lg:gap-16">
        <div>
          <h2 id="waitlist-title" className="text-5xl font-extrabold leading-[1.02] tracking-[-0.025em] sm:text-6xl">Be part of the first Aptora class.</h2>
          <p className="mt-5 max-w-lg text-lg leading-relaxed text-slate-300">
            We're building a better way to prepare for the ACT and SAT. Join the waitlist to follow our progress and get the opportunity to access Aptora early. The first 100 people on the list get Aptora Pro free, for good, while spots remain.
          </p>
          <Ace mood="wave" className="mt-6 hidden w-40 lg:block" />
        </div>
        <div>
          <div className="rounded-3xl bg-white p-5 text-navy sm:p-8">
            <WaitlistForm location="waitlist_section" submitLabel="Get Early Access" />
          </div>
          <p className="mt-4 text-center text-sm text-slate-300">No commitment. Just updates and an opportunity to be among the first.</p>
        </div>
      </div>
    </section>
  );
}
