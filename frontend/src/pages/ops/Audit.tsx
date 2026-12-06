import { AlertTriangle, ChevronDown, ChevronRight, Download, Pin, Save, Search, X } from "lucide-react";
import { useState } from "react";
import { useSearchParams } from "react-router";
import { Badge, Empty, Failed, field, inputCls, Loading, OpsShell, Panel } from "../../components/ops/ui";
import { useToast } from "../../components/ds/feedback";
import { useLoad } from "../../lib/courses";
import { device, num, ops, when, type AuditItem } from "../../lib/ops";

const KEYS = ["q", "actor_type", "action", "target_type", "target_id", "from", "to", "risk", "actor"] as const;

export default function OpsAudit() {
  const [params, setParams] = useSearchParams();
  const toast = useToast();
  const query: Record<string, string> = {};
  KEYS.forEach((k) => params.get(k) && (query[k] = params.get(k)!));
  const [page, setPage] = useState(1);
  const [tick, setTick] = useState(0);
  const [text, setText] = useState(query.q ?? "");
  const { data, error, reload } = useLoad(`ops-audit:${JSON.stringify(query)}:${page}:${tick}`, () => ops.audit({ ...query, page: String(page) }));
  const set = (k: string, v: string) => {
    const next = new URLSearchParams(params);
    if (v) next.set(k, v);
    else next.delete(k);
    setParams(next, { replace: true });
    setPage(1);
  };
  const [naming, setNaming] = useState<string | null>(null);
  const saveCurrent = async () => {
    if (!naming?.trim()) return;
    try {
      await ops.saveSearch(naming.trim(), query);
      setNaming(null);
      setTick(tick + 1);
      toast.show({ tone: "dark", text: "Search saved" });
    } catch {
      toast.show({ tone: "dark", text: "Couldn't save the search." });
    }
  };

  return (
    <OpsShell title="Audit log" wide actions={
      <>
        {naming === null ? (
          <button type="button" onClick={() => setNaming("")} disabled={!Object.keys(query).length} className="btn btn-secondary btn-sm disabled:opacity-50"><Save className="size-3.5" />Save search</button>
        ) : (
          <form className="flex items-center gap-1.5" onSubmit={(e) => { e.preventDefault(); void saveCurrent(); }}>
            <input autoFocus value={naming} onChange={(e) => setNaming(e.target.value)} placeholder="Name this search" aria-label="Search name" className={`${inputCls} w-[170px]`} />
            <button type="submit" className="btn btn-primary btn-sm">Save</button>
            <button type="button" onClick={() => setNaming(null)} aria-label="Cancel" className="cursor-pointer p-1 text-slate"><X className="size-4" /></button>
          </form>
        )}
        <a href={ops.auditCsvUrl(query)} className="btn btn-secondary btn-sm"><Download className="size-3.5" />CSV</a>
      </>}>
      <p className="-mt-2 text-[13px] text-slate">Append-only. Entries can't be edited or deleted from anywhere, including here.</p>
      <div className="flex flex-col gap-2 rounded-2xl border border-line bg-white p-3">
        <form className="flex items-center gap-2" onSubmit={(e) => { e.preventDefault(); set("q", text.trim()); }}>
          <label className="flex h-10 flex-1 items-center gap-2 rounded-[10px] border border-slate-300 px-3 focus-within:border-blue-deep">
            <Search className="size-4 text-slate" aria-hidden="true" />
            <input value={text} onChange={(e) => setText(e.target.value)} placeholder="Search actions, people, targets, reasons, entry #" aria-label="Search the audit log" className="flex-1 bg-transparent text-sm outline-none" />
            {text && <button type="button" aria-label="Clear" onClick={() => { setText(""); set("q", ""); }} className="cursor-pointer text-slate"><X className="size-4" /></button>}
          </label>
          <button type="submit" className="btn btn-primary btn-sm">Search</button>
        </form>
        <div className="flex flex-wrap items-end gap-2">
          <label className={field}>Actor
            <select value={query.actor_type ?? ""} onChange={(e) => set("actor_type", e.target.value)} className={inputCls}>
              <option value="">Anyone</option><option value="admin">Admins</option><option value="system">System</option><option value="user">Users</option>
            </select>
          </label>
          <label className={field}>Action
            <select value={query.action ?? ""} onChange={(e) => set("action", e.target.value)} className={inputCls}>
              <option value="">All actions</option>{data?.facets.actions.map((a) => <option key={a} value={a}>{a}.*</option>)}
            </select>
          </label>
          <label className={field}>Target
            <select value={query.target_type ?? ""} onChange={(e) => set("target_type", e.target.value)} className={inputCls}>
              <option value="">All targets</option>{data?.facets.target_types.map((a) => <option key={a} value={a}>{a}</option>)}
            </select>
          </label>
          <label className={field}>From<input type="date" value={query.from ?? ""} onChange={(e) => set("from", e.target.value)} className={inputCls} /></label>
          <label className={field}>To<input type="date" value={query.to ?? ""} onChange={(e) => set("to", e.target.value)} className={inputCls} /></label>
          <label className="flex h-9 items-center gap-2 text-[13px] font-semibold"><input type="checkbox" checked={query.risk === "1"} onChange={(e) => set("risk", e.target.checked ? "1" : "")} className="accent-red-600" />High-risk only</label>
          {Object.keys(query).length > 0 && <button type="button" onClick={() => { setParams({}, { replace: true }); setText(""); }} className="h-9 text-[13px] font-semibold text-slate">Clear filters</button>}
        </div>
        {data && data.saved.length > 0 && (
          <div className="flex flex-wrap items-center gap-1.5 border-t border-slate-100 pt-2">
            <span className="text-[12px] font-semibold text-slate">Saved:</span>
            {data.saved.map((s) => (
              <span key={s.id} className="inline-flex items-center rounded-full border border-line bg-slate-50 text-[12px]">
                <button type="button" onClick={() => { setParams(new URLSearchParams(s.query), { replace: true }); setText(s.query.q ?? ""); }} className="cursor-pointer py-1 pl-2.5 pr-1 font-semibold">{s.name}</button>
                <button type="button" aria-label={`Delete ${s.name}`} onClick={async () => { await ops.deleteSearch(s.id); setTick(tick + 1); }} className="cursor-pointer py-1 pl-1 pr-2 text-slate"><X className="size-3" /></button>
              </span>
            ))}
          </div>
        )}
      </div>

      {data && data.pinned.length > 0 && (
        <Panel title={<span className="flex items-center gap-1.5"><Pin className="size-3.5" />Pinned</span>} pad={false}>
          {data.pinned.map((e) => <Entry key={e.id} e={e} onPin={() => setTick(tick + 1)} />)}
        </Panel>
      )}

      <Panel title={data ? `${num(data.total)} entries` : "Entries"} pad={false}>
        {error ? <Failed onRetry={reload} /> : !data ? <Loading rows={10} /> : !data.items.length ? <Empty title="No matching entries" body="Try a wider date range or fewer filters." />
          : data.items.map((e) => <Entry key={e.id} e={e} onPin={() => setTick(tick + 1)} />)}
        {data && data.pages > 1 && (
          <div className="flex items-center justify-between border-t border-line px-3 py-2 text-[12px] text-slate">
            <span>Page {data.page} of {data.pages}</span>
            <span className="flex gap-1.5">
              <button type="button" disabled={page <= 1} onClick={() => setPage(page - 1)} className="cursor-pointer rounded-md border border-line px-2.5 py-1 disabled:opacity-40">Previous</button>
              <button type="button" disabled={page >= data.pages} onClick={() => setPage(page + 1)} className="cursor-pointer rounded-md border border-line px-2.5 py-1 disabled:opacity-40">Next</button>
            </span>
          </div>
        )}
      </Panel>
    </OpsShell>
  );
}

function Entry({ e, onPin }: { e: AuditItem; onPin: () => void }) {
  const [open, setOpen] = useState(false);
  const [pinned, setPinned] = useState(e.pinned);
  return (
    <div className={`border-b border-slate-100 last:border-0 ${e.risk ? "border-l-[3px] border-l-red-500" : "border-l-[3px] border-l-transparent"}`}>
      <div className="flex items-center gap-2 px-3 py-2 text-[13px] max-[700px]:flex-wrap">
        <button type="button" onClick={() => setOpen(!open)} aria-expanded={open} aria-label="Details" className="cursor-pointer rounded p-0.5 text-slate hover:bg-slate-100">
          {open ? <ChevronDown className="size-4" /> : <ChevronRight className="size-4" />}
        </button>
        <span className="w-[118px] shrink-0 tabular-nums text-slate">{when(e.at)}</span>
        {e.risk && <AlertTriangle className="size-4 shrink-0 text-red-600" aria-label="High risk" />}
        <code className="shrink-0 font-semibold">{e.action}</code>
        <span className="min-w-0 flex-1 truncate">{e.target && <><span className="text-slate">{e.target_type}</span> {e.target}</>}</span>
        <Badge tone={e.actor_type === "admin" ? "navy" : e.actor_type === "system" ? "gray" : "blue"}>{e.actor_type}</Badge>
        <span className="max-w-[200px] truncate text-slate">{e.actor}</span>
        <button type="button" aria-pressed={pinned} aria-label={pinned ? "Unpin" : "Pin"} title={pinned ? "Unpin" : "Pin"}
          onClick={async () => { const r = await ops.pin(e.id); setPinned(r.pinned); onPin(); }}
          className={`cursor-pointer rounded p-1 ${pinned ? "text-blue-deep" : "text-slate-300 hover:text-slate"}`}><Pin className="size-3.5" fill={pinned ? "currentColor" : "none"} /></button>
      </div>
      {open && (
        <div className="flex flex-col gap-2 bg-slate-50 px-10 py-3 text-[13px]">
          <p className="flex flex-wrap gap-x-5 gap-y-1 text-slate-600">
            <span>Entry #{e.id}</span><span>IP {e.ip ?? "—"}</span><span>{device(e.device)}</span>{e.target_id && <span>Target id {e.target_id}</span>}
          </p>
          {e.reason && <p><span className="font-semibold">Reason:</span> {e.reason}</p>}
          <Diff before={e.before} after={e.after} />
        </div>
      )}
    </div>
  );
}

function Diff({ before, after }: { before: unknown; after: unknown }) {
  if (before == null && after == null) return <p className="text-slate">No field changes recorded.</p>;
  const b = (before && typeof before === "object" ? before : {}) as Record<string, unknown>;
  const a = (after && typeof after === "object" ? after : {}) as Record<string, unknown>;
  const keys = [...new Set([...Object.keys(b), ...Object.keys(a)])];
  const show = (v: unknown) => (v === undefined ? "—" : typeof v === "string" ? v : JSON.stringify(v));
  const changed = keys.filter((k) => JSON.stringify(b[k]) !== JSON.stringify(a[k]));
  const rows = changed.length ? changed : keys;
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left text-[12px]">
        <thead><tr className="text-slate"><th className="py-1 pr-3 font-semibold">Field</th><th className="py-1 pr-3 font-semibold">Before</th><th className="py-1 font-semibold">After</th></tr></thead>
        <tbody>
          {rows.map((k) => (
            <tr key={k} className="align-top">
              <td className="py-1 pr-3 font-mono">{k}</td>
              <td className="max-w-[380px] whitespace-pre-wrap break-words py-1 pr-3 text-red-700">{before == null ? "—" : show(b[k])}</td>
              <td className="max-w-[380px] whitespace-pre-wrap break-words py-1 text-green-700">{after == null ? "—" : show(a[k])}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
