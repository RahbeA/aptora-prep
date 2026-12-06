import type { IdeaStep } from "../../../lib/courses";
import { field } from "../../ops/ui";
import { BoxView, Rich } from "../bits";
import type { BlockDef, Data } from "./types";
import { arr, lines, ta, toLines } from "./util";

export const idea: BlockDef<IdeaStep> = {
  kind: "idea",
  name: "Idea",
  titled: true,
  gates: false,
  template: { kind: "idea", label: "The idea", title: "", body: [""] },
  Player: ({ step: s }) => (
    <>
      <h1 className="text-[clamp(28px,3.4vw,38px)] font-extrabold leading-[1.1] tracking-[-0.02em]">{s.title}</h1>
      {s.body.map((b, i) => <p key={i} className="text-lg leading-[1.75] text-slate-700"><Rich text={b} /></p>)}
      {(s.example || s.aside) && (
        <div className="flex flex-wrap gap-3.5">
          {s.example && <div className="min-w-0 flex-[1_1_260px]"><BoxView box={s.example} /></div>}
          {s.aside && <p className="flex-[1_1_220px] rounded-[14px] bg-sky p-[18px] text-[15px] leading-relaxed text-slate-700"><Rich text={s.aside} /></p>}
        </div>
      )}
      {s.after?.map((b, i) => <p key={i} className="text-lg leading-[1.75] text-slate-700"><Rich text={b} /></p>)}
    </>
  ),
  Editor: ({ st, upd }) => (
    <>
      <label className={field}>Text (blank line between paragraphs)<textarea rows={4} value={arr<string>(st.body).join("\n\n")} onChange={(e) => upd({ body: e.target.value.split(/\n\s*\n/) })} className={ta} /></label>
      <label className={field}>Example lines (optional, one per line)<textarea rows={2} value={lines((st.example as Data | undefined)?.lines)} onChange={(e) => upd({ example: e.target.value.trim() ? { ...(st.example as Data), lines: toLines(e.target.value) } : undefined })} className={`${ta} font-mono`} /></label>
    </>
  ),
  Preview: ({ st }) => (
    <>
      {arr<string>(st.body).map((p, i) => <p key={i} className="text-[15px] leading-relaxed"><Rich text={p} /></p>)}
      {(st.example as Data | undefined)?.lines ? <BoxView box={{ lines: arr<string>((st.example as Data).lines) }} /> : null}
    </>
  ),
};
