import { ArrowDownRight, ArrowUpRight, Download, Table2 } from "lucide-react";
import { useState, type ReactNode } from "react";
import { downloadCsv, num } from "../../lib/ops";

/** Sequential blue, light to dark (magnitude). */
export const SEQ = ["#eff6ff", "#dbeafe", "#bfdbfe", "#93c5fd", "#60a5fa", "#3b82f6", "#2563eb", "#1d4ed8", "#1e3a8a"];
/** Categorical order for multi-series charts (validated for colorblind separation). */
export const CAT = ["#2563eb", "#0d9488"];

export const seq = (v: number, max: number) => (max <= 0 || v <= 0 ? "#f8fafc" : SEQ[Math.min(SEQ.length - 1, 1 + Math.floor((v / max) * (SEQ.length - 1.01)))]);
const inkOn = (bg: string) => (SEQ.indexOf(bg) >= 5 ? "#fff" : "#101c38");

export function KpiTile({ label, value, prev, format = num, unit }: { label: string; value: number; prev?: number; format?: (n: number) => string; unit?: string }) {
  const delta = prev === undefined ? null : prev === 0 ? (value === 0 ? 0 : null) : Math.round(((value - prev) / prev) * 100);
  const up = delta !== null && delta > 0;
  const down = delta !== null && delta < 0;
  return (
    <div className="flex min-w-0 flex-col gap-1 rounded-2xl border border-line bg-white p-4">
      <p className="text-[12px] font-semibold text-slate">{label}</p>
      <p className="font-display text-[26px] font-extrabold leading-none tabular-nums">{format(value)}{unit && <span className="ml-1 text-sm font-semibold text-slate">{unit}</span>}</p>
      <p className={`flex items-center gap-1 text-[12px] font-semibold ${up ? "text-green-700" : down ? "text-red-700" : "text-slate"}`}>
        {up && <ArrowUpRight className="size-3.5" aria-hidden="true" />}{down && <ArrowDownRight className="size-3.5" aria-hidden="true" />}
        {prev === undefined ? "" : delta === null ? `new (was 0)` : `${delta > 0 ? "+" : ""}${delta}% vs previous`}
      </p>
    </div>
  );
}

/** Chart card: title, optional CSV export and a table view for screen readers and exact numbers. */
export function ChartCard({ title, sub, csv, table, children, className = "", actions }: {
  title: string; sub?: string; csv?: { name: string; rows: (string | number | null)[][] }; table?: { head: string[]; rows: (string | number)[][] };
  children: ReactNode; className?: string; actions?: ReactNode;
}) {
  const [showTable, setShowTable] = useState(false);
  return (
    <section className={`flex min-w-0 flex-col gap-3 rounded-2xl border border-line bg-white p-4 ${className}`}>
      <div className="flex items-start justify-between gap-2">
        <div className="min-w-0">
          <h2 className="font-sans text-[14px] font-bold">{title}</h2>
          {sub && <p className="text-[12px] text-slate">{sub}</p>}
        </div>
        <div className="flex shrink-0 items-center gap-1">
          {actions}
          {table && <button type="button" onClick={() => setShowTable(!showTable)} aria-pressed={showTable} title="Show as table" aria-label="Show as table"
            className={`cursor-pointer rounded-md p-1.5 ${showTable ? "bg-sky text-blue-deep" : "text-slate hover:bg-slate-100"}`}><Table2 className="size-4" /></button>}
          {csv && <button type="button" onClick={() => downloadCsv(csv.name, csv.rows)} title="Export CSV" aria-label="Export CSV"
            className="cursor-pointer rounded-md p-1.5 text-slate hover:bg-slate-100"><Download className="size-4" /></button>}
        </div>
      </div>
      {showTable && table ? (
        <div className="max-h-[320px] overflow-auto">
          <table className="w-full text-left text-[12px]">
            <thead className="sticky top-0 bg-white"><tr>{table.head.map((h) => <th key={h} className="border-b border-line py-1.5 pr-3 font-semibold text-slate">{h}</th>)}</tr></thead>
            <tbody>{table.rows.map((r, i) => <tr key={i}>{r.map((c, j) => <td key={j} className="border-b border-slate-100 py-1 pr-3 tabular-nums">{c}</td>)}</tr>)}</tbody>
          </table>
        </div>
      ) : children}
    </section>
  );
}

const fmtDay = (iso: string) => new Date(`${iso}T12:00:00`).toLocaleDateString("en-US", { month: "short", day: "numeric" });

export function LineChart({ data, series, height = 220, onPick }: {
  data: Record<string, number | string>[]; series: { key: string; name: string; color: string }[]; height?: number; onPick?: (date: string) => void;
}) {
  const [hover, setHover] = useState<number | null>(null);
  const W = 720, H = height, L = 36, R = 64, T = 12, B = 26;
  const max = Math.max(1, ...data.flatMap((d) => series.map((s) => Number(d[s.key]) || 0)));
  const nice = max <= 5 ? 5 : Math.ceil(max / 5) * 5;
  const x = (i: number) => L + (data.length <= 1 ? 0 : (i * (W - L - R)) / (data.length - 1));
  const y = (v: number) => T + (H - T - B) * (1 - v / nice);
  const ticks = [0, nice / 2, nice];
  const every = Math.max(1, Math.ceil(data.length / 7));
  return (
    <div className="relative">
      <div className="mb-1 flex flex-wrap gap-3 text-[12px] text-slate-600">
        {series.map((s) => <span key={s.key} className="flex items-center gap-1.5"><span className="h-[3px] w-4 rounded" style={{ background: s.color }} />{s.name}</span>)}
      </div>
      <svg viewBox={`0 0 ${W} ${H}`} className="h-auto w-full touch-none" role="img"
        aria-label={series.map((s) => `${s.name}: ${data.reduce((a, d) => a + (Number(d[s.key]) || 0), 0)} total`).join("; ")}
        onMouseLeave={() => setHover(null)}
        onMouseMove={(e) => {
          const r = (e.currentTarget as SVGSVGElement).getBoundingClientRect();
          const px = ((e.clientX - r.left) / r.width) * W;
          setHover(Math.max(0, Math.min(data.length - 1, Math.round(((px - L) / (W - L - R)) * (data.length - 1)))));
        }}
        onClick={() => hover !== null && onPick?.(String(data[hover].date))}>
        {ticks.map((t) => (
          <g key={t}>
            <line x1={L} x2={W - R} y1={y(t)} y2={y(t)} stroke="#eef2f7" />
            <text x={L - 6} y={y(t) + 4} textAnchor="end" fontSize="10" fill="#64748b">{t}</text>
          </g>
        ))}
        {data.map((d, i) => (i % every === 0 || i === data.length - 1) && (
          <text key={i} x={x(i)} y={H - 8} textAnchor="middle" fontSize="10" fill="#64748b">{fmtDay(String(d.date))}</text>
        ))}
        {series.map((s) => {
          const pts = data.map((d, i) => `${x(i)},${y(Number(d[s.key]) || 0)}`).join(" ");
          const last = data[data.length - 1];
          return (
            <g key={s.key}>
              <polyline points={pts} fill="none" stroke={s.color} strokeWidth="2" strokeLinejoin="round" strokeLinecap="round" />
              {last && <text x={x(data.length - 1) + 6} y={y(Number(last[s.key]) || 0) + 4} fontSize="11" fill="#101c38" fontWeight="600">{s.name}</text>}
            </g>
          );
        })}
        {hover !== null && data[hover] && (
          <g>
            <line x1={x(hover)} x2={x(hover)} y1={T} y2={H - B} stroke="#94a3b8" strokeDasharray="3 3" />
            {series.map((s) => <circle key={s.key} cx={x(hover)} cy={y(Number(data[hover][s.key]) || 0)} r="4.5" fill={s.color} stroke="#fff" strokeWidth="2" />)}
          </g>
        )}
      </svg>
      {hover !== null && data[hover] && (
        <div className="pointer-events-none absolute top-6 rounded-lg bg-navy px-2.5 py-1.5 text-[12px] text-white shadow-lg"
          style={{ left: `${Math.min(78, (x(hover) / W) * 100)}%` }}>
          <p className="font-semibold">{fmtDay(String(data[hover].date))}</p>
          {series.map((s) => <p key={s.key} className="flex items-center gap-1.5"><span className="size-2 rounded-full" style={{ background: s.color }} />{s.name}: {num(Number(data[hover][s.key]) || 0)}</p>)}
        </div>
      )}
    </div>
  );
}

export function BarList({ rows, color = CAT[0], format = num, onPick, empty = "No data in this range." }: {
  rows: { label: ReactNode; value: number; sub?: string; flag?: boolean; key?: string }[]; color?: string; format?: (n: number) => string;
  onPick?: (key: string) => void; empty?: string;
}) {
  if (!rows.length) return <p className="py-6 text-center text-[13px] text-slate">{empty}</p>;
  const max = Math.max(1, ...rows.map((r) => r.value));
  return (
    <ul className="flex flex-col gap-1.5">
      {rows.map((r, i) => {
        const body = (
          <>
            <span className="flex items-center justify-between gap-2 text-[12px]">
              <span className="min-w-0 truncate font-medium">{r.label}{r.sub && <span className="ml-1.5 text-slate">{r.sub}</span>}</span>
              <span className={`shrink-0 font-semibold tabular-nums ${r.flag ? "text-red-700" : ""}`}>{r.flag && "⚑ "}{format(r.value)}</span>
            </span>
            <span className="block h-2 rounded-r bg-slate-100">
              <span className="block h-full rounded-r" style={{ width: `${(r.value / max) * 100}%`, background: r.flag ? "#dc2626" : color }} />
            </span>
          </>
        );
        return (
          <li key={r.key ?? i}>
            {onPick && r.key ? <button type="button" onClick={() => onPick(r.key!)} className="flex w-full cursor-pointer flex-col gap-1 rounded px-1 py-0.5 text-left hover:bg-slate-50" title="Open matching rows">{body}</button>
              : <div className="flex flex-col gap-1 px-1 py-0.5">{body}</div>}
          </li>
        );
      })}
    </ul>
  );
}

export function Funnel({ steps }: { steps: { step: string; n: number; note?: string }[] }) {
  const top = Math.max(1, steps[0]?.n ?? 1);
  return (
    <ol className="flex flex-col gap-2">
      {steps.map((s, i) => {
        const prev = i ? steps[i - 1].n : s.n;
        const conv = prev ? Math.round((100 * s.n) / prev) : 0;
        return (
          <li key={s.step} className="flex items-center gap-3 text-[12px]">
            <span className="w-[120px] shrink-0 font-medium">{s.step}</span>
            <span className="relative h-7 flex-1 rounded bg-slate-50">
              <span className="absolute inset-y-0 left-0 rounded" style={{ width: `${Math.max(1.5, (s.n / top) * 100)}%`, background: SEQ[8 - Math.min(i, 5)] }} />
              <span className="absolute inset-y-0 left-2 flex items-center font-semibold tabular-nums" style={{ color: (s.n / top) > 0.25 ? "#fff" : "#101c38" }}>{num(s.n)}</span>
            </span>
            <span className="w-[86px] shrink-0 text-right text-slate tabular-nums" title={s.note}>{i ? (prev ? `${conv}% of prev` : "—") : ""}</span>
          </li>
        );
      })}
      {steps.find((s) => s.note) && <li className="text-[11px] text-slate">{steps.find((s) => s.note)!.note}</li>}
    </ol>
  );
}

const DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
export function Heatmap({ values }: { values: number[][] }) {
  const [tip, setTip] = useState<string | null>(null);
  const max = Math.max(0, ...values.flat());
  return (
    <div>
      <div className="overflow-x-auto">
        <div className="grid min-w-[560px] gap-[2px]" style={{ gridTemplateColumns: "36px repeat(24, 1fr)" }} onMouseLeave={() => setTip(null)}>
          <span />
          {Array.from({ length: 24 }, (_, h) => <span key={h} className="text-center text-[9px] text-slate">{h % 3 === 0 ? (h === 0 ? "12a" : h < 12 ? `${h}a` : h === 12 ? "12p" : `${h - 12}p`) : ""}</span>)}
          {values.map((row, d) => (
            <div key={d} className="contents">
              <span className="text-[10px] leading-[18px] text-slate">{DAYS[d]}</span>
              {row.map((v, h) => (
                <span key={h} className="h-[18px] rounded-[3px]" style={{ background: seq(v, max) }}
                  onMouseEnter={() => setTip(`${DAYS[d]} ${h}:00–${h + 1}:00 · ${num(v)} answers`)} />
              ))}
            </div>
          ))}
        </div>
      </div>
      <p className="mt-2 h-4 text-[12px] text-slate" aria-live="polite">{tip ?? "Hover a cell for the count. Darker = more answers."}</p>
    </div>
  );
}

export function Cohorts({ rows }: { rows: { week: string; size: number; weeks: (number | null)[] }[] }) {
  const n = Math.max(...rows.map((r) => r.weeks.length), 1);
  return (
    <div className="overflow-x-auto">
      <table className="w-full min-w-[520px] border-separate border-spacing-[2px] text-[11px]">
        <thead>
          <tr className="text-slate"><th className="text-left font-semibold">Joined week of</th><th className="font-semibold">Size</th>
            {Array.from({ length: n }, (_, i) => <th key={i} className="font-semibold">W{i}</th>)}</tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.week}>
              <td className="whitespace-nowrap pr-2">{fmtDay(r.week)}</td>
              <td className="text-center tabular-nums">{r.size}</td>
              {Array.from({ length: n }, (_, i) => {
                const v = r.weeks[i];
                const bg = v === null || v === undefined || !r.size ? "transparent" : seq(v, 100);
                return <td key={i} className="h-6 rounded-[3px] text-center tabular-nums" style={{ background: bg, color: inkOn(bg) }}
                  title={v === null || v === undefined ? "" : `${v}% active in week ${i}`}>{v === null || v === undefined || !r.size ? "" : `${v}%`}</td>;
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export function Stacked({ parts }: { parts: { label: string; n: number }[] }) {
  const total = parts.reduce((a, p) => a + p.n, 0);
  const colors = ["#e2e8f0", SEQ[3], SEQ[6], SEQ[8]];
  if (!total) return <p className="py-6 text-center text-[13px] text-slate">No skill records yet.</p>;
  return (
    <div className="flex flex-col gap-3">
      <div className="flex h-6 gap-[2px] overflow-hidden rounded-md">
        {parts.map((p, i) => p.n > 0 && <span key={p.label} title={`${p.label}: ${num(p.n)}`} style={{ width: `${(p.n / total) * 100}%`, background: colors[i] }} />)}
      </div>
      <ul className="grid grid-cols-2 gap-x-4 gap-y-1 text-[12px]">
        {parts.map((p, i) => (
          <li key={p.label} className="flex items-center gap-1.5"><span className="size-2.5 rounded-sm" style={{ background: colors[i] }} />{p.label}
            <span className="ml-auto font-semibold tabular-nums">{num(p.n)} <span className="font-normal text-slate">({Math.round((100 * p.n) / total)}%)</span></span></li>
        ))}
      </ul>
    </div>
  );
}
