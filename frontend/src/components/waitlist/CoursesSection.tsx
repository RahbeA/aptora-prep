import { SectionHeading, WaitlistLink } from "../ui";

// Section names follow the current digital SAT and the enhanced ACT.
const courses = [
  {
    test: "ACT",
    name: "ACT course",
    sections: [
      { name: "English", topics: "Grammar and punctuation, usage, organization, style" },
      { name: "Math", topics: "Algebra, functions, geometry, statistics and probability" },
      { name: "Reading", topics: "Key ideas, craft and structure, integrating information" },
      { name: "Science", note: "Optional section · after launch", topics: "Reading data, experiments, comparing viewpoints" },
      { name: "Writing", note: "Optional essay · after launch", topics: "Building and supporting an argument" },
    ],
  },
  {
    test: "SAT",
    name: "SAT course",
    sections: [
      { name: "Reading and Writing", topics: "Information and ideas, craft and structure, expression of ideas, standard English conventions" },
      { name: "Math", topics: "Algebra, advanced math, problem-solving and data analysis, geometry and trigonometry" },
    ],
  },
];

export function CoursesSection() {
  return (
    <section id="courses" className="section" aria-labelledby="courses-title">
      <div className="wrap">
        <SectionHeading id="courses-title" title="Two tests. A full course for each.">
          We're building Aptora around every section of the ACT and the SAT. Pick one test, or prepare for both.
        </SectionHeading>
        <div className="mt-12 grid items-start gap-6 lg:grid-cols-[1.15fr_.85fr]">
          {courses.map((c) => (
            <article key={c.test} className="overflow-hidden rounded-3xl border border-line">
              <header className={`flex items-end justify-between gap-3 px-6 py-5 text-white ${c.test === "ACT" ? "bg-blue-deep" : "bg-navy"}`}>
                <h3 className="font-extrabold">
                  <span className="sr-only">{c.name}</span>
                  <span aria-hidden="true" className="text-6xl leading-none tracking-tight">{c.test}</span>
                </h3>
                <p className="font-display font-semibold">Course in development</p>
              </header>
              <ul className="divide-y divide-line px-6">
                {c.sections.map((s) => (
                  <li key={s.name} className="py-4">
                    <p className="flex flex-wrap items-center gap-2 font-display text-lg font-semibold">
                      {s.name}
                      {s.note && <span className="rounded-md bg-sky px-2 py-0.5 font-sans text-xs font-medium text-blue-deep">{s.note}</span>}
                    </p>
                    <p className="mt-1 text-sm leading-relaxed text-slate">{s.topics}</p>
                  </li>
                ))}
              </ul>
            </article>
          ))}
        </div>
        <div className="mt-8 flex flex-col items-start gap-3 sm:flex-row sm:items-center sm:gap-5">
          <WaitlistLink location="courses">Join the Waitlist</WaitlistLink>
          <p className="text-slate">Full-length ACT practice tests are planned for launch.</p>
        </div>
      </div>
    </section>
  );
}
