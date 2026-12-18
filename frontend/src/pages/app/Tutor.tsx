import { ArrowLeft, ArrowUp, Brain, CalendarCheck, CircleHelp, CopyPlus, Eye, FileQuestion, Flame, GraduationCap, Lightbulb, ListOrdered, Lock, MessageCircle, PlugZap, Sparkles, Zap } from "lucide-react";
import { useEffect, useRef, useState, type FormEvent, type ReactNode } from "react";
import { Link, useNavigate, useParams } from "react-router";
import { Ace, AceEngine, type AceMood } from "../../components/Ace";
import { AppShell } from "../../components/app/AppShell";
import { CardSkeleton, ErrorState, useToast } from "../../components/ds/feedback";
import { useMinWidth, useTitle } from "../../components/learn/bits";
import { ApiError } from "../../lib/api";
import { useAuth } from "../../lib/auth";
import { useLoad } from "../../lib/courses";
import { tutorApi, type Conversation, type PQuestion, type TutorLobby } from "../../lib/practice";
import { paths } from "../../routes";
import NotFound from "../NotFound";
import { useStartSession } from "../../lib/practiceHooks";

const NOT_CONNECTED = "Ace's chat isn't connected yet. You can still go over a mistake with its saved explanation and try similar problems.";

export default function TutorPage() {
  const { id } = useParams();
  return (
    <AppShell role="student" bleed>
      <div className="flex min-h-svh flex-1 flex-col bg-navy bg-[radial-gradient(rgba(147,197,253,0.13)_1.5px,transparent_1.5px)] bg-size-[24px_24px] text-white max-[899px]:min-h-[calc(100svh-120px)]">
        {id ? <Chat key={id} id={id} /> : <Lobby />}
      </div>
    </AppShell>
  );
}

// ---------- Lobby ----------

function Lobby() {
  const { user } = useAuth();
  const { data, error, reload } = useLoad("tutor-lobby", tutorApi.lobby);
  const navigate = useNavigate();
  const toast = useToast();
  const { start: startPractice, busy } = useStartSession();
  const [draft, setDraft] = useState("");
  useTitle("Ask Ace");
  if (error) return <div className="p-10"><ErrorState title="Couldn't load Ask Ace" onRetry={reload} /></div>;
  if (!data) return <div className="mx-auto w-full max-w-[820px] p-10"><CardSkeleton /></div>;
  const d: TutorLobby = data;

  const open = async (kind: "mistake" | "concept" | "plan" | "free", extra: { text?: string; question?: number } = {}) => {
    try {
      const { id } = await tutorApi.start(kind, extra);
      if (kind === "free" && extra.text) {
        try {
          await tutorApi.send(id, extra.text);
        } catch {
          /* the chat page explains what happened */
        }
      }
      navigate(`${paths.tutor}/${id}`);
    } catch (e) {
      toast.show({ tone: "dark", text: e instanceof ApiError ? e.message : "Couldn't start a chat. Try again." });
    }
  };
  const submit = (e: FormEvent) => {
    e.preventDefault();
    const t = draft.trim();
    if (t && d.enabled) void open("free", { text: t });
  };

  const starters: { title: string; desc: string; Icon: typeof Zap; tint: string; go: () => void; off?: boolean }[] = [
    { title: "Explain a mistake", desc: d.missed ? `${d.missed} missed question${d.missed === 1 ? "" : "s"} to go over` : "No missed questions yet", Icon: CircleHelp, tint: "bg-red-600", go: () => open("mistake"), off: !d.missed },
    { title: "Teach me a concept", desc: d.weakest ? `Start with ${d.weakest}` : "Pick a skill to learn", Icon: GraduationCap, tint: "bg-blue-deep", go: () => open("concept"), off: !d.enabled },
    { title: "Quiz me", desc: "5 quick questions on weak skills", Icon: Zap, tint: "bg-[#ea8a0c]", go: () => startPractice({ mode: "quick" }) },
    { title: "Plan my week", desc: d.enabled ? "Ace builds a schedule" : "Needs Ace's chat", Icon: CalendarCheck, tint: "bg-green-600", go: () => open("plan"), off: !d.enabled },
  ];

  return (
    <div className="flex flex-1 justify-center px-[clamp(16px,4vw,48px)] pb-[120px] pt-10">
      <div className="flex w-full max-w-[820px] flex-col items-center gap-7">
        <div className="flex flex-col items-center gap-1.5 text-center">
          <Ace skin="student" mood="happy" name="tutor" intro="wave" className="size-[clamp(140px,22vh,200px)] shrink-0" />
          <h1 className="mt-1.5 text-[clamp(30px,4vw,44px)] font-extrabold tracking-[-0.025em]">Hey {user?.first_name}, what are we working on?</h1>
          <p className="text-base text-[#93c5fd]">I'll give you a hint first. You can always ask for the full answer.</p>
        </div>

        {!d.enabled && (
          <p className="flex w-full items-start gap-2.5 rounded-2xl border border-white/15 bg-white/8 p-4 text-sm leading-relaxed text-slate-200" role="status">
            <PlugZap className="mt-0.5 size-[18px] shrink-0 text-[#93c5fd]" aria-hidden="true" />{NOT_CONNECTED}
          </p>
        )}
        <form onSubmit={submit} className="flex w-full gap-2 rounded-[20px] bg-white p-2 shadow-[0_20px_50px_-20px_rgba(0,0,0,0.6)]">
          <input value={draft} onChange={(e) => setDraft(e.target.value)} disabled={!d.enabled} maxLength={2000} aria-label="Ask Ace"
            placeholder={d.enabled ? `Ask Ace anything about the ${d.exam_label}` : "Chat isn't connected yet"}
            className="h-[52px] min-w-0 flex-1 bg-transparent px-3.5 text-[17px] text-navy outline-none disabled:cursor-not-allowed disabled:text-slate-400" />
          <button type="submit" aria-label="Send" disabled={!d.enabled || !draft.trim()}
            className="grid size-[52px] cursor-pointer place-items-center rounded-[14px] bg-blue-deep text-white shadow-[0_3px_0_#1b46a8] disabled:cursor-not-allowed disabled:bg-slate-300 disabled:shadow-none">
            <ArrowUp className="size-[22px]" aria-hidden="true" />
          </button>
        </form>

        <div className="grid w-full grid-cols-[repeat(auto-fit,minmax(min(100%,180px),1fr))] gap-2.5">
          {starters.map((s) => (
            <button key={s.title} type="button" onClick={s.go} disabled={s.off || busy}
              className="flex cursor-pointer flex-col items-start gap-2.5 rounded-[18px] border border-white/14 bg-white/6 p-4 text-left text-white hover:bg-white/12 disabled:cursor-not-allowed disabled:opacity-50 disabled:hover:bg-white/6">
              <span className={`grid size-[38px] place-items-center rounded-xl text-white ${s.tint}`}><s.Icon className="size-[19px]" aria-hidden="true" /></span>
              <span className="font-display text-base font-bold">{s.title}</span>
              <span className="text-[13px] leading-snug text-slate-300">{s.desc}</span>
            </button>
          ))}
        </div>

        <div className="flex w-full flex-wrap gap-3">
          <button type="button" onClick={() => startPractice({ mode: "daily" })} disabled={busy}
            className="flex min-w-0 flex-[1_1_300px] cursor-pointer items-center gap-3.5 rounded-[20px] bg-blue-deep p-[18px] text-left text-white shadow-[0_5px_0_#1b46a8]">
            <span className="grid size-12 shrink-0 place-items-center rounded-[14px] bg-white/16"><Sparkles className="size-6" aria-hidden="true" /></span>
            <span className="flex min-w-0 flex-1 flex-col gap-0.5">
              <span className="text-xs font-bold tracking-[0.07em] text-blue-100">TODAY'S QUESTION FROM ACE · +15 XP</span>
              <span className="font-display text-[17px] font-bold leading-[1.3]">{d.daily.done ? "Done for today. See it again" : "One question, picked from your weak skills"}</span>
            </span>
            <span className="flex shrink-0 flex-col items-center">
              <span className="flex items-center gap-1 font-display text-xl font-extrabold"><Flame className="size-[18px]" aria-hidden="true" />{d.daily.streak}</span>
              <span className="text-[11px] text-blue-100">day run</span>
            </span>
          </button>
          <div className="flex min-w-0 flex-[1_1_260px] flex-col gap-2.5 rounded-[20px] border border-white/14 bg-white/4 p-[18px]">
            <span className="flex items-center gap-1.5 text-xs font-bold tracking-[0.07em] text-[#93c5fd]"><Brain className="size-3.5" aria-hidden="true" />WHAT ACE KNOWS</span>
            {d.facts.length ? (
              <div className="flex flex-wrap gap-1.5">{d.facts.map((f) => <span key={f} className="rounded-full bg-white/10 px-2.5 py-1.5 text-[13px] text-slate-200">{f}</span>)}</div>
            ) : (
              <span className="text-[13px] text-slate-300">Answer a few questions and this fills in.</span>
            )}
          </div>
        </div>

        {d.recent.length > 0 && (
          <div className="flex w-full flex-col gap-1.5">
            <span className="px-1 text-xs font-bold tracking-[0.07em] text-[#93c5fd]">RECENT</span>
            {d.recent.map((r) => (
              <Link key={r.id} to={`${paths.tutor}/${r.id}`} className="flex items-center gap-3 rounded-[14px] px-3.5 py-3 text-white hover:bg-white/6">
                <MessageCircle className="size-[17px] text-[#93c5fd]" aria-hidden="true" />
                <span className="min-w-0 flex-1 truncate text-sm font-semibold">{r.title}</span>
                <span className="text-xs text-slate-400">{new Date(r.updated).toLocaleDateString("en-US", { month: "short", day: "numeric" })}</span>
              </Link>
            ))}
          </div>
        )}
        <p className="flex items-center gap-1.5 text-xs text-slate-400"><Lock className="size-[13px]" aria-hidden="true" />Conversations with Ace are private. Parents can't see them.</p>
      </div>
    </div>
  );
}

// ---------- Chat ----------

const LINES: Record<string, string> = { thinking: "Thinking it through…", happy: "Nice work!", encouraging: "Close. Let's look again.", curious: "I'm listening." };

function Chat({ id }: { id: string }) {
  const { data, error, notFound, reload } = useLoad(`chat:${id}`, () => tutorApi.get(id));
  const [c, setC] = useState<Conversation | null>(null);
  const [draft, setDraft] = useState("");
  const [typing, setTyping] = useState(false);
  const [notice, setNotice] = useState("");
  const [mood, setMood] = useState<AceMood>("curious");
  const wide = useMinWidth(1100);
  const scroller = useRef<HTMLDivElement>(null);
  useEffect(() => setC(data), [data]);
  useEffect(() => {
    scroller.current?.scrollTo({ top: scroller.current.scrollHeight, behavior: "smooth" });
  }, [c?.messages.length, typing]);
  useTitle(c?.title);
  if (notFound) return <NotFound />;
  if (error) return <div className="p-10"><ErrorState title="Couldn't load this chat" onRetry={reload} /></div>;
  if (!c) return <div className="mx-auto w-full max-w-[820px] p-10"><CardSkeleton /></div>;

  const run = async (p: Promise<Conversation>) => {
    setTyping(true);
    setNotice("");
    setMood("thinking");
    AceEngine.emit("think", { target: "tutor" });
    try {
      const next = await p;
      setC(next);
      setMood("curious");
      AceEngine.emit("nod", { target: "tutor" });
    } catch (e) {
      setMood("curious");
      setNotice(e instanceof ApiError && e.status === 503 ? NOT_CONNECTED : e instanceof ApiError ? e.message : "Something went wrong. Try again.");
    } finally {
      setTyping(false);
    }
  };
  const send = (text: string, kind?: string) => {
    if (!text.trim() || typing) return;
    setDraft("");
    void run(tutorApi.send(c.id, text.trim(), kind));
  };
  const chips: { l: string; Icon: typeof Eye; go: () => void; off: boolean }[] = [
    { l: "Hint", Icon: Lightbulb, go: () => send("Can I get a hint?", "hint"), off: !c.enabled },
    { l: "Step by step", Icon: ListOrdered, go: () => send("Walk me through it step by step."), off: !c.enabled },
    { l: "Similar problem", Icon: CopyPlus, go: () => void run(tutorApi.action(c.id, "similar")), off: false },
    ...(c.context ? [{ l: "Show the answer", Icon: Eye, go: () => void run(tutorApi.action(c.id, "answer")), off: false }] : []),
  ];

  return (
    <div className="flex h-[calc(100svh-120px)] gap-6 px-[clamp(12px,3vw,32px)] py-5 min-[900px]:h-svh">
      {wide && (
        <aside className="flex flex-[0_0_260px] flex-col items-center gap-4 pt-5 text-center">
          <Link to={paths.tutor} className="flex items-center gap-1.5 self-start py-1.5 text-sm font-semibold text-[#93c5fd] hover:text-blue-100"><ArrowLeft className="size-4" aria-hidden="true" />All chats</Link>
          <Ace skin="student" mood={mood} name="tutor" intro="wave" className="size-[200px] shrink-0" />
          <span className="font-display text-lg font-bold">{LINES[mood] ?? LINES.curious}</span>
          <div className="mt-1.5 grid w-full grid-cols-2 gap-2">
            <div className="rounded-[14px] border border-white/12 bg-white/6 p-3"><p className="font-display text-[22px] font-extrabold">+{c.xp}</p><p className="text-xs text-[#93c5fd]">XP this chat</p></div>
            <div className="rounded-[14px] border border-white/12 bg-white/6 p-3"><p className="font-display text-[22px] font-extrabold">{c.hints}</p><p className="text-xs text-[#93c5fd]">hints used</p></div>
          </div>
        </aside>
      )}
      <section className="flex min-h-0 min-w-0 flex-1 flex-col overflow-hidden rounded-3xl bg-canvas text-navy shadow-[0_30px_60px_-30px_rgba(0,0,0,0.6)]">
        <header className="flex items-center gap-3 border-b border-line bg-white px-[18px] py-3">
          {!wide && (
            <>
              <Link to={paths.tutor} aria-label="All chats" className="grid size-9 place-items-center rounded-[10px] border border-line text-slate-600"><ArrowLeft className="size-4" aria-hidden="true" /></Link>
              <Ace skin="student" mood={mood} name="tutor" className="size-10 shrink-0" />
            </>
          )}
          <div className="min-w-0 flex-1">
            <p className="truncate font-display text-base font-bold">{c.title}</p>
            <p className="text-xs text-slate">{c.context ? "From your practice · hints first" : "Hints first, answers when you ask"}</p>
          </div>
        </header>
        <div ref={scroller} className="flex min-h-0 flex-1 flex-col gap-4 overflow-auto px-[clamp(14px,3vw,32px)] py-5" aria-live="polite">
          {c.context && (
            <div className="flex w-full max-w-[640px] items-start gap-3 self-center rounded-2xl border border-line bg-white p-3.5">
              <span className="grid size-[34px] shrink-0 place-items-center rounded-[10px] bg-sky text-blue-deep"><FileQuestion className="size-[18px]" aria-hidden="true" /></span>
              <div className="flex min-w-0 flex-1 flex-col gap-1">
                <span className="text-[11px] font-bold uppercase tracking-[0.06em] text-slate-400">From your practice · {c.context.tag}</span>
                <span className="whitespace-pre-line text-sm leading-normal">{c.context.text}</span>
                <span className="text-[13px] text-slate">
                  {c.context.yours && <>You chose <strong className="text-red-600">{c.context.yours}</strong> · </>}Correct: <strong className="text-green-600">{c.context.correct}</strong>
                </span>
              </div>
            </div>
          )}
          {c.messages.map((m) => (
            <Bubble key={m.id} ace={m.role === "assistant"}>
              {m.text && <span className="whitespace-pre-line">{m.text}</span>}
              {m.problem && <TryOne convo={c} q={m.problem} onXp={(xp) => setC((x) => (x ? { ...x, xp } : x))} onMood={setMood} />}
            </Bubble>
          ))}
          {typing && <Bubble ace><span className="text-sm text-slate-400">Ace is thinking…</span></Bubble>}
          {notice && <p className="flex w-full max-w-[720px] items-start gap-2 self-center rounded-xl bg-[#fffaf0] p-3 text-sm text-amber-800" role="status"><PlugZap className="mt-0.5 size-4 shrink-0" aria-hidden="true" />{notice}</p>}
        </div>
        <div className="flex flex-col gap-2.5 border-t border-line bg-white px-[clamp(14px,3vw,32px)] pb-4 pt-3">
          <div className="flex w-full max-w-[720px] flex-wrap gap-1.5 self-center">
            {chips.map((ch) => (
              <button key={ch.l} type="button" onClick={ch.go} disabled={ch.off || typing} title={ch.off ? "Needs Ace's chat" : undefined}
                className="flex cursor-pointer items-center gap-1.5 rounded-full border border-line bg-white px-3 py-[7px] text-[13px] font-semibold text-slate-600 hover:border-[#93c5fd] hover:text-blue-deep disabled:cursor-not-allowed disabled:opacity-45 disabled:hover:border-line disabled:hover:text-slate-600">
                <ch.Icon className="size-3.5" aria-hidden="true" />{ch.l}
              </button>
            ))}
          </div>
          <form onSubmit={(e) => (e.preventDefault(), send(draft))} className="flex w-full max-w-[720px] gap-2 self-center">
            <input value={draft} onChange={(e) => setDraft(e.target.value)} disabled={!c.enabled} maxLength={2000} aria-label="Reply to Ace"
              placeholder={c.enabled ? "Reply to Ace" : "Chat isn't connected yet"}
              className="input h-12 min-w-0 flex-1 rounded-[14px] text-[15px] disabled:cursor-not-allowed disabled:bg-slate-50" />
            <button type="submit" aria-label="Send" disabled={!c.enabled || !draft.trim() || typing}
              className="grid size-12 cursor-pointer place-items-center rounded-[14px] bg-blue-deep text-white shadow-[0_3px_0_#1b46a8] disabled:cursor-not-allowed disabled:bg-slate-300 disabled:shadow-none">
              <ArrowUp className="size-5" aria-hidden="true" />
            </button>
          </form>
        </div>
      </section>
    </div>
  );
}

function Bubble({ ace, children }: { ace: boolean; children: ReactNode }) {
  return (
    <div className={`flex w-full max-w-[720px] gap-2.5 self-center ${ace ? "justify-start" : "justify-end"}`}>
      {ace && <span className="mt-0.5 grid size-8 shrink-0 place-items-center rounded-full bg-[#eef4ff]"><img src="/ace-mascot.svg" alt="" width={26} height={26} className="size-[26px]" /></span>}
      <div className={`flex max-w-[560px] flex-col gap-2 px-[15px] py-3 text-[15px] leading-relaxed ${ace ? "rounded-[4px_16px_16px_16px] border border-line bg-white text-navy" : "rounded-[16px_16px_4px_16px] bg-blue-deep text-white"}`}>
        {children}
      </div>
    </div>
  );
}

function TryOne({ convo, q, onXp, onMood }: { convo: Conversation; q: PQuestion; onXp: (xp: number) => void; onMood: (m: AceMood) => void }) {
  const [pick, setPick] = useState<number | null>(null);
  const [text, setText] = useState("");
  const [result, setResult] = useState<{ correct: boolean; msg: string } | null>(null);
  const check = async (choice: number | null) => {
    setPick(choice);
    try {
      const r = await tutorApi.check(convo.id, q.id, choice, text);
      onXp(r.xp);
      onMood(r.correct ? "happy" : "encouraging");
      AceEngine.emit(r.correct ? "correct" : "incorrect", { target: "tutor" });
      setResult({ correct: r.correct, msg: r.correct ? `Correct. ${r.reveal.explanation}` : r.reveal.why || "Not quite. Try another one." });
    } catch {
      setResult({ correct: false, msg: "Couldn't check that. Try again." });
    }
  };
  return (
    <div className="flex flex-col gap-2 rounded-xl border border-line bg-canvas p-3">
      <span className="text-[11px] font-bold tracking-[0.06em] text-blue-deep">TRY ONE</span>
      {q.passage && <span className="font-passage text-[15px] leading-relaxed">{q.passage.replace(/\[\[|\]\]/g, "")}</span>}
      <span className="whitespace-pre-line text-sm">{q.prompt}</span>
      {q.spr ? (
        <form onSubmit={(e) => (e.preventDefault(), text.trim() && check(null))} className="flex gap-2">
          <input value={text} onChange={(e) => setText(e.target.value)} inputMode="decimal" aria-label="Your answer" className="input h-10 max-w-[160px]" />
          <button type="submit" className="btn btn-primary btn-sm">Check</button>
        </form>
      ) : (
        <div className="grid grid-cols-2 gap-1.5" role="group" aria-label="Choices">
          {q.choices.map((t, k) => {
            const on = pick === k && result;
            return (
              <button key={k} type="button" onClick={() => check(k)} disabled={!!result?.correct}
                className={`cursor-pointer rounded-[10px] border-[1.5px] px-2.5 py-[9px] text-left text-[13px] font-semibold text-navy ${on ? (result.correct ? "border-green-600 bg-green-50" : "border-red-400 bg-red-50") : "border-line bg-white hover:border-blue"}`}>
                {t}
              </button>
            );
          })}
        </div>
      )}
      {result && <span className={`text-[13px] font-semibold ${result.correct ? "text-green-600" : "text-red-600"}`}>{result.msg}</span>}
    </div>
  );
}
