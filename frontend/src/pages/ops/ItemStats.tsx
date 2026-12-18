import { useState } from "react";
import { Segmented } from "../../components/ds/controls";
import { Badge, Empty, Failed, Loading, OpsShell, Panel } from "../../components/ops/ui";
import { api } from "../../lib/api";
import { useLoad } from "../../lib/courses";

type ItemRow = {
  question_slug: string; question_id: number; skill_id: string; test: string; answers: number; share_correct: number | null;
  blanks: number; median_seconds: number | null; est_seconds: number | null; key: number | null; choice_counts: string;
  top_wrong_choice: number | null; top_wrong_share: number | null; trap_picks: string; strong_share: number | null;
  weak_share: number | null; flags: string;
};
type LessonRow = { lesson_slug: string; title: string; skill_ids: string; completers: number; answers_after: number; share_correct_after: number | null; flags: string };
type ItemStats = {
  report: null | { created_at: string; window_start: string; window_end: string; questions: number; flagged_items: number; lessons: number; flagged_lessons: number };
  items?: ItemRow[];
  lessons?: LessonRow[];
};

const FLAG_LABEL: Record<string, string> = {
  everyone_misses: "Everyone misses",
  strong_miss_more: "Strong students miss more",
  wrong_choice_beats_key: "Wrong choice beats key",
  lesson_needs_work: "Lesson needs work",
};
const LETTERS = "ABCDE";
const pct = (v: number | null) => (v === null ? "–" : `${Math.round(v * 100)}%`);
const letter = (c: number | null) => (c === null ? "–" : LETTERS[c] ?? String(c));
const th = "border-b border-line px-3 py-2 font-semibold text-slate";
const td = "border-b border-slate-100 px-3 py-1.5";

function Flags({ flags }: { flags: string }) {
  if (!flags) return <span className="text-slate">–</span>;
  return <div className="flex flex-wrap gap-1">{flags.split(";").map((f) => <Badge key={f} tone="red">{FLAG_LABEL[f] ?? f}</Badge>)}</div>;
}

/** Ops console: the weekly content-feedback report (knowledge_item_stats, CONTENT_PLAN section 8). */
export default function OpsItemStats() {
  const [show, setShow] = useState<"flagged" | "all">("flagged");
  return (
    <OpsShell title="Item stats" actions={
      <Segmented label="Rows" value={show} onChange={setShow} options={[{ value: "flagged", label: "Flagged" }, { value: "all", label: "All" }]} />}>
      <Body key={show} flagged={show === "flagged"} />
    </OpsShell>
  );
}

function Body({ flagged }: { flagged: boolean }) {
  const { data, error, reload } = useLoad(`ops-item-stats:${flagged}`, () => api<ItemStats>(`knowledge/ops/item-stats/${flagged ? "?flagged=1" : ""}`));
  if (error) return <Failed onRetry={reload} />;
  if (!data) return <div className="rounded-2xl border border-line bg-white"><Loading rows={8} /></div>;
  const r = data.report;
  if (!r) return <Empty title="No report yet" body="The weekly job (manage.py knowledge_item_stats) hasn't run yet." />;
  const items = data.items ?? [];
  const lessons = data.lessons ?? [];
  const download = (table: "items" | "lessons") => `/api/knowledge/ops/item-stats/?download=${table}`;
  return (
    <>
      <p className="text-[13px] text-slate">
        Week of {new Date(r.window_start).toLocaleDateString()} to {new Date(r.window_end).toLocaleDateString()}, run {new Date(r.created_at).toLocaleString()}.
        {" "}{r.flagged_items} of {r.questions} questions and {r.flagged_lessons} of {r.lessons} lessons flagged.
        {" "}Only each student's first answer counts, and a question needs 20 answers before it can be flagged.
      </p>
      <Panel title="Questions" pad={false} actions={<a className="text-[12px] font-semibold text-blue-deep" href={download("items")}>Download CSV</a>}>
        {items.length === 0 ? <p className="p-4 text-[13px] text-slate">{flagged ? "No flagged questions this week." : "No answers this week."}</p> : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-[12px]">
              <thead><tr>{["Question", "Skill", "Answers", "Correct", "Strong / weak", "Key", "Top wrong", "Median time", "Traps", "Flags"].map((h) => <th key={h} className={th}>{h}</th>)}</tr></thead>
              <tbody>
                {items.map((q) => (
                  <tr key={q.question_id} className="align-top">
                    <td className={`${td} font-medium`}>{q.question_slug}</td>
                    <td className={`${td} font-mono text-[11px]`}>{q.skill_id || "–"}</td>
                    <td className={`${td} tabular-nums`}>{q.answers}{q.blanks ? ` (+${q.blanks} blank)` : ""}</td>
                    <td className={`${td} tabular-nums`}>{pct(q.share_correct)}</td>
                    <td className={`${td} tabular-nums`}>{pct(q.strong_share)} / {pct(q.weak_share)}</td>
                    <td className={td}>{letter(q.key)}</td>
                    <td className={`${td} tabular-nums`}>{q.top_wrong_choice === null ? "–" : `${letter(q.top_wrong_choice)} (${pct(q.top_wrong_share)})`}</td>
                    <td className={`${td} tabular-nums`}>{q.median_seconds === null ? "–" : `${q.median_seconds}s`}{q.est_seconds ? ` of ${q.est_seconds}s` : ""}</td>
                    <td className={`${td} font-mono text-[11px]`}>{q.trap_picks || "–"}</td>
                    <td className={td}><Flags flags={q.flags} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Panel>
      <Panel title="Lessons" pad={false} actions={<a className="text-[12px] font-semibold text-blue-deep" href={download("lessons")}>Download CSV</a>}>
        {lessons.length === 0 ? <p className="p-4 text-[13px] text-slate">{flagged ? "No flagged lessons this week." : "No lesson completers answered questions this week."}</p> : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-[12px]">
              <thead><tr>{["Lesson", "Skills", "Completers", "Answers after", "Correct after", "Flags"].map((h) => <th key={h} className={th}>{h}</th>)}</tr></thead>
              <tbody>
                {lessons.map((l) => (
                  <tr key={l.lesson_slug} className="align-top">
                    <td className={`${td} font-medium`}>{l.title}<div className="font-mono text-[11px] text-slate">{l.lesson_slug}</div></td>
                    <td className={`${td} font-mono text-[11px]`}>{l.skill_ids || "–"}</td>
                    <td className={`${td} tabular-nums`}>{l.completers}</td>
                    <td className={`${td} tabular-nums`}>{l.answers_after}</td>
                    <td className={`${td} tabular-nums`}>{pct(l.share_correct_after)}</td>
                    <td className={td}><Flags flags={l.flags} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Panel>
    </>
  );
}
