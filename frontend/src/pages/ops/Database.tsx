import { ArrowDown, ArrowUp, Columns3, Download, Eye, Filter as FilterIcon, Lock, Plus, X } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router";
import { Badge, Empty, Failed, inputCls, Loading, OpsShell, Panel, ReasonDialog } from "../../components/ops/ui";
import { useLoad } from "../../lib/courses";
import { num, ops, useAdmin, when, type Field, type Filter, type FkCell, type Row, type TableInfo } from "../../lib/ops";

const OPS_BY_TYPE: Record<string, [string, string][]> = {
  text: [["contains", "contains"], ["eq", "is"], ["ne", "is not"], ["isnull", "is empty"]],
  number: [["eq", "="], ["ne", "≠"], ["gt", ">"], ["gte", "≥"], ["lt", "<"], ["lte", "≤"], ["isnull", "is empty"]],
  datetime: [["gte", "on or after"], ["lt", "before"], ["isnull", "is empty"]],
  date: [["eq", "on"], ["gte", "on or after"], ["lt", "before"]],
  bool: [["eq", "is"]],
  fk: [["eq", "id is"], ["isnull", "is empty"]],
  json: [["isnull", "is empty"]],
};

export default function OpsDatabase() {
  const { table = "users" } = useParams();
  const { data, error, reload } = useLoad("ops-tables", ops.tables);
  const tables = useMemo(() => data?.groups.flatMap((g) => g.tables) ?? [], [data]);
  const info = tables.find((t) => t.key === table);
  return (
    <OpsShell title="Database" wide>
      <p className="-mt-2 text-[13px] text-slate">Read-only. Changes happen on the Content and Control pages so each one is deliberate and audited.</p>
      <div className="flex flex-col gap-3 min-[1000px]:flex-row min-[1000px]:items-start">
        <nav aria-label="Tables" className="flex shrink-0 gap-3 overflow-x-auto rounded-2xl border border-line bg-white p-2 min-[1000px]:sticky min-[1000px]:top-[72px] min-[1000px]:w-[210px] min-[1000px]:flex-col min-[1000px]:gap-2">
          {error && <Failed onRetry={reload} />}
          {data?.groups.map((g) => (
            <div key={g.group} className="flex shrink-0 flex-col">
              <p className="px-2 pb-1 pt-1.5 text-[10px] font-bold uppercase tracking-[0.08em] text-slate-400">{g.group}</p>
              {g.tables.map((t) => (
                <Link key={t.key} to={`/ops/database/${t.key}`} aria-current={t.key === table ? "page" : undefined}
                  className={`flex items-center justify-between gap-2 whitespace-nowrap rounded-lg px-2 py-1.5 text-[13px] ${t.key === table ? "bg-sky font-semibold text-blue-deep" : "text-slate-700 hover:bg-slate-50"}`}>
                  {t.label}<span className="text-[11px] tabular-nums text-slate-400">{num(t.count)}</span>
                </Link>
              ))}
            </div>
          ))}
        </nav>
        <div className="min-w-0 flex-1">
          {info ? <TableBrowser key={info.key} info={info} /> : data && <Panel><Empty title="Unknown table" body="Pick a table on the left." /></Panel>}
          {!data && !error && <Panel pad={false}><Loading rows={10} /></Panel>}
        </div>
      </div>
    </OpsShell>
  );
}

function TableBrowser({ info }: { info: TableInfo }) {
  const [params, setParams] = useSearchParams();
  const nav = useNavigate();
  const filters: Filter[] = useMemo(() => {
    try {
      return JSON.parse(params.get("filters") || "[]");
    } catch {
      return [];
    }
  }, [params]);
  const [cols, setCols] = useState<string[]>(info.default);
  const [sort, setSort] = useState("-pk");
  const [page, setPage] = useState(1);
  const [colsOpen, setColsOpen] = useState(false);
  const [filterOpen, setFilterOpen] = useState(filters.length > 0);
  const [exporting, setExporting] = useState(false);
  const [rowId, setRowId] = useState<number | null>(Number(params.get("row")) || null);
  const query = { filters: JSON.stringify(filters), sort, page, cols: cols.join(",") };
  const { data, error, reload } = useLoad(`ops-table:${info.key}:${JSON.stringify(query)}`, () => ops.table(info.key, query));
  const setFilters = (f: Filter[]) => {
    const next = new URLSearchParams(params);
    if (f.length) next.set("filters", JSON.stringify(f));
    else next.delete("filters");
    setParams(next, { replace: true });
    setPage(1);
  };
  const fieldOf = (n: string) => info.fields.find((f) => f.name === n);
  const open = (r: Row) => (info.key === "users" ? nav(`/ops/database/users/${r._id}`) : setRowId(r._id));

  return (
    <div className="flex flex-col gap-3">
      <div className="flex flex-wrap items-center gap-2">
        <h2 className="mr-auto text-lg font-extrabold">{info.label} <span className="text-sm font-semibold text-slate">{data ? `${num(data.total)} rows` : ""}</span></h2>
        <button type="button" onClick={() => setFilterOpen(!filterOpen)} aria-expanded={filterOpen} className="btn btn-secondary btn-sm"><FilterIcon className="size-3.5" />Filter{filters.length ? ` (${filters.length})` : ""}</button>
        <div className="relative">
          <button type="button" onClick={() => setColsOpen(!colsOpen)} aria-expanded={colsOpen} className="btn btn-secondary btn-sm"><Columns3 className="size-3.5" />Columns</button>
          {colsOpen && (
            <div className="absolute right-0 z-20 mt-1 max-h-[340px] w-[220px] overflow-auto rounded-xl border border-line bg-white p-2 shadow-xl">
              {info.fields.map((f) => (
                <label key={f.name} className="flex items-center gap-2 rounded px-1.5 py-1 text-[13px] hover:bg-slate-50">
                  <input type="checkbox" checked={cols.includes(f.name)} className="accent-blue-deep"
                    onChange={(e) => setCols(e.target.checked ? info.fields.map((x) => x.name).filter((x) => x === f.name || cols.includes(x)) : cols.filter((c) => c !== f.name))} />
                  {f.name}{f.private && <Lock className="size-3 text-slate-400" aria-label="private" />}
                </label>
              ))}
            </div>
          )}
        </div>
        <button type="button" onClick={() => setExporting(true)} className="btn btn-secondary btn-sm"><Download className="size-3.5" />CSV</button>
      </div>

      {filterOpen && <FilterBuilder fields={info.fields} filters={filters} onChange={setFilters} />}

      <Panel pad={false}>
        {error ? <Failed onRetry={reload} /> : !data ? <Loading rows={10} /> : !data.rows.length ? (
          <Empty title="No rows" body={filters.length ? "Nothing matches these filters." : "This table is empty."} />
        ) : (
          <div className="max-h-[calc(100svh-260px)] overflow-auto">
            <table className="ops-table w-full text-left text-[13px]">
              <thead className="sticky top-0 z-10 bg-slate-50">
                <tr>
                  {cols.map((c) => {
                    const on = sort.replace("-", "") === c;
                    return (
                      <th key={c} className="whitespace-nowrap border-b border-line px-3 py-2 font-semibold text-slate-600">
                        <button type="button" onClick={() => setSort(on && !sort.startsWith("-") ? `-${c}` : c)} className="flex cursor-pointer items-center gap-1">
                          {c}{fieldOf(c)?.private && <Lock className="size-3 text-slate-400" aria-label="private" />}
                          {on && (sort.startsWith("-") ? <ArrowDown className="size-3" /> : <ArrowUp className="size-3" />)}
                        </button>
                      </th>
                    );
                  })}
                </tr>
              </thead>
              <tbody>
                {data.rows.map((r) => (
                  <tr key={r._id} onClick={() => open(r)} className="cursor-pointer hover:bg-sky/60">
                    {cols.map((c) => <td key={c} className="max-w-[280px] truncate border-b border-slate-100 px-3 py-1.5"><Cell v={r[c]} f={fieldOf(c)} /></td>)}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        {data && data.pages > 1 && (
          <div className="flex items-center justify-between border-t border-line px-3 py-2 text-[12px] text-slate">
            <span>Page {data.page} of {data.pages}</span>
            <span className="flex gap-1.5">
              <button type="button" disabled={page <= 1} onClick={() => setPage(page - 1)} className="cursor-pointer rounded-md border border-line px-2.5 py-1 disabled:cursor-default disabled:opacity-40">Previous</button>
              <button type="button" disabled={page >= data.pages} onClick={() => setPage(page + 1)} className="cursor-pointer rounded-md border border-line px-2.5 py-1 disabled:cursor-default disabled:opacity-40">Next</button>
            </span>
          </div>
        )}
      </Panel>

      {rowId !== null && <RowPanel table={info.key} id={rowId} onClose={() => setRowId(null)} />}
      <ReasonDialog open={exporting} title={`Export ${info.label} as CSV`} cta="Download CSV" onClose={() => setExporting(false)}
        changes={<>Exports up to 50,000 rows{filters.length ? " matching your filters" : ""}. Private fields stay masked and emails stay partly hidden.</>}
        onConfirm={async (reason) => {
          window.location.href = ops.tableCsvUrl(info.key, { ...query, reason });
        }} />
    </div>
  );
}

function Cell({ v, f }: { v: unknown; f?: Field }) {
  if (v === null || v === undefined || v === "") return <span className="text-slate-300">—</span>;
  if (typeof v === "string" && v.startsWith("•••• private")) return <span className="inline-flex items-center gap-1 text-slate-400"><Lock className="size-3" />private</span>;
  if (f?.type === "fk" && typeof v === "object") {
    const fk = v as FkCell;
    return <span className="text-blue-deep">{fk.label} <span className="text-slate-400">#{fk.id}</span></span>;
  }
  if (typeof v === "boolean") return <Badge tone={v ? "green" : "gray"}>{v ? "yes" : "no"}</Badge>;
  if (f?.type === "datetime") return <span className="tabular-nums">{when(String(v))}</span>;
  if (typeof v === "object") return <code className="text-[11px] text-slate-600">{JSON.stringify(v).slice(0, 80)}</code>;
  return <>{String(v)}</>;
}

function FilterBuilder({ fields, filters, onChange }: { fields: Field[]; filters: Filter[]; onChange: (f: Filter[]) => void }) {
  const usable = fields.filter((f) => !f.private);
  const [draft, setDraft] = useState<Filter[]>(filters.length ? filters : [{ field: usable[0]?.name ?? "id", op: "eq", value: "" }]);
  useEffect(() => setDraft(filters.length ? filters : [{ field: usable[0]?.name ?? "id", op: "eq", value: "" }]), [filters]); // eslint-disable-line react-hooks/exhaustive-deps
  const typeOf = (n: string) => usable.find((f) => f.name === n)?.type ?? "text";
  return (
    <div className="flex flex-col gap-2 rounded-2xl border border-line bg-white p-3">
      {draft.map((f, i) => {
        const t = typeOf(f.field);
        const opsList = OPS_BY_TYPE[t] ?? OPS_BY_TYPE.text;
        const upd = (p: Partial<Filter>) => setDraft(draft.map((x, j) => (j === i ? { ...x, ...p } : x)));
        return (
          <div key={i} className="flex flex-wrap items-center gap-2">
            <select aria-label="Field" value={f.field} onChange={(e) => upd({ field: e.target.value, op: (OPS_BY_TYPE[typeOf(e.target.value)] ?? OPS_BY_TYPE.text)[0][0], value: "" })} className={inputCls}>
              {usable.map((x) => <option key={x.name} value={x.name}>{x.name}</option>)}
            </select>
            <select aria-label="Operator" value={f.op} onChange={(e) => upd({ op: e.target.value })} className={inputCls}>
              {opsList.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
            </select>
            {f.op === "isnull" || t === "bool" ? (
              <select aria-label="Value" value={f.value || "true"} onChange={(e) => upd({ value: e.target.value })} className={inputCls}>
                <option value="true">{f.op === "isnull" ? "yes" : "true"}</option><option value="false">{f.op === "isnull" ? "no" : "false"}</option>
              </select>
            ) : (
              <input aria-label="Value" value={f.value} onChange={(e) => upd({ value: e.target.value })} type={t === "date" || t === "datetime" ? "date" : t === "number" || t === "fk" ? "number" : "text"}
                className={`${inputCls} w-[180px]`} onKeyDown={(e) => e.key === "Enter" && onChange(draft)} />
            )}
            <button type="button" aria-label="Remove filter" onClick={() => setDraft(draft.filter((_, j) => j !== i))} className="cursor-pointer rounded-md p-1 text-slate hover:bg-slate-100"><X className="size-4" /></button>
          </div>
        );
      })}
      <div className="flex flex-wrap gap-2">
        <button type="button" onClick={() => setDraft([...draft, { field: usable[0]?.name ?? "id", op: "eq", value: "" }])} className="btn btn-secondary btn-sm"><Plus className="size-3.5" />Add condition</button>
        <button type="button" onClick={() => onChange(draft.filter((f) => f.op === "isnull" || f.value !== "" || typeOf(f.field) === "bool"))} className="btn btn-primary btn-sm">Apply</button>
        {filters.length > 0 && <button type="button" onClick={() => onChange([])} className="text-[13px] font-semibold text-slate">Clear all</button>}
        <span className="ml-auto self-center text-[12px] text-slate">Private fields can't be filtered.</span>
      </div>
    </div>
  );
}

export function RowPanel({ table, id, onClose }: { table: string; id: number; onClose: () => void }) {
  const { admin } = useAdmin();
  const [tick, setTick] = useState(0);
  const { data, error, reload } = useLoad(`ops-row:${table}:${id}:${tick}`, () => ops.row(table, id));
  const [revealing, setRevealing] = useState(false);
  useEffect(() => {
    const k = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", k);
    return () => window.removeEventListener("keydown", k);
  }, [onClose]);
  const masked = data && data.private.length > 0 && !data.row._revealed;
  return (
    <div className="fixed inset-0 z-50 flex justify-end" role="dialog" aria-modal="true" aria-label={`${table} #${id}`}>
      <button type="button" aria-label="Close" className="absolute inset-0 bg-navy/30" onClick={onClose} />
      <aside className="relative flex h-full w-full max-w-[520px] flex-col overflow-y-auto bg-white shadow-2xl">
        <div className="sticky top-0 flex items-center justify-between border-b border-line bg-white px-4 py-3">
          <h2 className="font-sans text-[15px] font-bold">{table} <span className="text-slate">#{id}</span></h2>
          <button type="button" onClick={onClose} aria-label="Close" className="cursor-pointer rounded-md p-1.5 text-slate hover:bg-slate-100"><X className="size-4" /></button>
        </div>
        {error && <Failed onRetry={reload} />}
        {!data && !error && <Loading rows={10} />}
        {data && (
          <div className="flex flex-col gap-4 p-4">
            {masked && (
              <div className="flex items-start gap-2 rounded-xl border border-amber-200 bg-amber-50 p-3 text-[13px]">
                <Lock className="mt-0.5 size-4 shrink-0 text-amber-700" />
                <span className="flex-1">Private fields ({data.private.join(", ")}) are hidden. Revealing needs a reason, is logged, and lasts 15 minutes.</span>
                {admin?.role === "owner" ? <button type="button" onClick={() => setRevealing(true)} className="btn btn-secondary btn-sm"><Eye className="size-3.5" />Reveal</button>
                  : <span className="text-[12px] font-semibold text-amber-800">Owners only</span>}
              </div>
            )}
            <dl className="grid grid-cols-[minmax(110px,max-content)_1fr] gap-x-4 gap-y-1.5 text-[13px]">
              {Object.entries(data.row).filter(([k]) => !k.startsWith("_")).map(([k, v]) => (
                <div key={k} className="contents">
                  <dt className="font-semibold text-slate-600">{k}</dt>
                  <dd className="min-w-0 break-words">
                    {v && typeof v === "object" && "table" in (v as object) && (v as FkCell).table
                      ? <Link to={(v as FkCell).table === "users" ? `/ops/database/users/${(v as FkCell).id}` : `/ops/database/${(v as FkCell).table}?row=${(v as FkCell).id}`} className="text-blue-deep">{(v as FkCell).label} #{(v as FkCell).id}</Link>
                      : typeof v === "object" && v !== null ? <pre className="max-h-[200px] overflow-auto rounded-lg bg-slate-50 p-2 text-[11px]">{JSON.stringify(v, null, 2)}</pre>
                        : <Cell v={v} />}
                  </dd>
                </div>
              ))}
            </dl>
            {data.messages && (
              <div className="flex flex-col gap-2">
                <h3 className="font-sans text-[13px] font-bold">Messages</h3>
                {data.messages.map((m, i) => <p key={i} className={`rounded-lg p-2 text-[13px] ${m.role === "user" ? "bg-sky" : "bg-slate-50"}`}><strong>{m.role === "user" ? "Student" : "Ace"}:</strong> {m.text.startsWith("•••• private") ? "private" : m.text}</p>)}
              </div>
            )}
            {data.related.length > 0 && (
              <div className="flex flex-col gap-1.5">
                <h3 className="font-sans text-[13px] font-bold">Related records</h3>
                {data.related.map((r) => (
                  <Link key={r.table + r.field} to={`/ops/database/${r.table}?filters=${encodeURIComponent(JSON.stringify([{ field: r.field, op: "eq", value: String(id) }]))}`}
                    className="flex justify-between rounded-lg border border-line px-3 py-2 text-[13px] hover:bg-slate-50" onClick={onClose}>
                    <span>{r.label} <span className="text-slate">by {r.field}</span></span><span className="font-semibold tabular-nums">{num(r.count)}</span>
                  </Link>
                ))}
              </div>
            )}
          </div>
        )}
      </aside>
      <ReasonDialog open={revealing} title="Reveal private data" cta="Reveal for 15 minutes" onClose={() => setRevealing(false)}
        changes={<>You'll see the private fields of <strong>{table} #{id}</strong> for 15 minutes. This is written to the audit log with your reason, and other admins who turned on alerts get an email.</>}
        onConfirm={async (reason) => {
          await ops.reveal(table, id, reason);
          setTick(tick + 1);
        }} />
    </div>
  );
}
