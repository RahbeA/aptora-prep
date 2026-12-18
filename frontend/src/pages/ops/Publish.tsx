import { useState } from "react";
import { Link, useParams } from "react-router";
import { Badge, Empty, Failed, Loading, OpsShell, Panel, ReasonDialog } from "../../components/ops/ui";
import { useToast } from "../../components/ds/feedback";
import { useLoad } from "../../lib/courses";
import { num, ops, useAdmin, type LessonReview, type PQuestionReview, type PublishUnit, type QueueUnit, type SolverState } from "../../lib/ops";

const STATE: Record<SolverState, { tone: "green" | "blue" | "amber" | "red"; label: string }> = {
  ok: { tone: "green", label: "Solvers agree" },
  resolved: { tone: "blue", label: "Disagreed · key confirmed" },
  missing: { tone: "amber", label: "Solver work missing" },
  disagree: { tone: "red", label: "Solvers disagree" },
  key_changed: { tone: "red", label: "Key changed" },
};

/** The publish queue: course-map drafts, approved one unit at a time. */
export default function OpsPublish() {
  const { unit } = useParams();
  return unit ? <UnitPage code={unit} /> : <QueuePage />;
}

function solverSummary(u: QueueUnit) {
  const s = u.solver;
  if (s.total === 0) return "No draft questions";
  const ready = s.ok + s.resolved;
  if (ready === s.total) return `All ${s.total} solved twice${s.resolved ? ` (${s.resolved} resolved by review)` : ""}`;
  return [s.missing && `${s.missing} missing`, s.disagree && `${s.disagree} disagree`, s.key_changed && `${s.key_changed} key changed`, s.resolved && `${s.resolved} resolved`, `${ready}/${s.total} ready`]
    .filter(Boolean).join(" · ");
}

function QueuePage() {
  const { data, error, reload } = useLoad("ops-publish-queue", ops.publishQueue);
  const cur = data?.current;
  return (
    <OpsShell title="Publish queue">
      <p className="-mt-2 max-w-[760px] text-[13px] text-slate">
        Draft lessons go live one unit at a time. Spot-check the sample at the top of the unit, then publish it. Order: {data?.rule ?? "…"}
        {data?.basis === "weakness" && " No ACT reference form is loaded, so cold-start points are a tie here."}
      </p>
      {error && <Failed onRetry={reload} />}
      {!data && !error && <Loading rows={6} />}
      {data && !cur && <Empty title="Nothing waiting" body="Every course-map unit is published." />}
      {cur && (
        <Panel title="Up now">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <p className="font-mono text-[12px] text-slate">{cur.code}</p>
              <p className="font-display text-2xl font-extrabold">{cur.name}</p>
              <p className="mt-1 text-[13px] text-slate-600">
                {cur.lessons} lesson{cur.lessons === 1 ? "" : "s"} · {num(cur.questions)} questions · {solverSummary(cur)}
              </p>
            </div>
            <div className="flex items-center gap-2">
              {cur.ready ? <Badge tone="green">Ready to publish</Badge> : <Badge tone="amber">{cur.blockers} blocker{cur.blockers === 1 ? "" : "s"}</Badge>}
              <Link to={`/ops/publish/${cur.code}`} className="btn btn-primary btn-sm">Review unit</Link>
            </div>
          </div>
        </Panel>
      )}
      {data && data.upcoming.length > 0 && (
        <Panel pad={false} title={`Upcoming (${data.upcoming.length})`}>
          <div className="overflow-x-auto">
            <table className="w-full text-[13px]">
              <thead className="border-b border-slate-100 text-left text-[12px] text-slate">
                <tr>
                  <th className="px-4 py-2.5 font-semibold">#</th>
                  <th className="px-2 py-2.5 font-semibold">Unit</th>
                  <th className="px-2 py-2.5 text-right font-semibold">Lessons</th>
                  <th className="px-2 py-2.5 text-right font-semibold">Questions</th>
                  <th className="px-4 py-2.5 font-semibold">Solvers</th>
                </tr>
              </thead>
              <tbody>
                {data.upcoming.map((u, i) => (
                  <tr key={u.code} className="border-b border-slate-100 last:border-0">
                    <td className="px-4 py-2.5 tabular-nums text-slate">{i + 2}</td>
                    <td className="px-2 py-2.5">
                      <Link to={`/ops/publish/${u.code}`} className="font-semibold text-navy">{u.name}</Link>
                      <span className="ml-2 font-mono text-[11px] text-slate">{u.code}</span>
                    </td>
                    <td className="px-2 py-2.5 text-right tabular-nums">{u.lessons}</td>
                    <td className="px-2 py-2.5 text-right tabular-nums">{num(u.questions)}</td>
                    <td className="px-4 py-2.5">{u.ready ? <Badge tone="green">Ready</Badge> : <span className="text-slate-600">{solverSummary(u)}</span>}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Panel>
      )}
    </OpsShell>
  );
}

const show = (v: unknown) => (v === null || v === undefined || v === "" ? "—" : typeof v === "string" ? v : JSON.stringify(v));

function QuestionCard({ q, sampled }: { q: PQuestionReview; sampled?: boolean }) {
  const s = q.solver;
  return (
    <div id={`q-${q.slug}`} className="flex flex-col gap-2 rounded-xl border border-line bg-white p-3 text-[13px]">
      <div className="flex flex-wrap items-center gap-1.5">
        <span className="font-mono text-[11px] text-slate">{q.slug}</span>
        <Badge>{q.kind}</Badge>
        <Badge>{q.difficulty}</Badge>
        {q.status !== "draft" && <Badge tone="blue">{q.status}</Badge>}
        {q.console_edited && <Badge tone="amber">Edited in console</Badge>}
        {sampled && <Badge tone="navy">Spot-check</Badge>}
        <Badge tone={STATE[s.state].tone}>{STATE[s.state].label}</Badge>
      </div>
      {q.passage && <p className="whitespace-pre-wrap rounded-lg bg-slate-50 p-2 text-slate-700">{q.passage}</p>}
      {q.table && (
        <table className="text-[12px]"><tbody>
          <tr>{q.table.headers.map((h, i) => <th key={i} className="border border-slate-200 px-2 py-1 text-left">{h}</th>)}</tr>
          {q.table.rows.map((r, i) => <tr key={i}>{r.map((c, j) => <td key={j} className="border border-slate-200 px-2 py-1">{c}</td>)}</tr>)}
        </tbody></table>
      )}
      <p className="whitespace-pre-wrap font-semibold text-navy">{q.prompt}</p>
      {q.choices.length > 0 && (
        <ol className="flex flex-col gap-0.5">
          {q.choices.map((c, i) => (
            <li key={i} className={i === q.answer ? "font-bold text-green-700" : "text-slate-700"}>
              {"ABCD"[i] ?? i}. {c}
              {q.trap_codes[String(i)] && <span className="ml-2 font-mono text-[11px] text-amber-700">{q.trap_codes[String(i)]}</span>}
              {q.feedback[String(i)] && <span className="ml-2 text-[12px] text-slate">{q.feedback[String(i)]}</span>}
            </li>
          ))}
        </ol>
      )}
      {q.data != null && q.kind !== "mcq" && q.kind !== "spr" && <pre className="overflow-x-auto rounded-lg bg-slate-50 p-2 text-[11px]">{JSON.stringify(q.data, null, 1)}</pre>}
      <p><span className="font-semibold">Key: </span>{q.key_text}</p>
      {q.kind !== "mcq" && Object.keys(q.trap_codes).length > 0 && <p className="font-mono text-[11px] text-amber-700">Traps: {JSON.stringify(q.trap_codes)}</p>}
      <p className="text-slate-700"><span className="font-semibold text-navy">Explanation: </span>{q.explanation}</p>
      <div className="grid gap-2 min-[800px]:grid-cols-2">
        {(["a", "b"] as const).map((k) => (
          <div key={k} className="rounded-lg border border-slate-200 bg-slate-50 p-2">
            <p className="text-[12px] font-bold uppercase tracking-wide text-slate">Solver {k.toUpperCase()}: {show(s[k]?.answer)}</p>
            <p className="mt-1 whitespace-pre-wrap text-[12px] text-slate-700">{s[k]?.work || "No work saved."}</p>
          </div>
        ))}
      </div>
      {s.stored_key !== null && s.stored_key !== undefined && <p className="text-[12px] text-slate">Key when solved: {show(s.stored_key)}</p>}
      {s.notes && <p className="text-[12px] text-slate-600">Notes: {s.notes}</p>}
      {s.resolved && (
        <p className="rounded-lg border border-blue/30 bg-sky p-2 text-[12px] text-navy">
          <span className="font-bold">Resolved by {s.resolved.by}: </span>{s.resolved.note}
        </p>
      )}
      {[...s.problems, ...s.warnings].map((p) => <p key={p} className="text-[12px] font-semibold text-red-700">{p}</p>)}
    </div>
  );
}

function LessonBlock({ l, sample }: { l: LessonReview; sample: Set<string> }) {
  return (
    <Panel title={<span>{l.title} <span className="ml-1 font-mono text-[11px] font-normal text-slate">{l.slug}</span></span>}
      actions={<>
        <Badge tone={l.status === "draft" ? "gray" : "blue"}>{l.status}</Badge>
        {l.console_edited && <Badge tone="amber">Edited in console</Badge>}
        <Badge tone={l.solutions_file.state === "ok" ? "green" : "red"}>{l.solutions_file.state === "ok" ? "Solutions file" : "No solutions file"}</Badge>
      </>}>
      <div className="flex flex-col gap-3">
        <p className="text-[12px] text-slate">{l.minutes} min · {l.skills.join(", ")} · {l.solutions_file.path}</p>
        {l.problems.map((p) => <p key={p} className="text-[13px] font-semibold text-red-700">{p}</p>)}
        <ol className="flex flex-col gap-2">
          {l.steps.map((s, i) => (
            <li key={i} className="rounded-lg border border-slate-200 p-2 text-[13px]">
              <p className="font-semibold text-navy">{i + 1}. <span className="font-mono text-[11px] text-slate">{s.kind}</span> {s.label}{s.title && s.title !== s.label ? ` · ${s.title}` : ""}</p>
              {s.fields.map((f) => (
                <div key={f.name} className="mt-1">
                  <span className="text-[11px] font-bold uppercase tracking-wide text-slate">{f.name}</span>
                  {f.lines.map((line, j) => <p key={j} className="whitespace-pre-wrap text-slate-700">{line}</p>)}
                </div>
              ))}
            </li>
          ))}
        </ol>
        {l.flashcards.length > 0 && (
          <div>
            <p className="text-[12px] font-bold uppercase tracking-wide text-slate">Flashcards</p>
            <ul className="mt-1 grid gap-1.5 min-[800px]:grid-cols-2">
              {l.flashcards.map((c, i) => (
                <li key={i} className="rounded-lg bg-slate-50 p-2 text-[13px]"><b>{c.front}</b> → {c.back}{c.example && <span className="block text-[12px] text-slate">{c.example}</span>}</li>
              ))}
            </ul>
          </div>
        )}
        <p className="text-[12px] font-bold uppercase tracking-wide text-slate">Questions ({l.questions.length})</p>
        {l.questions.map((q) => <QuestionCard key={q.slug} q={q} sampled={sample.has(q.slug)} />)}
      </div>
    </Panel>
  );
}

function UnitPage({ code }: { code: string }) {
  const { data, error, notFound, reload } = useLoad(`ops-publish-${code}`, () => ops.publishUnit(code));
  const [state, setState] = useState<PublishUnit | null>(null);
  const [pending, setPending] = useState<"publish" | "unpublish" | null>(null);
  const { admin } = useAdmin();
  const toast = useToast();
  const d = state?.unit.code === code ? state : data;
  const owner = admin?.role === "owner";
  const sample = new Set(d?.sample.questions ?? []);
  const sampledQs = d ? d.lessons.flatMap((l) => l.questions).filter((q) => sample.has(q.slug)) : [];
  const sampledLesson = d?.lessons.find((l) => l.slug === d.sample.lesson);
  const why = !d ? "" : !owner ? "Only owners can publish." : d.counts.lessons === 0 ? "Nothing left to publish in this unit."
    : d.blockers.length ? `${d.blockers.length} problem${d.blockers.length === 1 ? "" : "s"} to fix first (listed above).` : "";

  return (
    <OpsShell title={d ? `${d.unit.code} · Publish` : "Publish queue"}
      actions={d && (
        <>
          {d.can_unpublish && owner && <button type="button" className="btn btn-secondary btn-sm" onClick={() => setPending("unpublish")}>Unpublish unit</button>}
          <button type="button" className="btn btn-primary btn-sm" disabled={!!why} title={why || undefined} onClick={() => setPending("publish")}>Publish unit</button>
        </>
      )}>
      <Link to="/ops/publish" className="-mt-2 text-[13px] font-semibold">← Publish queue</Link>
      {notFound && <Empty title="Unit not found" body="ACT Science units aren't loaded, and other codes look like ACT-ENG-U01." />}
      {error && !notFound && <Failed onRetry={reload} />}
      {!d && !error && <Loading rows={8} />}
      {d && (
        <>
          <Panel>
            <p className="font-mono text-[12px] text-slate">{d.unit.code}</p>
            <p className="font-display text-2xl font-extrabold">{d.unit.name}</p>
            <p className="mt-1 text-[13px] text-slate-600">
              {d.counts.lessons} draft lesson{d.counts.lessons === 1 ? "" : "s"} · {num(d.counts.questions)} draft questions
              {d.counts.published_lessons > 0 && ` · ${d.counts.published_lessons} already published`}
            </p>
            {why && <p className="mt-2 text-[13px] font-semibold text-amber-700">Publish is off: {why}</p>}
            {d.blockers.length > 0 && (
              <ul className="mt-2 max-h-56 list-disc overflow-y-auto pl-5 text-[12px] text-red-700">
                {d.blockers.map((b) => <li key={b}>{b}</li>)}
              </ul>
            )}
          </Panel>
          {d.counts.lessons > 0 && (
            <Panel title={`Spot-check sample (${d.sample.percent}% of questions + one whole lesson)`}>
              <div className="flex flex-col gap-3">
                <p className="text-[13px] text-slate-600">The same sample shows every time you open this unit. Check these first.</p>
                {sampledQs.map((q) => <QuestionCard key={q.slug} q={q} sampled />)}
                {sampledLesson && <LessonBlock l={sampledLesson} sample={sample} />}
              </div>
            </Panel>
          )}
          <h2 className="mt-2 text-lg font-extrabold">Every lesson in the unit</h2>
          {d.lessons.map((l) => <LessonBlock key={l.slug} l={l} sample={sample} />)}
        </>
      )}
      <ReasonDialog
        open={!!pending && !!d}
        title={d ? `${pending === "unpublish" ? "Unpublish" : "Publish"} ${d.unit.code} · ${d.unit.name}` : ""}
        cta={pending === "unpublish" ? "Unpublish unit" : "Publish unit"}
        danger={pending === "unpublish"}
        confirmText={d?.unit.code}
        onClose={() => setPending(null)}
        changes={d && (pending === "unpublish"
          ? <>Hides the unit's {d.counts.published_lessons} published lesson{d.counts.published_lessons === 1 ? "" : "s"} from students again, with the questions and flashcards no other published lesson uses.</>
          : <>Makes {d.counts.lessons} lesson{d.counts.lessons === 1 ? "" : "s"}, {num(d.counts.questions)} questions and their flashcards visible to students, all at once. Nothing in other units changes.</>)}
        onConfirm={async (reason, typed) => {
          const r = await ops.unitAction(code, pending!, { confirm: typed, reason, lessons: d!.counts.lessons, questions: d!.counts.questions, content_hash: d!.content_hash });
          setState(r);
          toast.show({ tone: "dark", text: `${r.changed.lessons} lesson${r.changed.lessons === 1 ? "" : "s"} and ${r.changed.questions} questions ${pending === "unpublish" ? "unpublished" : "published"}` });
        }}
      />
    </OpsShell>
  );
}
