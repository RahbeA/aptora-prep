import { useState } from "react";
import { Badge, Failed, Loading, OpsShell, Panel, ReasonDialog } from "../../components/ops/ui";
import { useToast } from "../../components/ds/feedback";
import { useLoad } from "../../lib/courses";
import { num, ops, type FormsData, type FormUsage } from "../../lib/ops";

const LABEL: Record<FormUsage, string> = { assessment: "Full-length test", practice: "Practice bank" };
const HELP: Record<FormUsage, string> = {
  assessment: "Kept whole for full-length tests. Its questions never show up in practice, so a student meets them fresh on test day.",
  practice: "Split into the practice question bank by skill. Students can drill these questions, so don't use the form as a full-length test.",
};

type Pending = { codes: string[]; usage: FormUsage };

/** Which practice forms stay whole for full-length tests and which feed the practice bank. */
export default function OpsForms() {
  const { data, error, reload } = useLoad("ops-forms", ops.forms);
  const [state, setState] = useState<FormsData | null>(null);
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [pending, setPending] = useState<Pending | null>(null);
  const toast = useToast();
  const d = state ?? data;
  const forms = d?.forms ?? [];
  const count = (u: FormUsage) => forms.filter((f) => f.usage === u);
  const allOn = forms.length > 0 && selected.size === forms.length;
  const toggle = (code: string) =>
    setSelected((s) => {
      const n = new Set(s);
      if (n.has(code)) n.delete(code);
      else n.add(code);
      return n;
    });
  const answered = pending ? forms.filter((f) => pending.codes.includes(f.code) && f.answers > 0) : [];

  return (
    <OpsShell title="Test forms">
      <p className="-mt-2 max-w-[760px] text-[13px] text-slate">
        Decide what each practice form is for. New forms start as full-length tests. Every change asks for a reason and goes into the audit log.
      </p>
      {d && (
        <div className="grid gap-3 min-[800px]:grid-cols-2">
          {(["assessment", "practice"] as const).map((u) => (
            <Panel key={u}>
              <p className="text-[12px] font-bold uppercase tracking-wide text-slate">{LABEL[u]}</p>
              <p className="mt-1 font-display text-2xl font-extrabold">
                {count(u).length} form{count(u).length === 1 ? "" : "s"}
                <span className="ml-2 text-sm font-semibold text-slate">{num(count(u).reduce((n, f) => n + f.questions, 0))} questions</span>
              </p>
              <p className="mt-1 text-[13px] text-slate-600">{HELP[u]}</p>
            </Panel>
          ))}
        </div>
      )}
      <Panel
        pad={false}
        title="Forms"
        actions={selected.size > 0 && (
          <>
            <span className="text-[12px] font-semibold">{selected.size} selected</span>
            <button type="button" className="btn btn-secondary btn-sm" onClick={() => setPending({ codes: [...selected], usage: "assessment" })}>Make full-length tests</button>
            <button type="button" className="btn btn-secondary btn-sm" onClick={() => setPending({ codes: [...selected], usage: "practice" })}>Move to practice bank</button>
          </>
        )}
      >
        {error && <Failed onRetry={reload} />}
        {!d && !error && <Loading rows={8} />}
        {d && (
          <div className="overflow-x-auto">
            <table className="w-full text-[13px]">
              <thead className="border-b border-slate-100 text-left text-[12px] text-slate">
                <tr>
                  <th className="w-10 px-4 py-2.5">
                    <input type="checkbox" aria-label="Select all forms" checked={allOn} onChange={() => setSelected(allOn ? new Set() : new Set(forms.map((f) => f.code)))} />
                  </th>
                  <th className="px-2 py-2.5 font-semibold">Form</th>
                  <th className="px-2 py-2.5 font-semibold">Sections</th>
                  <th className="px-2 py-2.5 text-right font-semibold">Questions</th>
                  <th className="px-2 py-2.5 text-right font-semibold">Practice answers</th>
                  <th className="px-4 py-2.5 font-semibold">Used for</th>
                </tr>
              </thead>
              <tbody>
                {forms.map((f) => (
                  <tr key={f.code} className="border-b border-slate-100 last:border-0">
                    <td className="px-4 py-2.5">
                      <input type="checkbox" aria-label={`Select ${f.code}`} checked={selected.has(f.code)} onChange={() => toggle(f.code)} />
                    </td>
                    <td className="whitespace-nowrap px-2 py-2.5 font-bold">{f.exam.toUpperCase()} {f.code}</td>
                    <td className="px-2 py-2.5 text-slate-600">{f.sections.map((s) => `${s.name} ${s.questions}`).join(" · ")}</td>
                    <td className="px-2 py-2.5 text-right tabular-nums">{num(f.questions)}</td>
                    <td className="px-2 py-2.5 text-right tabular-nums">{f.answers ? num(f.answers) : <span className="text-slate">None</span>}</td>
                    <td className="px-4 py-2">
                      <div role="radiogroup" aria-label={`${f.code} used for`} className="inline-flex rounded-full border border-line bg-white p-0.5 text-[12px] font-semibold">
                        {(["assessment", "practice"] as const).map((u) => (
                          <button
                            key={u}
                            type="button"
                            role="radio"
                            aria-checked={f.usage === u}
                            onClick={() => f.usage !== u && setPending({ codes: [f.code], usage: u })}
                            className={`cursor-pointer whitespace-nowrap rounded-full px-3 py-1 ${f.usage === u ? (u === "practice" ? "bg-blue-deep text-white" : "bg-navy text-white") : "text-slate-600 hover:text-navy"}`}
                          >
                            {LABEL[u]}
                          </button>
                        ))}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            {forms.length === 0 && <p className="p-6 text-center text-[13px] text-slate">No forms loaded. Run <code>manage.py load_act_forms</code>.</p>}
          </div>
        )}
      </Panel>
      <ReasonDialog
        open={!!pending}
        title={pending ? `${pending.codes.length === 1 ? pending.codes[0] : `${pending.codes.length} forms`} → ${LABEL[pending.usage]}` : ""}
        cta={pending?.usage === "practice" ? "Move to practice bank" : "Make full-length test"}
        onClose={() => setPending(null)}
        changes={pending && (
          <>
            {HELP[pending.usage]}
            {pending.usage === "assessment" && answered.length > 0 && (
              <span className="mt-2 block">
                <Badge tone="amber">Heads up</Badge>{" "}
                Students have already practiced {answered.map((f) => f.code).join(", ")}. Their answers stay in their history, but those questions won't feel new on a full-length test.
              </span>
            )}
          </>
        )}
        onConfirm={async (reason) => {
          const r = await ops.setFormUsage(pending!.codes, pending!.usage, reason);
          setState(r);
          setSelected(new Set());
          toast.show({ tone: "dark", text: r.changed ? `${r.changed} form${r.changed === 1 ? "" : "s"} now ${LABEL[pending!.usage].toLowerCase()}` : "Nothing changed" });
        }}
      />
    </OpsShell>
  );
}
