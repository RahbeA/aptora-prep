import { BarChart3, BookOpen, CheckCircle2, LayoutDashboard, PencilLine, Settings } from "lucide-react";
import { useState, type KeyboardEvent } from "react";
import { Ace } from "../Ace";
import { algebraQuestion, grammarQuestion, SampleQuestion } from "./SampleQuestion";
import { Bar, SectionHeading } from "../ui";

const tabs = [
  { name: "Overview", icon: LayoutDashboard },
  { name: "My Courses", icon: BookOpen },
  { name: "Practice", icon: PencilLine },
  { name: "Progress", icon: BarChart3 },
  { name: "Settings", icon: Settings },
] as const;
type Tab = (typeof tabs)[number]["name"];
type Test = "ACT" | "SAT";

// SAT lessons come after launch, so the SAT view shows practice and the diagnostic, never a lesson.
const data = {
  ACT: {
    course: "ACT Mathematics", done: 42, current: "Continue learning", lesson: "Functions: reading a graph", nextLabel: "Recommended next lesson", next: "Geometry: similar triangles",
    activity: ["Finished a 10-question practice set", "Completed a lesson", "Reviewed 3 missed questions"], tip: "One lesson today keeps your plan on track.",
    topics: [["Algebra", 82], ["Functions", 55], ["Geometry", 30], ["Statistics", 12]],
  },
  SAT: {
    course: "SAT Reading and Writing", done: 35, current: "Continue practicing", lesson: "Punctuation: commas and clauses", nextLabel: "Recommended next practice", next: "Craft and structure: words in context",
    activity: ["Finished a 10-question practice set", "Took the SAT diagnostic", "Reviewed 3 missed questions"], tip: "One practice set today keeps your plan on track.",
    topics: [["Grammar and Punctuation", 74], ["Information and Ideas", 48], ["Craft and Structure", 26], ["Expression of Ideas", 10]],
  },
} as const;

function Topics({ test }: { test: Test }) {
  return (
    <ul className="space-y-3">
      {data[test].topics.map(([n, v]) => (
        <li key={n}>
          <div className="mb-1 flex justify-between gap-2 text-sm">
            <span>{n}</span>
            <span className="text-xs font-semibold text-slate">{v}%</span>
          </div>
          <Bar value={v} />
        </li>
      ))}
    </ul>
  );
}

function Panel({ tab, test }: { tab: Tab; test: Test }) {
  const d = data[test];
  const box = "rounded-xl border border-line bg-white p-4";
  if (tab === "Practice")
    return (
      <div className={`${box} max-w-xl`}>
        <SampleQuestion key={test} q={test === "ACT" ? grammarQuestion : algebraQuestion} />
      </div>
    );
  if (tab === "My Courses")
    return (
      <div className="grid gap-3 sm:grid-cols-2">
        {(["ACT Mathematics", "ACT English", "SAT Math", "SAT Reading and Writing"] as const)
          .filter((n) => n.startsWith(test))
          .map((n, i) => (
            <div key={n} className={box}>
              <p className="font-display font-semibold">{n}</p>
              <p className="mb-3 mt-1 text-sm text-slate">{i ? "Not started" : "In progress"}</p>
              <Bar value={i ? 0 : d.done} />
            </div>
          ))}
      </div>
    );
  if (tab === "Progress")
    return (
      <div className="grid gap-3 md:grid-cols-2">
        <div className={box}>
          <p className="mb-3 font-display font-semibold">Topic completion</p>
          <Topics test={test} />
        </div>
        <div className={box}>
          <p className="font-display font-semibold">Questions practiced this week</p>
          <div className="mt-4 flex h-32 items-end gap-2" role="img" aria-label="Sample bar chart of questions practiced each day">
            {[35, 60, 20, 80, 55, 95, 40].map((h, i) => (
              <div key={i} className="flex h-full flex-1 flex-col items-center justify-end gap-1">
                <div className="pop w-full rounded-md bg-blue" style={{ height: `${h}%` }} />
                <span className="text-xs text-slate">{"MTWTFSS"[i]}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  if (tab === "Settings")
    return (
      <dl className={`${box} max-w-md divide-y divide-line text-sm`}>
        {[["Test", test], ["Study days", "Mon, Wed, Sat"], ["Session length", "30 minutes"], ["Parent access", "Invite a parent"]].map(([k, v]) => (
          <div key={k} className="flex justify-between py-3">
            <dt className="text-slate">{k}</dt>
            <dd className="font-medium">{v}</dd>
          </div>
        ))}
      </dl>
    );
  return (
    <div className="grid gap-3 md:grid-cols-[1.3fr_1fr]">
      <div className="space-y-3">
        <div className="rounded-xl bg-blue-deep p-5 text-white">
          <p className="text-sm text-blue-100">{d.current}</p>
          <p className="mt-1 font-display text-xl font-bold">{d.lesson}</p>
          <div className="mt-4 h-2 rounded-full bg-white/25">
            <div className="h-full rounded-full bg-white" style={{ width: `${d.done}%` }} />
          </div>
          <p className="mt-2 text-sm">{d.course}: {d.done}% complete</p>
        </div>
        <div className={box}>
          <p className="text-sm text-slate">{d.nextLabel}</p>
          <p className="mt-1 font-display font-semibold">{d.next}</p>
        </div>
        <div className={box}>
          <p className="font-display font-semibold">Recent activity</p>
          <ul className="mt-2 space-y-2 text-sm">
            {d.activity.map((a) => (
              <li key={a} className="flex items-center gap-2">
                <CheckCircle2 className="size-4 shrink-0 text-green-600" aria-hidden="true" />
                {a}
              </li>
            ))}
          </ul>
        </div>
      </div>
      <div className={box}>
        <p className="mb-3 font-display font-semibold">Learning progress</p>
        <Topics test={test} />
        <div className="mt-4 flex items-center gap-2 rounded-xl bg-sky p-2">
          <Ace className="w-14 shrink-0" />
          <p className="text-sm">{d.tip}</p>
        </div>
      </div>
    </div>
  );
}

export function ProductPreview() {
  const [tab, setTab] = useState<Tab>("Overview");
  const [test, setTest] = useState<Test>("ACT");

  const onKey = (e: KeyboardEvent, i: number) => {
    const step = ["ArrowRight", "ArrowDown"].includes(e.key) ? 1 : ["ArrowLeft", "ArrowUp"].includes(e.key) ? -1 : 0;
    if (!step) return;
    e.preventDefault();
    const next = (i + step + tabs.length) % tabs.length;
    setTab(tabs[next].name);
    document.getElementById(`tab-${next}`)?.focus();
  };

  return (
    <section id="preview" className="section bg-sky" aria-labelledby="preview-title">
      <div className="wrap">
        <SectionHeading id="preview-title" center title="Everything you need. Organized in one place.">
          Click around an early concept of the student dashboard. The final product may look different.
        </SectionHeading>
        <div className="card mt-10 overflow-hidden md:grid md:grid-cols-[12rem_1fr]">
          <div role="tablist" aria-label="Dashboard preview" className="flex gap-1 overflow-x-auto border-b border-line p-2 md:flex-col md:border-b-0 md:border-r md:p-3">
            {tabs.map((t, i) => (
              <button
                key={t.name}
                id={`tab-${i}`}
                role="tab"
                type="button"
                aria-selected={tab === t.name}
                aria-controls="preview-panel"
                tabIndex={tab === t.name ? 0 : -1}
                onClick={() => setTab(t.name)}
                onKeyDown={(e) => onKey(e, i)}
                className={`flex shrink-0 cursor-pointer items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium transition ${tab === t.name ? "bg-sky text-blue-deep" : "text-slate hover:text-navy"}`}
              >
                <t.icon className="size-4" aria-hidden="true" />
                {t.name}
              </button>
            ))}
          </div>
          <div className="min-w-0 bg-slate-50 p-4 sm:p-6">
            <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
              <p className="font-display text-xl font-bold">{tab === "Overview" ? "Welcome back, Jordan" : tab}</p>
              <div className="flex rounded-lg border border-line bg-white p-1" role="group" aria-label="Choose a test">
                {(["ACT", "SAT"] as const).map((t) => (
                  <button key={t} type="button" aria-pressed={test === t} onClick={() => setTest(t)} className={`cursor-pointer rounded-md px-4 py-1 text-sm font-bold ${test === t ? "bg-navy text-white" : "text-slate"}`}>
                    {t}
                  </button>
                ))}
              </div>
            </div>
            <div id="preview-panel" role="tabpanel" aria-label={tab} key={tab + test} className="pop min-h-[26rem]">
              <Panel tab={tab} test={test} />
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
