import { useInView } from "../../lib/hooks";
import { LogoMark } from "../Logo";
import { WaitlistLink } from "../ui";

export function FinalCTA() {
  const [ref, inView] = useInView<HTMLDivElement>(0.4);
  return (
    <section className="section sheet bg-sky" aria-labelledby="final-title">
      <div ref={ref} className="wrap text-center">
        <div className="logo-hover mx-auto h-24 w-28">
          {inView && <LogoMark animate className="size-full text-blue" />}
        </div>
        <h2 id="final-title" className="h2 mx-auto mt-6 max-w-2xl">Your goals deserve a better game plan.</h2>
        <p className="lead mx-auto mt-4 max-w-xl">Get ready for a more organized, intentional approach to ACT and SAT preparation.</p>
        <WaitlistLink location="final_cta" className="mt-8">Join the Aptora Waitlist</WaitlistLink>
      </div>
    </section>
  );
}
