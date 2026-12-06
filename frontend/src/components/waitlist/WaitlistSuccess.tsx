import { setJoined } from "../../lib/hooks";
import { Ace } from "../Ace";

export function WaitlistSuccess({ firstName, role }: { firstName: string; role: string }) {
  return (
    <div role="status" className="success relative overflow-hidden py-2 text-center">
      <div className="confetti" aria-hidden="true">
        {Array.from({ length: 14 }, (_, i) => (
          <i key={i} style={{ left: `${(i * 37) % 100}%`, animationDelay: `${(i % 7) * 90}ms` }} />
        ))}
      </div>
      <div className="relative mx-auto w-32">
        <Ace mood="cheer" label="Ace celebrating" />
        <svg viewBox="0 0 48 48" className="success-check absolute right-0 top-3 size-11" aria-hidden="true">
          <circle cx="24" cy="24" r="22" fill="#16a34a" />
          <path pathLength={1} d="M14 25l7 7 14-15" fill="none" stroke="#fff" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      </div>
      <p className="mt-2 font-display text-3xl font-bold text-navy">You're on the list!</p>
      <p className="mx-auto mt-2 max-w-sm text-slate">
        {firstName},{" "}
        {role === "parent"
          ? "you're helping your student get a head start. We'll be in touch when Aptora is ready for early access."
          : "you're one step closer to a smarter way to prepare. We'll be in touch when Aptora is ready for early access."}
      </p>
      <button type="button" className="mt-4 text-sm font-semibold text-blue-deep underline" onClick={() => setJoined(null)}>
        Sign up another email
      </button>
    </div>
  );
}
