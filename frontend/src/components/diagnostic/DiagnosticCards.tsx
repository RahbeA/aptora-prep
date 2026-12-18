import { ArrowRight, BookOpen, Calculator, Clock, FlaskConical, ListChecks, Scale, SpellCheck, type LucideIcon } from "lucide-react";
import type { CSSProperties } from "react";
import { diagnostics } from "../../diagnostics";
import { paths } from "../../routes";
import { Ace } from "../Ace";

export const subjectIcons: Record<string, LucideIcon> = {
  math: Calculator,
  english: SpellCheck,
  reading: BookOpen,
  science: FlaskConical,
};

/** Each subject's look: gradient, glow colour and the symbols floating in its header. */
const themes: Record<string, { from: string; to: string; glow: string; glyphs: string[] }> = {
  math: { from: "#2563eb", to: "#4f46e5", glow: "37 99 235", glyphs: ["x²", "÷", "π", "√", "=", "%"] },
  english: { from: "#7c3aed", to: "#db2777", glow: "168 85 247", glyphs: ["Aa", ";", "’", "¶", ",", "—"] },
  reading: { from: "#f59e0b", to: "#ea580c", glow: "245 158 11", glyphs: ["“", "”", "Aa", "¶", "?", "!"] },
  science: { from: "#059669", to: "#0891b2", glow: "16 185 129", glyphs: ["H₂O", "⚛", "°C", "Δ", "pH", "→"] },
};

// Where the glyphs float in the header: [left %, top %, size rem, rotation deg]
const SPOTS: [number, number, number, number][] = [
  [6, 14, 2.2, -12],
  [30, 58, 1.6, 8],
  [55, 8, 1.4, 16],
  [72, 52, 2.6, -6],
  [88, 12, 1.5, 12],
  [44, 70, 1.2, -18],
];

/** One card per diagnostic, plus the simulator. Used on the landing page and the /diagnostics hub. */
export function DiagnosticCards() {
  return (
    <ul className="grid gap-5 sm:grid-cols-2">
      <li className="sm:col-span-2">
        <SimulatorCard />
      </li>
      {diagnostics.map((d) => {
        const Icon = subjectIcons[d.slug] ?? BookOpen;
        const t = themes[d.slug] ?? themes.math;
        return (
          <li key={d.slug}>
            <a
              href={paths.diagnostic(d.slug)}
              className="dcard group flex h-full flex-col overflow-hidden rounded-3xl border border-line bg-white"
              style={{ "--glow": t.glow } as CSSProperties}
            >
              {/* Illustrated header */}
              <div className="relative h-36 overflow-hidden" style={{ background: `linear-gradient(135deg, ${t.from}, ${t.to})` }}>
                <div aria-hidden="true" className="absolute inset-0 opacity-25 [background-image:radial-gradient(#fff_1.2px,transparent_1.2px)] [background-size:16px_16px]" />
                {t.glyphs.map((g, i) => {
                  const [x, y, size, rot] = SPOTS[i];
                  return (
                    <span
                      key={i}
                      aria-hidden="true"
                      className="dcard-glyph absolute font-display font-extrabold text-white/25"
                      style={{ left: `${x}%`, top: `${y}%`, fontSize: `${size}rem`, "--rot": `${rot}deg`, animationDelay: `${i * -0.7}s` } as CSSProperties}
                    >
                      {g}
                    </span>
                  );
                })}
                <span className="dcard-icon absolute bottom-4 left-5 grid size-14 place-items-center rounded-2xl border border-white/30 bg-white/20 text-white shadow-lg backdrop-blur-md">
                  <Icon className="size-7" aria-hidden="true" />
                </span>
                {d.versusAce ? (
                  <>
                    <span className="absolute right-4 top-4 rounded-full bg-white px-3 py-1 text-xs font-extrabold tracking-wide text-blue-deep shadow">
                      YOU VS ACE
                    </span>
                    <Ace mood="wave" className="dcard-ace absolute -bottom-4 right-3 w-24" label="Ace, ready to play" />
                  </>
                ) : (
                  <span className="absolute right-4 top-4 rounded-full border border-white/30 bg-white/15 px-3 py-1 text-xs font-bold text-white backdrop-blur">
                    {d.subject}
                  </span>
                )}
                <span aria-hidden="true" className="dcard-shine absolute inset-y-0 -left-1/2 w-1/3 bg-gradient-to-r from-transparent via-white/40 to-transparent" />
              </div>

              {/* Body */}
              <div className="flex flex-1 flex-col p-5 sm:p-6">
                <h3 className="text-2xl font-extrabold tracking-tight">{d.title}</h3>
                <p className="mt-1.5 flex-1 leading-relaxed text-slate">{d.tagline}</p>
                <div className="mt-5 flex items-center justify-between gap-3">
                  <span className="flex flex-wrap gap-2 text-xs font-semibold text-slate">
                    <span className="inline-flex items-center gap-1 rounded-full bg-slate-100 px-2.5 py-1">
                      <ListChecks className="size-3.5" aria-hidden="true" /> {d.questions.length} questions
                    </span>
                    <span className="inline-flex items-center gap-1 rounded-full bg-slate-100 px-2.5 py-1">
                      <Clock className="size-3.5" aria-hidden="true" /> {d.minutes} min
                    </span>
                  </span>
                  <span
                    className="dcard-go inline-flex shrink-0 items-center gap-1.5 rounded-full py-2 pl-4 pr-3 font-display text-sm font-bold text-white"
                    style={{ background: `linear-gradient(135deg, ${t.from}, ${t.to})` }}
                  >
                    {d.versusAce ? "Play" : "Start"} <ArrowRight className="size-4 transition group-hover:translate-x-1" aria-hidden="true" />
                  </span>
                </div>
              </div>
            </a>
          </li>
        );
      })}
    </ul>
  );
}

/** The wide simulator banner, with a little scale that keeps tipping. */
function SimulatorCard() {
  return (
    <a
      href={paths.balanceSim}
      className="dcard group relative flex flex-col gap-5 overflow-hidden rounded-3xl bg-navy p-6 text-white sm:flex-row sm:items-center sm:p-7"
      style={{ "--glow": "52 120 246" } as CSSProperties}
    >
      <div aria-hidden="true" className="absolute -right-24 -top-24 size-80 rounded-full bg-blue/30 blur-3xl" />
      <div aria-hidden="true" className="absolute -bottom-32 left-1/4 size-72 rounded-full bg-indigo-500/20 blur-3xl" />
      <div aria-hidden="true" className="absolute inset-0 opacity-10 [background-image:radial-gradient(#fff_1.2px,transparent_1.2px)] [background-size:18px_18px]" />

      <svg viewBox="0 0 160 110" className="relative h-24 w-36 shrink-0" aria-hidden="true">
        <path d="M76 20h8v74h22q6 0 6 8H48q0-8 6-8h22z" fill="#3478f6" />
        <g className="sim-beam">
          <rect x="18" y="16" width="124" height="7" rx="3.5" fill="#fff" />
          <circle cx="80" cy="19.5" r="7" fill="#3478f6" stroke="#fff" strokeWidth="3" />
          <path d="M28 22 14 58M28 22l14 36M132 22l-14 36M132 22l14 36" stroke="#93c5fd" strokeWidth="2" />
          <path d="M8 58h40q-4 10-20 10T8 58zM112 58h40q-4 10-20 10t-20-10z" fill="#cbd5e1" />
          <rect x="18" y="42" width="15" height="15" rx="4" fill="#2563eb" stroke="#fff" strokeWidth="2" />
          <text x="25.5" y="53.5" textAnchor="middle" fontSize="10" fontWeight="800" fill="#fff">x</text>
          <rect x="116" y="47" width="10" height="10" rx="3" fill="#fbbf24" />
          <rect x="127" y="47" width="10" height="10" rx="3" fill="#fbbf24" />
          <rect x="138" y="47" width="10" height="10" rx="3" fill="#fbbf24" />
        </g>
      </svg>

      <div className="relative flex-1">
        <div className="flex flex-wrap items-center gap-2">
          <span className="rounded-full bg-gradient-to-r from-blue to-indigo-500 px-3 py-1 text-xs font-extrabold tracking-wide">NEW · INTERACTIVE</span>
          <span className="inline-flex items-center gap-1 text-xs font-semibold text-blue-200">
            <Scale className="size-3.5" aria-hidden="true" /> From the Aptora course
          </span>
        </div>
        <h3 className="mt-2 text-3xl font-extrabold tracking-tight">The Balance Scale</h3>
        <p className="mt-1 max-w-lg leading-relaxed text-slate-300">Solve three equations by keeping the scale level. Tip it, and you'll see exactly why.</p>
      </div>

      <span className="relative inline-flex shrink-0 items-center gap-2 self-start rounded-full bg-white px-5 py-3 font-display font-bold text-navy shadow-lg transition group-hover:shadow-blue/40 sm:self-center">
        Try it <ArrowRight className="size-4 transition group-hover:translate-x-1" aria-hidden="true" />
      </span>
    </a>
  );
}
