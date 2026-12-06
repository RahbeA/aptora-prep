import type { Table } from "../../lib/learning";

/** A data table like the ones printed in test booklets. */
export function DataTable({ table, caption }: { table: NonNullable<Table>; caption?: string }) {
  return (
    <div className="overflow-x-auto">
      <table className="mt-4 border-collapse font-sans text-[15px]">
        {caption && <caption className="mb-1.5 text-left text-sm font-bold text-navy">{caption}</caption>}
        <thead>
          <tr>{table.headers.map((h) => <th key={h} scope="col" className="border border-slate-300 bg-slate-50 px-3 py-2 text-left font-semibold">{h}</th>)}</tr>
        </thead>
        <tbody>
          {table.rows.map((r, i) => (
            <tr key={i}>{r.map((c, j) => <td key={j} className="border border-slate-300 px-3 py-2 tabular-nums">{c}</td>)}</tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
