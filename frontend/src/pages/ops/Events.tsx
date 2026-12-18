import { useState } from "react";
import { BarList, CAT, ChartCard, LineChart } from "../../components/ops/charts";
import { Badge, Failed, inputCls, Loading, OpsShell, Panel } from "../../components/ops/ui";
import { Segmented } from "../../components/ds/controls";
import { api } from "../../lib/api";
import { useLoad } from "../../lib/courses";

type OpsEvents = {
  days: number;
  name: string;
  events: { name: string; kind: "server" | "client"; description: string; count: number }[];
  series: { date: string; n: number }[];
  sources: { source: string; n: number }[];
  recent: { id: number; name: string; user: number | null; role: string; props: Record<string, unknown>; signup_source: string; created_at: string }[];
};

/** Ops console: product events from the analytics app (POST /api/events/ and server track()). */
export default function OpsEvents() {
  const [days, setDays] = useState<"7" | "30" | "90">("30");
  const [name, setName] = useState("");
  return (
    <OpsShell title="Events" actions={
      <Segmented label="Date range" value={days} onChange={setDays} options={[{ value: "7", label: "7 days" }, { value: "30", label: "30 days" }, { value: "90", label: "90 days" }]} />}>
      <Body key={`${days}${name}`} days={days} name={name} setName={setName} />
    </OpsShell>
  );
}

function Body({ days, name, setName }: { days: string; name: string; setName: (n: string) => void }) {
  const qs = new URLSearchParams({ days, ...(name ? { name } : {}) }).toString();
  const { data, error, reload } = useLoad(`ops-events:${qs}`, () => api<OpsEvents>(`ops/events/?${qs}`));
  if (error) return <Failed onRetry={reload} />;
  if (!data) return <div className="rounded-2xl border border-line bg-white"><Loading rows={8} /></div>;
  const label = name || "All events";
  return (
    <>
      <div className="flex flex-wrap items-center gap-2">
        <select aria-label="Event" value={name} onChange={(e) => setName(e.target.value)} className={inputCls}>
          <option value="">All events</option>
          {data.events.map((e) => <option key={e.name} value={e.name}>{e.name}</option>)}
        </select>
      </div>
      <div className="grid items-start gap-3 min-[1100px]:grid-cols-3">
        <ChartCard className="min-[1100px]:col-span-2" title={`${label} per day`}
          csv={{ name: `events-${name || "all"}`, rows: [["date", "events"], ...data.series.map((d) => [d.date, d.n])] }}
          table={{ head: ["Date", "Events"], rows: data.series.map((d) => [d.date, d.n]) }}>
          <LineChart data={data.series} series={[{ key: "n", name: "Events", color: CAT[0] }]} />
        </ChartCard>
        <ChartCard title="By event" sub="Click one to filter">
          <BarList rows={data.events.map((e) => ({ key: e.name, label: e.name, sub: e.kind, value: e.count }))} onPick={setName} />
        </ChartCard>
      </div>
      <ChartCard title="Top signup sources" sub={`For ${label.toLowerCase()} in this range`}>
        <BarList rows={data.sources.map((s) => ({ key: s.source, label: s.source, value: s.n }))} empty="No signup sources recorded yet." />
      </ChartCard>
      <Panel title="Latest 100" pad={false}>
        {data.recent.length === 0 ? <p className="p-4 text-[13px] text-slate">No events in this range.</p> : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-[12px]">
              <thead><tr>{["Time", "Event", "User", "Role", "Source", "Props"].map((h) => <th key={h} className="border-b border-line px-3 py-2 font-semibold text-slate">{h}</th>)}</tr></thead>
              <tbody>
                {data.recent.map((e) => (
                  <tr key={e.id} className="align-top">
                    <td className="whitespace-nowrap border-b border-slate-100 px-3 py-1.5 tabular-nums">{new Date(e.created_at).toLocaleString()}</td>
                    <td className="border-b border-slate-100 px-3 py-1.5 font-medium">{e.name}</td>
                    <td className="border-b border-slate-100 px-3 py-1.5 tabular-nums">{e.user ?? <Badge>anon</Badge>}</td>
                    <td className="border-b border-slate-100 px-3 py-1.5">{e.role}</td>
                    <td className="border-b border-slate-100 px-3 py-1.5">{e.signup_source}</td>
                    <td className="border-b border-slate-100 px-3 py-1.5 font-mono text-[11px] text-slate-600">{JSON.stringify(e.props)}</td>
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
