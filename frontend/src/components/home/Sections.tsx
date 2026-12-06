import { ArrowRight, Award, Check, Crosshair, Flame, Lock, MessageCircle, Route, Trophy, Zap } from "lucide-react";
import { Link } from "react-router";
import { paths } from "../../routes";
import { Ace } from "../Ace";
import { Eyebrow, Pips } from "../ui";
import { TryQuestion } from "./TryQuestion";

const h2 = "font-display text-[clamp(32px,4vw,48px)] font-extrabold leading-[1.05] tracking-[-0.025em]";

export function HowItWorks() {
  const steps = [
    ["Diagnose", "A 30-minute diagnostic maps where you stand on every domain of the test you're taking."],
    ["Learn", "Short lessons with worked examples and checks along the way. You do something every few minutes."],
    ["Practice", "Questions written in the style of the real exam, with explanations for every answer choice."],
    ["Master", "A skill counts as mastered once you've answered it correctly across difficulty levels and over time."],
  ];
  return (
    <section id="how" className="wrap scroll-mt-16 py-24" aria-labelledby="how-title">
      <div className="flex flex-wrap items-end justify-between gap-6">
        <div className="max-w-[680px]">
          <Eyebrow>How Aptora works</Eyebrow>
          <h2 id="how-title" className={`mt-3 ${h2}`}>Four steps, repeated until every skill is yours.</h2>
        </div>
        <Ace onView="point" dir={-1} name="how" className="size-[130px] shrink-0" />
      </div>
      <ol className="mt-12 grid grid-cols-[repeat(auto-fit,minmax(230px,1fr))] border-t-2 border-navy">
        {steps.map(([title, body], i) => (
          <li key={title} className="flex flex-col gap-2.5 pr-6 pt-6">
            <span className="font-display text-sm font-bold text-blue">{String(i + 1).padStart(2, "0")}</span>
            <h3 className="text-[22px] font-bold">{title}</h3>
            <p className="text-[15px] leading-relaxed text-slate">{body}</p>
          </li>
        ))}
      </ol>
    </section>
  );
}

const exams = [
  {
    name: "SAT",
    to: paths.sat,
    meta: "Digital · 2 sections · 2 hr 14 min",
    groups: [
      ["Reading and Writing", ["Information and Ideas", "Craft and Structure", "Expression of Ideas", "Standard English Conventions"]],
      ["Math", ["Algebra", "Advanced Math", "Problem-Solving and Data Analysis", "Geometry and Trigonometry"]],
    ],
  },
  {
    name: "ACT",
    to: paths.act,
    meta: "English, Math, Reading, Science · Writing optional",
    groups: [
      ["English and Reading", ["Production of Writing", "Conventions of Standard English", "Key Ideas and Details", "Craft and Structure"]],
      ["Math and Science", ["Algebra and Functions", "Geometry and Statistics", "Interpretation of Data", "Scientific Investigation"]],
    ],
  },
] as const;

export function Exams() {
  return (
    <section className="bg-sky" aria-labelledby="exams-title">
      <div className="wrap flex flex-col gap-10 py-24">
        <div className="max-w-[680px]">
          <Eyebrow>Two exams, one system</Eyebrow>
          <h2 id="exams-title" className={`mt-3 ${h2}`}>Full courses for the SAT and the ACT.</h2>
          <p className="lead mt-4">Skills that both tests share, like linear equations or comma rules, carry your mastery across. Skills that differ are taught separately.</p>
        </div>
        <div className="flex flex-wrap gap-5">
          {exams.map((exam) => (
            <Link key={exam.name} to={exam.to} className="card group flex min-w-0 flex-[1_1_380px] flex-col gap-[18px] rounded-[18px]! p-7 transition hover:-translate-y-0.5 hover:border-blue">
              <span className="flex flex-wrap items-baseline justify-between gap-2">
                <span className="font-display text-[40px] font-extrabold tracking-[-0.02em]">{exam.name}</span>
                <span className="text-[13px] text-slate">{exam.meta}</span>
              </span>
              <span className="grid grid-cols-2 gap-4 text-sm leading-[1.7]">
                {exam.groups.map(([title, items]) => (
                  <span key={title}>
                    <span className="mb-1 block font-bold">{title}</span>
                    {items.map((item) => (
                      <span key={item} className="block text-slate">{item}</span>
                    ))}
                  </span>
                ))}
              </span>
              <span className="inline-flex items-center gap-1.5 text-[15px] font-semibold text-blue-deep">
                Explore {exam.name} prep
                <ArrowRight className="size-4 transition group-hover:translate-x-0.5" aria-hidden="true" />
              </span>
            </Link>
          ))}
        </div>
      </div>
    </section>
  );
}

const levels = [
  { name: "Familiar", filled: 1, color: "bg-blue", note: "Finished the lesson and passed its checks" },
  { name: "Proficient", filled: 2, color: "bg-blue", note: "80% correct on medium questions" },
  { name: "Mastered", filled: 3, color: "bg-navy", note: "Hard questions correct, again a week later" },
];

export function Mastery() {
  return (
    <section className="wrap flex flex-wrap items-center gap-14 py-24" aria-labelledby="mastery-title">
      <div className="flex min-w-0 flex-[1_1_420px] flex-col gap-[18px]">
        <Eyebrow>Mastery, not minutes</Eyebrow>
        <h2 id="mastery-title" className={h2}>Watching a video doesn't count. Getting it right does.</h2>
        <p className="lead">Each skill moves through three levels. You level up by answering questions you haven't seen before, at harder difficulties, days apart.</p>
        <ul className="mt-2 flex flex-col">
          {levels.map((l, i) => (
            <li key={l.name} className={`flex items-center gap-3.5 py-3 ${i < levels.length - 1 ? "border-b border-line" : ""}`}>
              <Pips filled={l.filled} color={l.color} size="md" />
              <span className="w-24 shrink-0 font-bold">{l.name}</span>
              <span className="text-sm text-slate">{l.note}</span>
            </li>
          ))}
        </ul>
      </div>
      <TryQuestion />
    </section>
  );
}

export function DailyPlan() {
  const features = [
    { Icon: Route, title: "Built around your test date", body: "Your plan paces the full course to finish two weeks before test day, leaving room for practice exams." },
    { Icon: Crosshair, title: "Weak skills come first", body: "Missed questions feed back into the plan. Skills you keep missing return as review, spaced out over days." },
    { Icon: MessageCircle, title: "Ace explains your mistakes", body: "Ask Ace, the AI tutor, why an answer was wrong. Ace walks you through it step by step and gives a hint before the answer." },
  ];
  return (
    <section className="sheet-dark bg-navy text-white" aria-labelledby="plan-title">
      <div className="wrap flex flex-col gap-11 py-24">
        <div className="flex flex-wrap items-end justify-between gap-6">
          <div className="max-w-[720px]">
            <Eyebrow light>Personalized every day</Eyebrow>
            <h2 id="plan-title" className={`mt-3 ${h2}`}>Open Aptora and your next 30 minutes are already planned.</h2>
          </div>
          <Ace mood="curious" onView="glance" dir={1} name="plan" className="size-[120px] shrink-0" />
        </div>
        <div className="grid grid-cols-[repeat(auto-fit,minmax(250px,1fr))] gap-5">
          {features.map(({ Icon, title, body }) => (
            <div key={title} className="flex flex-col gap-2.5 border-t border-white/20 pt-5">
              <Icon className="size-6" aria-hidden="true" />
              <h3 className="text-[21px] font-bold">{title}</h3>
              <p className="leading-relaxed text-slate-300">{body}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

export function Motivation() {
  return (
    <section className="wrap flex flex-col gap-10 py-24" aria-labelledby="motivation-title">
      <div className="flex flex-wrap items-end justify-between gap-6">
        <div className="max-w-[680px]">
          <Eyebrow>Keep showing up</Eyebrow>
          <h2 id="motivation-title" className={`mt-3 ${h2}`}>Streaks, games and progress you can see.</h2>
        </div>
        <Ace mood="happy" onView="cheer" dir={1} name="streak" className="size-[120px] shrink-0" />
      </div>
      <div className="grid grid-cols-[repeat(auto-fit,minmax(260px,1fr))] gap-4">
        <div className="flex flex-col gap-3 rounded-[18px] border border-line p-[22px]">
          <span className="flex items-center gap-2.5 text-[#ea8a0c]">
            <Flame className="size-[26px]" aria-hidden="true" />
            <span className="font-display text-[30px] font-extrabold text-navy">12 days</span>
          </span>
          <h3 className="text-[19px] font-bold">Daily streaks</h3>
          <p className="text-[15px] leading-relaxed text-slate">Hit your daily minutes to keep it going. Earn a freeze for busy days.</p>
        </div>
        <div className="flex flex-col gap-3 rounded-[18px] border border-line p-[22px]">
          <span className="flex flex-wrap gap-1.5">
            {["Comma Splice Sprint", "Slope Shot", "Transition Match"].map((g) => (
              <span key={g} className="rounded-lg bg-sky px-[9px] py-[5px] text-xs font-semibold text-blue-deep">{g}</span>
            ))}
          </span>
          <h3 className="text-[19px] font-bold">Mini-games tied to real skills</h3>
          <p className="text-[15px] leading-relaxed text-slate">Three-minute rounds of grammar, mental math and graph reading. Every round counts toward mastery.</p>
        </div>
        <div className="flex flex-col gap-3 rounded-[18px] border border-line p-[22px]">
          <span className="flex gap-2">
            {[
              { Icon: Award, bg: "bg-navy" },
              { Icon: Zap, bg: "bg-blue" },
              { Icon: Trophy, bg: "bg-amber-500" },
            ].map(({ Icon, bg }, i) => (
              <span key={i} className={`grid size-10 place-items-center rounded-xl text-white ${bg}`}>
                <Icon className="size-5" aria-hidden="true" />
              </span>
            ))}
          </span>
          <h3 className="text-[19px] font-bold">Achievements for real milestones</h3>
          <p className="text-[15px] leading-relaxed text-slate">Badges for mastering a domain, finishing a practice test, or a 30-day streak.</p>
        </div>
      </div>
    </section>
  );
}

export function ForParents() {
  const shared = ["Weekly study time", "Course and skill progress", "Practice test results", "Goals and streaks"];
  const kept = ["Ace tutor conversations", "Notes and bookmarks", "Individual answers", "Anything the student turns off"];
  return (
    <section id="parents" className="scroll-mt-16 bg-sky" aria-labelledby="parents-title">
      <div className="wrap flex flex-wrap items-center gap-14 py-24">
        <div className="flex min-w-0 flex-[1_1_420px] flex-col gap-4">
          <div className="flex items-center gap-3">
            <Ace onView="wave" dir={1} name="parents" className="size-16 shrink-0" />
            <Eyebrow>For parents</Eyebrow>
          </div>
          <h2 id="parents-title" className={h2}>See the progress without hovering over it.</h2>
          <p className="lead">Parents connect to a student's account only after the student accepts. You get a weekly summary of study time, progress and areas that need attention.</p>
          <Link to={`${paths.signup}?role=parent`} className="btn btn-secondary mt-2 self-start">Create a parent account</Link>
          <Link to={paths.parents} className="inline-flex items-center gap-1.5 self-start text-[15px] font-semibold text-blue-deep hover:text-[#1d54d0]">
            More for parents
            <ArrowRight className="size-4" aria-hidden="true" />
          </Link>
        </div>
        <div className="flex min-w-0 flex-[1_1_420px] flex-wrap gap-4">
          <div className="flex flex-[1_1_200px] flex-col gap-2.5 rounded-[18px] border border-line bg-white p-[22px]">
            <h3 className="text-[17px] font-bold">Parents can see</h3>
            <ul className="space-y-2.5">
              {shared.map((t) => (
                <li key={t} className="flex items-center gap-2 text-sm">
                  <Check className="size-4 shrink-0 text-green-600" aria-hidden="true" />
                  {t}
                </li>
              ))}
            </ul>
          </div>
          <div className="flex flex-[1_1_200px] flex-col gap-2.5 rounded-[18px] border border-line bg-white p-[22px]">
            <h3 className="text-[17px] font-bold">Stays private</h3>
            <ul className="space-y-2.5">
              {kept.map((t) => (
                <li key={t} className="flex items-center gap-2 text-sm text-slate">
                  <Lock className="size-4 shrink-0" aria-hidden="true" />
                  {t}
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    </section>
  );
}

// TODO before launch: replace with real quotes from pilot students (with permission).
const quotes = [
  ["I finally know why I keep missing transition questions. The skill map made it obvious.", "Maya, junior · SAT"],
  ["The daily plan means I don't spend 20 minutes deciding what to study.", "Andre, senior · ACT"],
  ["I get a short Sunday email and that's all I need. No nagging required.", "Priya's mom · Parent"],
];

export function Testimonials() {
  return (
    <section className="wrap flex flex-col gap-9 py-24" aria-labelledby="quotes-title">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <h2 id="quotes-title" className={`${h2} max-w-[620px]`}>From students in our early pilot.</h2>
        <span className="font-mono text-xs text-slate-400">Placeholder quotes · replace before launch</span>
      </div>
      <div className="grid grid-cols-[repeat(auto-fit,minmax(260px,1fr))] gap-4">
        {quotes.map(([quote, who]) => (
          <figure key={who} className="flex flex-col gap-[18px] rounded-[18px] border border-line p-6">
            <blockquote className="font-display text-xl font-medium leading-snug">"{quote}"</blockquote>
            <figcaption className="text-sm text-slate">{who}</figcaption>
          </figure>
        ))}
      </div>
    </section>
  );
}

export function FinalCTA() {
  return (
    <section className="px-6 pb-24">
      <div className="sheet-light mx-auto flex max-w-[1152px] flex-wrap items-center gap-8 rounded-3xl bg-blue-deep px-[clamp(24px,5vw,64px)] py-14 text-white">
        <div className="flex flex-[1_1_420px] flex-col gap-3.5">
          <h2 className={h2}>Find out where you stand in about 30 minutes.</h2>
          <p className="text-lg leading-relaxed text-blue-100">Take the free diagnostic and get a study plan built for your test date.</p>
          <div className="mt-2 flex flex-wrap gap-3">
            <Link to={paths.signup} className="btn min-h-[52px] bg-white px-6 text-[17px] font-bold text-navy shadow-[0_3px_0_#1b46a8] hover:bg-sky">
              Create a free account
            </Link>
            <Link to={paths.pricing} className="btn min-h-[52px] px-5 text-[17px] text-white hover:text-blue-100">See pricing</Link>
          </div>
        </div>
        <Ace
          mood="excited"
          onView="cheer"
          name="cta"
          className="size-[180px] shrink-0 brightness-105 drop-shadow-[0_10px_20px_rgba(16,28,56,0.3)]"
        />
      </div>
    </section>
  );
}
