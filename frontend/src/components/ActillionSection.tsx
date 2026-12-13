import { ArrowRight, Rocket, Timer, Users } from "lucide-react";

const STEPS = [
  { icon: Timer, title: "7 prompts, 25 seconds each", body: "Math, English and science, the way the ACT and SAT test them." },
  { icon: Rocket, title: "Rarer answers fly higher", body: "Name a right answer nobody else thought of and climb toward space." },
  { icon: Users, title: "Race your friends", body: "Send your link and see who climbs highest, every day." },
];

/** Homepage promo for Actillion, the free daily game at /actillion. */
export function ActillionSection() {
  return (
    <section
      id="daily-game"
      aria-labelledby="actillion-title"
      className="relative overflow-hidden bg-[linear-gradient(180deg,#03060f_0%,#0a1636_45%,#17327a_100%)] py-16 text-white sm:py-24"
    >
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 opacity-70 [background-image:radial-gradient(1.5px_1.5px_at_10%_20%,#fff_60%,transparent_62%),radial-gradient(1.2px_1.2px_at_30%_70%,#fff_60%,transparent_62%),radial-gradient(1.5px_1.5px_at_55%_15%,#fff_60%,transparent_62%),radial-gradient(1.2px_1.2px_at_80%_40%,#fff_60%,transparent_62%),radial-gradient(1.5px_1.5px_at_92%_80%,#fff_60%,transparent_62%)] [background-size:320px_320px]"
      />
      <div className="wrap relative grid items-center gap-10 lg:grid-cols-[1fr_1.05fr]">
        <div>
          <p className="inline-flex items-center gap-2 rounded-full border border-[#ffc53d]/60 bg-[#ffc53d]/10 px-3 py-1 font-mono text-xs font-bold tracking-[0.18em] text-[#ffc53d]">
            NEW · FREE DAILY GAME
          </p>
          <h2 id="actillion-title" className="mt-4 font-display text-4xl font-extrabold leading-[1.05] tracking-[-0.02em] sm:text-5xl">
            <span className="text-[#7cc4ff]">Act</span>illion: the daily ACT &amp; SAT climb.
          </h2>
          <p className="mt-4 max-w-xl text-lg leading-relaxed text-[#cfe0ff]">
            A new puzzle every day. It takes about three minutes, and the answers that win are the ones strong test takers know.
          </p>
          <ul className="mt-6 grid gap-4">
            {STEPS.map(({ icon: Icon, title, body }) => (
              <li key={title} className="flex gap-3">
                <span className="grid size-10 shrink-0 place-items-center rounded-xl bg-white/10 text-[#7cc4ff]">
                  <Icon className="size-5" aria-hidden="true" />
                </span>
                <span>
                  <span className="block font-display text-lg font-bold">{title}</span>
                  <span className="block text-[#a9b6d3]">{body}</span>
                </span>
              </li>
            ))}
          </ul>
          <div className="mt-8 flex flex-wrap items-center gap-4">
            <a href="/actillion" className="btn btn-primary text-lg">
              Play Today's Climb <ArrowRight className="size-5" aria-hidden="true" />
            </a>
            <span className="text-sm text-[#a9b6d3]">Free. No account. New puzzle at midnight ET.</span>
          </div>
        </div>
        <a href="/actillion" className="group block" aria-label="Play Actillion">
          <img
            src="/og-actillion.png"
            alt="Actillion: name the right answer nobody else thinks of. 7 prompts, 25 seconds, free."
            width={1200}
            height={630}
            loading="lazy"
            className="w-full rounded-2xl border border-[#5aa9ff]/60 shadow-[0_0_40px_rgba(90,169,255,0.35)] transition group-hover:shadow-[0_0_60px_rgba(90,169,255,0.55)]"
          />
        </a>
      </div>
    </section>
  );
}
