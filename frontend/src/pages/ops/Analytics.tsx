import { useState } from "react";
import { useNavigate } from "react-router";
import { BarList, CAT, ChartCard, Cohorts, Funnel, Heatmap, KpiTile, LineChart, Stacked } from "../../components/ops/charts";
import { Failed, inputCls, Loading, OpsShell } from "../../components/ops/ui";
import { Segmented } from "../../components/ds/controls";
import { useLoad } from "../../lib/courses";
import { num, ops, useAdmin, type Analytics, type Kpis } from "../../lib/ops";

const KPI: [keyof Kpis, string][] = [
  ["signups_students", "Student signups"], ["signups_parents", "Parent signups"], ["dau", "Daily active (avg)"], ["wau", "Weekly active"],
  ["mau", "Monthly active"], ["minutes", "Study minutes"], ["questions", "Questions answered"], ["lessons", "Lessons completed"], ["diagnostics", "Diagnostics taken"],
];

export default function OpsAnalytics() {
  const { admin } = useAdmin();
  const [days, setDays] = useState<"7" | "30" | "90">(admin?.prefs.range ?? "30");
  const [exam, setExam] = useState("");
  const [grade, setGrade] = useState("");
  return (
    <OpsShell title="Analytics" actions={
      <div className="flex flex-wrap items-center gap-2">
        <Segmented label="Date range" value={days} onChange={setDays} options={[{ value: "7", label: "7 days" }, { value: "30", label: "30 days" }, { value: "90", label: "90 days" }]} />
        <select aria-label="Exam" value={exam} onChange={(e) => setExam(e.target.value)} className={inputCls}>
          <option value="">All exams</option><option value="sat">SAT</option><option value="act">ACT</option>
        </select>
        <select aria-label="Grade" value={grade} onChange={(e) => setGrade(e.target.value)} className={inputCls}>
          <option value="">All grades</option>{["8th", "9th", "10th", "11th", "12th"].map((g) => <option key={g} value={g}>{g} grade</option>)}
        </select>
      </div>}>
      <Body key={`${days}${exam}${grade}`} params={{ days, exam, grade }} />
    </OpsShell>
  );
}

function Body({ params }: { params: Record<string, string> }) {
  const { data, error, reload } = useLoad(`ops-analytics:${JSON.stringify(params)}`, () => ops.analytics(params));
  const nav = useNavigate();
  if (error) return <Failed onRetry={reload} />;
  if (!data) return <div className="rounded-2xl border border-line bg-white"><Loading rows={8} /></div>;
  const drill = (table: string, filters: { field: string; op: string; value: string | number }[]) =>
    nav(`/ops/database/${table}?filters=${encodeURIComponent(JSON.stringify(filters))}`);
  const rangeFilter = (field: string) => [{ field, op: "gte", value: data.range.from }, { field, op: "lt", value: nextDay(data.range.to) }];
  return (
    <>
      <p className="text-[13px] text-slate">
        {fmt(data.range.from)} – {fmt(data.range.to)} · {num(data.students)} students match the filters · compared with {fmt(data.range.prev_from)} – {fmt(data.range.prev_to)}
      </p>
      <div className="grid grid-cols-[repeat(auto-fill,minmax(150px,1fr))] gap-3">
        {KPI.map(([k, label]) => <KpiTile key={k} label={label} value={data.kpis[k]} prev={data.prev[k]} format={k === "dau" ? (n) => String(n) : num} />)}
      </div>

      <div className="grid gap-3 min-[1100px]:grid-cols-3">
        <ChartCard className="min-[1100px]:col-span-2" title="Signups and active students" sub="Per day. Click a day to see who signed up."
          csv={{ name: "signups-active", rows: [["date", "signups", "active"], ...data.series.map((d) => [d.date, d.signups, d.active])] }}
          table={{ head: ["Date", "Signups", "Active"], rows: data.series.map((d) => [d.date, d.signups, d.active]) }}>
          <LineChart data={data.series} series={[{ key: "active", name: "Active", color: CAT[0] }, { key: "signups", name: "Signups", color: CAT[1] }]}
            onPick={(d) => drill("users", [{ field: "date_joined", op: "gte", value: d }, { field: "date_joined", op: "lt", value: nextDay(d) }])} />
        </ChartCard>
        <ChartCard title="Activation funnel" sub="Students who signed up in this range"
          csv={{ name: "funnel", rows: [["step", "students"], ...data.funnel.map((f) => [f.step, f.n])] }}
          table={{ head: ["Step", "Students"], rows: data.funnel.map((f) => [f.step, f.n]) }}>
          <Funnel steps={data.funnel} />
        </ChartCard>
      </div>

      <div className="grid gap-3 min-[1100px]:grid-cols-2">
        <ChartCard title="Weekly retention" sub="Share of each signup week active in later weeks"
          csv={{ name: "retention", rows: [["week", "size", ...Array.from({ length: 8 }, (_, i) => `w${i}`)], ...data.cohorts.map((c) => [c.week, c.size, ...c.weeks.map((w) => w ?? "")])] }}>
          <Cohorts rows={data.cohorts} />
        </ChartCard>
        <ChartCard title="When questions get answered" sub="Local time, by weekday and hour"
          csv={{ name: "answers-by-hour", rows: [["weekday", ...Array.from({ length: 24 }, (_, h) => `h${h}`)], ...data.heat.map((r, d) => [["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][d], ...r])] }}>
          <Heatmap values={data.heat} />
        </ChartCard>
      </div>

      <div className="grid gap-3 min-[1100px]:grid-cols-3">
        <SkillsCard data={data} onPick={(id) => drill("skill_mastery", [{ field: "skill", op: "eq", value: id }])} />
        <ChartCard title="Most-missed questions" sub="Missed 60%+ of the time, at least 5 answers"
          csv={{ name: "missed-questions", rows: [["slug", "skill", "answers", "miss %"], ...data.missed.map((m) => [m.slug, m.skill, m.n, m.miss])] }}>
          <BarList empty="No question is missed that often yet." onPick={(id) => drill("answers", [{ field: "question", op: "eq", value: id }, ...rangeFilter("created_at")])}
            rows={data.missed.map((m) => ({ key: String(m.id), label: m.prompt, sub: m.skill, value: m.miss, flag: true }))} format={(n) => `${n}%`} />
        </ChartCard>
        <ChartCard title="Mastery across all skill records" sub="Every student × skill row, now"
          csv={{ name: "mastery", rows: [["level", "records"], ...data.mastery.map((m) => [m.level, m.n])] }}>
          <Stacked parts={data.mastery.map((m) => ({ label: m.level, n: m.n }))} />
        </ChartCard>
      </div>

      <div className="grid gap-3 min-[900px]:grid-cols-3">
        <ChartCard title="Game rounds" sub={`Plus ${num(data.cards)} flashcards whose latest review was in this range`}
          csv={{ name: "games", rows: [["game", "rounds"], ...data.games.map((g) => [g.name, g.n])] }}>
          <BarList rows={data.games.map((g) => ({ key: g.slug, label: g.name, value: g.n }))} onPick={(g) => drill("game_rounds", [{ field: "game", op: "eq", value: g }, ...rangeFilter("created_at")])} />
        </ChartCard>
        <ChartCard title="Parent invites" sub="Created in this range, by current status"
          csv={{ name: "parent-invites", rows: [["status", "invites"], ...data.links.map((l) => [l.status, l.n])] }}>
          <BarList rows={data.links.map((l) => ({ key: l.status, label: l.status === "active" ? "accepted" : l.status, value: l.n }))}
            onPick={(s) => drill("parent_links", s === "expired" ? [{ field: "status", op: "eq", value: "pending" }] : [{ field: "status", op: "eq", value: s }])} />
        </ChartCard>
        <ChartCard title="Email digests sent" sub="From the daily send_digests job"
          csv={{ name: "digests", rows: [["kind", "sent"], ...data.digests.map((d) => [d.kind, d.n])] }}>
          <BarList empty="No digests went out in this range." rows={data.digests.map((d) => ({ key: d.kind, label: d.kind, value: d.n }))}
            onPick={(k) => drill("digest_log", [{ field: "kind", op: "contains", value: k }, ...rangeFilter("sent_at")])} />
        </ChartCard>
      </div>
    </>
  );
}

function SkillsCard({ data, onPick }: { data: Analytics; onPick: (id: string) => void }) {
  const [order, setOrder] = useState<"low" | "high" | "most">("low");
  const rows = [...data.skills].sort((a, b) => (order === "low" ? a.pct - b.pct : order === "high" ? b.pct - a.pct : b.n - a.n)).slice(0, 12);
  return (
    <ChartCard title="Accuracy by skill" sub="Skills under 50% are flagged. Click to see mastery rows."
      csv={{ name: "accuracy-by-skill", rows: [["skill", "exam", "answers", "accuracy %"], ...data.skills.map((s) => [s.name, s.exam, s.n, s.pct])] }}
      actions={<select aria-label="Sort skills" value={order} onChange={(e) => setOrder(e.target.value as typeof order)} className={`${inputCls} h-7 text-[12px]`}>
        <option value="low">Lowest first</option><option value="high">Highest first</option><option value="most">Most answered</option></select>}>
      <BarList empty="No answers in this range." onPick={onPick} format={(n) => `${n}%`}
        rows={rows.map((s) => ({ key: String(s.id), label: s.name, sub: `${s.exam.toUpperCase()} · ${s.n} answers`, value: s.pct, flag: s.pct < 50 }))} />
    </ChartCard>
  );
}

const fmt = (iso: string) => new Date(`${iso}T12:00:00`).toLocaleDateString("en-US", { month: "short", day: "numeric" });
function nextDay(iso: string) {
  const d = new Date(`${iso}T12:00:00`);
  d.setDate(d.getDate() + 1);
  return d.toISOString().slice(0, 10);
}
