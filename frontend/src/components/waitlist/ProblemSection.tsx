import { SectionHeading } from "../ui";

const sheet = (x: number, y: number, vars: string) => {
  const [dx, dy, r] = vars.split(" ");
  return (
    <g className="scrap" style={{ "--x": dx, "--y": dy, "--r": r } as React.CSSProperties}>
      <rect x={x} y={y} width="44" height="54" rx="6" fill="#fff" stroke="#3478F6" strokeWidth="2" />
      <path d={`M${x + 9} ${y + 15}h26M${x + 9} ${y + 27}h26M${x + 9} ${y + 39}h16`} stroke="#bfd4fc" strokeWidth="3" strokeLinecap="round" />
    </g>
  );
};

const problems = [
  {
    title: "Scattered resources",
    text: "Practice questions here. Lessons there. Study guides somewhere else. It's hard to build a consistent strategy when everything is disconnected.",
    art: (
      <>
        {sheet(26, 28, "-9px -7px -12deg")}
        {sheet(88, 18, "4px 10px 9deg")}
        {sheet(150, 34, "10px -5px 15deg")}
      </>
    ),
  },
  {
    title: "No clear direction",
    text: "Knowing what to study next can be just as hard as the material itself. Students need a structured path that helps them focus.",
    art: (
      <>
        <path className="wander" d="M20 80 C60 80 60 30 100 40 S150 90 120 66 S150 10 200 22" fill="none" stroke="#3478F6" strokeWidth="3" strokeLinecap="round" />
        <circle cx="20" cy="80" r="7" fill="#101C38" />
        <text x="194" y="52" fontSize="34" fontWeight="800" fill="#3478F6" className="font-display fog">?</text>
      </>
    ),
  },
  {
    title: "Progress is hard to see",
    text: "Hours of studying don't always mean progress. Students need to know what they've mastered and where they need more work.",
    art: (
      <>
        {[38, 56, 30, 64, 46].map((h, i) => (
          <rect key={i} className="fog" style={{ animationDelay: `${i * 0.35}s` }} x={32 + i * 36} y={90 - h} width="22" height={h} rx="6" fill="#bfd4fc" />
        ))}
        <path d="M20 91h200" stroke="#101C38" strokeWidth="2" strokeLinecap="round" />
      </>
    ),
  },
];

export function ProblemSection() {
  return (
    <section className="section" aria-labelledby="problem-title">
      <div className="wrap">
        <SectionHeading id="problem-title" title="Preparing for the ACT or SAT shouldn't feel like guessing." />
        <div className="mt-12 grid gap-10 md:grid-cols-3">
          {problems.map((p) => (
            <article key={p.title}>
              <div className="rounded-2xl bg-sky">
                <svg viewBox="0 0 240 110" className="h-32 w-full" aria-hidden="true">{p.art}</svg>
              </div>
              <h3 className="mt-5 text-2xl font-bold">{p.title}</h3>
              <p className="mt-2 leading-relaxed text-slate">{p.text}</p>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}
