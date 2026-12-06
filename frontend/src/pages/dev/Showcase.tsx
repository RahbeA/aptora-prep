import { WifiOff } from "lucide-react";
import { useState, type ReactNode } from "react";
import { Link } from "react-router";
import { Ace } from "../../components/Ace";
import { SectionTabs } from "../../components/app/SectionTabs";
import { AnswerChoice, FilterChips, FlagButton, Segmented, StatTile, Switch, Timer, Tip } from "../../components/ds/controls";
import { AceBubble, CardSkeleton, Dialog, EmptyState, ErrorState, LockedCard, ToastView, UpgradePrompt, useToast } from "../../components/ds/feedback";
import { DifficultyMeter, MasteryMeter, ProgressBar } from "../../components/ds/meters";
import { paths } from "../../routes";

/**
 * Internal reference pages (not linked from the site, not indexed): every shared component,
 * rendered from the real code. Use them to check a change everywhere at once.
 */

function Frame({ title, sub, children }: { title: string; sub: string; children: ReactNode }) {
  return (
    <div className="min-h-svh bg-canvas">
      <meta name="robots" content="noindex" />
      <div className="mx-auto flex max-w-[1240px] flex-col gap-10 px-[clamp(16px,4vw,48px)] pb-24 pt-10">
        <div>
          <div className="flex gap-4 text-[13px] font-semibold text-blue-deep">
            <Link to={paths.designSystem}>Design system</Link>
            <Link to={paths.states}>States</Link>
            <Link to={paths.home}>Site</Link>
          </div>
          <h1 className="mt-2 text-[44px] font-extrabold tracking-[-0.03em]">{title}</h1>
          <p className="mt-2 max-w-[680px] leading-relaxed text-slate">{sub}</p>
        </div>
        {children}
      </div>
    </div>
  );
}

function Panel({ title, children, className = "" }: { title: string; children: ReactNode; className?: string }) {
  return (
    <section className={`flex min-w-0 flex-col gap-3.5 rounded-[18px] border border-line bg-white p-6 ${className}`}>
      <h2 className="text-[22px] font-extrabold">{title}</h2>
      {children}
    </section>
  );
}

const COLORS = [
  ["Blue", "#3478f6", "Brand, in-progress, charts", "blue"], ["Blue deep", "#2563eb", "Primary buttons, links", "blue-deep"],
  ["Blue press", "#1b46a8", "Button bottom edge", "press"], ["Sky", "#f0f6ff", "Selected, tinted panels", "sky"],
  ["Navy", "#101c38", "Ink, mastered, focus panels", "navy"], ["Slate", "#64748b", "Secondary text", "slate"],
  ["Line", "#e2e8f0", "Borders, empty meters", "line"], ["Canvas", "#f8fafc", "App background", "canvas"],
  ["Correct", "#16a34a", "Correct answers only", "correct"], ["Incorrect", "#dc2626", "Errors, wrong answers", "incorrect"],
  ["Streak", "#f59e0b", "Streaks, challenges", "streak"], ["Medium", "#d97706", "Medium difficulty", "amber-600"],
];

export function DesignSystem() {
  const [exam, setExam] = useState<"sat" | "act">("sat");
  const [chip, setChip] = useState("all");
  const [on, setOn] = useState(true);
  const [flag, setFlag] = useState(true);
  return (
    <Frame title="Aptora design system" sub="Aptora blue, navy ink, Gabarito for display, Inter for text, and the answer-sheet dot grid. Everything below is the live React component; Tailwind token names are shown under each color.">
      <section className="flex flex-col gap-3.5">
        <h2 className="text-[22px] font-extrabold">Color</h2>
        <div className="grid grid-cols-[repeat(auto-fill,minmax(150px,1fr))] gap-2.5">
          {COLORS.map(([n, hex, use, token]) => (
            <div key={n} className="overflow-hidden rounded-[14px] border border-line bg-white">
              <div className="h-[72px]" style={{ background: hex }} />
              <div className="px-3 py-2.5">
                <p className="text-[13px] font-bold">{n}</p>
                <p className="mt-0.5 font-mono text-xs text-slate">{hex} · {token}</p>
                <p className="mt-1 text-[11px] text-slate-400">{use}</p>
              </div>
            </div>
          ))}
        </div>
      </section>

      <div className="flex flex-wrap gap-6">
        <Panel title="Type" className="flex-[1_1_480px]">
          <p className="font-display text-[56px] font-extrabold leading-none tracking-[-0.03em]">Display 56</p>
          <p className="font-display text-[34px] font-extrabold tracking-[-0.025em]">Page title 34</p>
          <p className="font-display text-lg font-extrabold">Card heading 18</p>
          <p className="leading-[1.65]">Body 16 Inter. Lessons use 18px with 1.75 line height for long reading.</p>
          <p className="text-[11px] font-bold tracking-[0.07em] text-slate-400">EYEBROW 11 / 0.07EM</p>
          <p className="font-passage text-lg leading-[1.8] text-slate-800">Reading passages use a serif (font-passage), like printed test booklets.</p>
        </Panel>
        <Panel title="Buttons" className="flex-[1_1_380px]">
          <div className="flex flex-wrap items-center gap-2.5">
            <button type="button" className="btn btn-primary">Primary</button>
            <button type="button" className="btn btn-secondary">Secondary</button>
            <button type="button" className="btn btn-dark">Dark</button>
            <button type="button" className="btn btn-danger">Destructive</button>
            <button type="button" className="btn btn-primary" disabled>Disabled</button>
            <button type="button" className="btn btn-primary btn-sm">Small</button>
          </div>
          <p className="text-[13px] leading-normal text-slate">Classes: <code>btn</code> + <code>btn-primary | btn-secondary | btn-dark | btn-danger</code>, optional <code>btn-sm</code>. Busy buttons set <code>aria-busy</code> and stay blue.</p>
          <h3 className="mt-1.5 text-base font-bold">Chips, segmented, switch</h3>
          <div className="flex flex-wrap items-center gap-2">
            <FilterChips label="Filter" value={chip} onChange={setChip} options={[{ value: "all", label: "All" }, { value: "math", label: "Math" }, { value: "rw", label: "Reading" }]} />
            <Segmented label="Exam" value={exam} onChange={setExam} options={[{ value: "sat", label: "SAT" }, { value: "act", label: "ACT" }]} />
            <Switch label="Example switch" checked={on} onChange={setOn} />
          </div>
          <h3 className="mt-1.5 text-base font-bold">Section tabs</h3>
          <SectionTabs group="practice" badges={{ review: 9, flashcards: 24 }} />
        </Panel>
      </div>

      <div className="flex flex-wrap gap-6">
        <Panel title="Mastery indicator" className="flex-[1_1_360px]">
          <p className="text-[13px] text-slate">Three segments. Blue while learning, navy once mastered.</p>
          {([0, 1, 2, 3] as const).map((l) => <MasteryMeter key={l} level={l} size="md" showLabel />)}
          <h3 className="mt-1.5 text-base font-bold">Difficulty</h3>
          <div className="flex gap-[18px]"><DifficultyMeter level="easy" /><DifficultyMeter level="medium" /><DifficultyMeter level="hard" /></div>
          <h3 className="mt-1.5 text-base font-bold">Progress bar</h3>
          <ProgressBar mastered={30} inProgress={16} label="SAT Math" />
          <div className="grid grid-cols-2 gap-2.5"><StatTile label="Study time" value="4h 03m" delta="+22% vs last week" tone="up" /><StatTile label="Skills mastered" value="+3" delta="31 total" /></div>
        </Panel>
        <Panel title="Answer choices" className="flex-[1_1_360px]">
          <AnswerChoice letter="A">Default</AnswerChoice>
          <AnswerChoice letter="B" state="selected">Selected</AnswerChoice>
          <AnswerChoice letter="C" state="correct">Correct</AnswerChoice>
          <AnswerChoice letter="D" state="incorrect">Incorrect</AnswerChoice>
          <h3 className="mt-1.5 text-base font-bold">Timer and flag</h3>
          <div className="flex items-center gap-3"><Timer seconds={252} /><Timer seconds={108} /><FlagButton flagged={flag} onChange={setFlag} /></div>
        </Panel>
        <Panel title="Inputs and menus" className="flex-[1_1_360px]">
          <label className="flex flex-col gap-1.5 text-[13px] font-semibold">Text input<input className="input" placeholder="you@example.com" /></label>
          <label className="flex flex-col gap-1.5 text-[13px] font-semibold">Select<select className="input"><option>March 13, 2027</option></select></label>
          <div className="flex flex-col gap-0.5 rounded-xl border border-line p-1.5 text-sm shadow-[0_16px_30px_-16px_rgba(16,28,56,0.35)]" role="menu" aria-label="Example menu">
            <span role="menuitem" className="rounded-lg bg-sky px-2.5 py-2 font-semibold text-blue-deep">Dropdown item, active</span>
            <span role="menuitem" className="px-2.5 py-2">Dropdown item</span>
            <span role="menuitem" className="px-2.5 py-2 text-red-600">Destructive item</span>
          </div>
          <div><Tip>Tooltip: 18 of 30 min</Tip></div>
        </Panel>
      </div>

      <section className="flex flex-col gap-3.5">
        <h2 className="text-[22px] font-extrabold">Surfaces and patterns</h2>
        <div className="grid grid-cols-[repeat(auto-fill,minmax(260px,1fr))] gap-3.5 text-sm leading-normal">
          <div className="rounded-2xl border border-line bg-white p-[18px]"><strong>Card</strong><br />White, 1px line border, 16px radius. No shadow inside the app.</div>
          <div className="card p-[18px]"><strong>Marketing card</strong><br />Same card with the site's soft blue shadow (<code>card</code>).</div>
          <div className="sheet-dark rounded-2xl bg-navy p-[18px] text-white"><strong>Focus panel</strong><br />Navy with the dot grid. One per screen, for "what to do next."</div>
          <div className="rounded-2xl border-2 border-blue-deep bg-white p-[18px]"><strong>Current</strong><br />2px blue border marks "you are here."</div>
          <div className="rounded-2xl border-[1.5px] border-dashed border-slate-400 bg-white p-[18px]"><strong>Not started / pending</strong><br />Dashed border for empty, not-started and pending invites.</div>
          <div className="rounded-2xl bg-sky p-[18px]"><AceBubble>Ace is animated everywhere.</AceBubble></div>
        </div>
      </section>

      <Panel title="Component map">
        <div className="grid grid-cols-[repeat(auto-fill,minmax(250px,1fr))] gap-2 font-mono text-[13px] text-slate-700">
          {[
            "SiteNav · SiteFooter · PublicPage", "AppShell role · PageHeader", "AppNav (in AppShell)", "SectionTabs group badges",
            "MasteryMeter level", "DifficultyMeter level", "ProgressBar mastered inProgress", "AnswerChoice state", "Timer seconds hidden",
            "FlagButton", "StatTile label value delta", "Segmented · FilterChips · Switch", "Dialog open title actions", "useToast().show()",
            "EmptyState · ErrorState", "Skeleton · CardSkeleton", "OfflineBanner · useOnline", "LockedCard · UpgradePrompt",
            "AceBubble · Ace", "FaqList items", "lucide-react icons",
          ].map((c) => <span key={c}>{c}</span>)}
        </div>
      </Panel>
    </Frame>
  );
}

function Card({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="flex flex-col gap-3 rounded-2xl border border-line bg-white p-5">
      <span className="text-[11px] font-bold tracking-[0.07em] text-slate-400">{label}</span>
      {children}
    </div>
  );
}

export function States() {
  const [dialog, setDialog] = useState(false);
  const toast = useToast();
  return (
    <Frame title="System pages and states" sub="The real 404 and maintenance pages, plus the in-app states every page reuses.">
      <div className="flex flex-wrap gap-5">
        <div className="flex flex-[1_1_420px] flex-col gap-2 rounded-[20px] border border-line bg-white p-5">
          <p className="font-mono text-xs text-slate">/404</p>
          <p className="text-sm">Any unknown URL. <Link to="/this-page-does-not-exist" className="font-semibold text-blue-deep">Open it</Link></p>
        </div>
        <div className="flex flex-[1_1_420px] flex-col gap-2 rounded-[20px] bg-navy p-5 text-white">
          <p className="font-mono text-xs text-slate-400">/maintenance</p>
          <p className="text-sm">Every page shows this while <code>MAINTENANCE_MODE=1</code>. <Link to={paths.maintenance} className="font-semibold text-blue-300">Preview it</Link></p>
        </div>
      </div>
      <div className="grid grid-cols-[repeat(auto-fill,minmax(min(100%,340px),1fr))] gap-4">
        <Card label="EMPTY"><EmptyState title="No mistakes to review" body="Missed questions show up here." action={<Link to={paths.practice} className="text-blue-deep">Practice a few questions</Link>} /></Card>
        <Card label="LOADING SKELETON"><CardSkeleton /></Card>
        <Card label="ERROR"><ErrorState title="Couldn't load your progress" onRetry={() => toast.show({ text: "Retrying…", tone: "dark" })} /></Card>
        <Card label="OFFLINE">
          <div className="flex items-center gap-2.5 rounded-xl bg-navy px-3.5 py-3 text-sm text-white"><WifiOff className="size-[18px]" aria-hidden="true" /><span>You're offline. Answers will sync when you reconnect.</span></div>
          <p className="text-[13px] leading-normal text-slate">Appears automatically at the top of app pages when the connection drops (OfflineBanner).</p>
        </Card>
        <Card label="LOCKED CONTENT">
          <LockedCard title="Nonlinear systems" prereqs={[{ name: "Systems by elimination", status: "Done", done: true }, { name: "Nonlinear equations", status: "1 lesson left" }]} action={{ label: "Start that lesson", to: paths.courses }} />
        </Card>
        <Card label="UPGRADE PROMPT">
          <UpgradePrompt title="You've used today's 20 free questions" body="Premium unlocks unlimited practice, every course and the Ace tutor." cta="Start 7-day trial" to={paths.pricing} note="Resets in 6h" />
        </Card>
        <Card label="CONFIRMATION DIALOG">
          <button type="button" className="btn btn-secondary btn-sm self-start" onClick={() => setDialog(true)}>Open dialog</button>
          <Dialog
            open={dialog}
            onClose={() => setDialog(false)}
            title="Leave this practice session?"
            actions={<><button type="button" className="btn btn-secondary btn-sm" onClick={() => setDialog(false)}>Stay</button><button type="button" className="btn btn-primary btn-sm" onClick={() => setDialog(false)}>Leave</button></>}
          >
            You've answered 4 of 10. Your answers so far are saved.
          </Dialog>
        </Card>
        <Card label="SUCCESS TOASTS">
          <ToastView toast={{ text: "Changes saved", tone: "dark" }} />
          <ToastView toast={{ text: <><strong>Skill mastered:</strong> Boundaries</>, tone: "ace", action: { label: "View", to: paths.achievements } }} />
          <div className="flex gap-2">
            <button type="button" className="btn btn-secondary btn-sm" onClick={() => toast.show({ text: "Changes saved", tone: "dark" })}>Show toast</button>
            <button type="button" className="btn btn-secondary btn-sm" onClick={() => toast.show({ text: <><strong>Skill mastered:</strong> Boundaries</>, tone: "ace", action: { label: "View", to: paths.achievements } })}>Show Ace toast</button>
          </div>
        </Card>
        <Card label="FORM VALIDATION">
          <label className="flex flex-col gap-1.5 text-[13px] font-semibold">Email<input className="input" defaultValue="jordan@" aria-invalid="true" /><span className="font-medium text-red-600">Enter a valid email address</span></label>
          <label className="flex flex-col gap-1.5 text-[13px] font-semibold">Target score<input className="input input-valid" defaultValue="1450" /><span className="font-medium text-green-600">Looks good</span></label>
          <label className="flex flex-col gap-1.5 text-[13px] font-semibold text-slate-400">Disabled<input className="input" defaultValue="SAT" disabled /></label>
        </Card>
        <Card label="ACE">
          <div className="flex gap-3"><Ace mood="proud" className="size-16" /><Ace mood="sad" className="size-16" /><Ace mood="thinking" className="size-16" /></div>
        </Card>
      </div>
    </Frame>
  );
}
