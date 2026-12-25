import { ArrowRight, Clock, Lightbulb, RotateCcw } from "lucide-react";
import { useState } from "react";
import { Link, useNavigate } from "react-router";
import type { MasteryStep } from "../../../lib/courses";
import { FEATURE_TUTOR } from "../../../lib/features";
import { practiceApi } from "../../../lib/practice";
import { Ace } from "../../Ace";
import { field, inputCls } from "../../ops/ui";
import type { BlockDef } from "./types";
import { arr, s } from "./util";

function Player({ step: m, index, lesson }: { step: MasteryStep; index: number; lesson: { slug: string } }) {
  const nav = useNavigate();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const start = async () => {
    setBusy(true);
    setError("");
    try {
      const { id } = await practiceApi.start({ mode: "mastery", lesson: lesson.slug, step: index });
      nav(`/app/practice/session/${id}`);
    } catch {
      setError("Couldn't start the check. Try again.");
      setBusy(false);
    }
  };
  return (
    <div className="flex flex-col gap-3">
      <div className="flex flex-col items-start gap-4 rounded-2xl bg-navy p-5 text-white sm:flex-row sm:items-center sm:p-7">
        <Ace skin="student" mood="focused" track={false} interactive={false} className="size-20 shrink-0" />
        <div className="flex min-w-0 flex-col gap-2">
          <span className="text-[12px] font-bold uppercase tracking-[0.06em] text-[#93c5fd]">Mastery check</span>
          <h1 className="font-display text-[clamp(22px,2.6vw,28px)] font-extrabold leading-tight">{m.title}</h1>
          <p className="text-[15px] text-white/85">{m.count} questions, pass at {m.pass_pct}%. That's {m.need} right.</p>
          <p className="text-[14px] text-white/70">Covers {m.skill_names.join(", ")}.</p>
          <button type="button" onClick={() => void start()} disabled={busy}
            className="mt-1 flex min-h-12 cursor-pointer items-center gap-2 self-start rounded-xl bg-blue-deep px-5 text-[15px] font-bold text-white disabled:opacity-70 focus-visible:outline-[3px] focus-visible:outline-offset-2 focus-visible:outline-white">
            {busy ? "Starting…" : m.last ? "Try it again" : "Start check"}<ArrowRight className="size-4" aria-hidden="true" />
          </button>
          {error && <p role="alert" className="text-[14px] font-semibold text-red-200">{error}</p>}
        </div>
      </div>
      {m.last && (
        <p className="flex flex-wrap items-center gap-x-2 rounded-xl border border-line bg-white p-3.5 text-[15px]">
          <span>Last try: <strong>{m.last.passed ? "Passed" : "Not there yet"}</strong>, {m.last.right} of {m.last.total} right.</span>
          <Link to={`/app/practice/session/${m.last.session}`} className="inline-flex min-h-11 items-center font-semibold text-blue-deep underline underline-offset-2">See that result</Link>
        </p>
      )}
      <ul className="flex flex-col divide-y divide-line rounded-2xl border border-line bg-white px-4">
        <li className="flex min-h-12 items-center gap-3 text-[15px]"><Clock className="size-[18px] shrink-0 text-blue-deep" aria-hidden="true" />No timer and no clock on screen. Take the time you need.</li>
        <li className="flex min-h-12 items-center gap-3 text-[15px]"><Lightbulb className="size-[18px] shrink-0 text-blue-deep" aria-hidden="true" />{FEATURE_TUTOR ? "Hints and Ask Ace are off" : "Hints are off"}, and answers show at the end, so the result means something.</li>
        <li className="flex min-h-12 items-center gap-3 text-[15px]"><RotateCcw className="size-[18px] shrink-0 text-blue-deep" aria-hidden="true" />Not passing costs nothing. You come straight back to the lesson after, and you can try again.</li>
      </ul>
    </div>
  );
}

export const mastery: BlockDef<MasteryStep> = {
  kind: "mastery",
  name: "Mastery check",
  titled: true,
  gates: false,
  template: { kind: "mastery", label: "Mastery check", title: "", skills: [], count: 8, pass_pct: 75 },
  Player: ({ step, index, lesson }) => <Player step={step} index={index} lesson={lesson} />,
  Editor: ({ st, upd, lists }) => (
    <>
      <label className={field}>Skills (hold Ctrl or Cmd to pick several)
        <select multiple value={arr<string>(st.skills)} onChange={(e) => upd({ skills: [...e.target.selectedOptions].map((o) => o.value) })} className={`${inputCls} h-32`}>
          {lists.skills.map((k) => <option key={k.key} value={k.key}>{k.exam.toUpperCase()} · {k.label}</option>)}
        </select>
      </label>
      <div className="grid grid-cols-2 gap-2">
        <label className={field}>Questions (3 to 30)<input type="number" min={3} max={30} value={s(st.count)} onChange={(e) => upd({ count: Number(e.target.value) })} className={inputCls} /></label>
        <label className={field}>Pass at (%)<input type="number" min={50} max={100} value={s(st.pass_pct)} onChange={(e) => upd({ pass_pct: Number(e.target.value) })} className={inputCls} /></label>
      </div>
    </>
  ),
  Preview: ({ st }) => <p className="text-[14px]">{s(st.count)} questions on {arr<string>(st.skills).join(", ") || "no skills yet"}, pass at {s(st.pass_pct)}%. Answers show at the end.</p>,
};
