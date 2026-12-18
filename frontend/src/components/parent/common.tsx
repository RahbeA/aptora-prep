import { Lock } from "lucide-react";
import type { ReactNode } from "react";
import { Link, useSearchParams } from "react-router";
import { useLoad } from "../../lib/courses";
import { familyApi, type Link as FamilyLink, type Shared } from "../../lib/family";
import { paths } from "../../routes";
import { FEATURE_TUTOR } from "../../lib/features";

/** The parent's connections, plus which connected student the page is about (?s=<link id>). */
export function useStudents() {
  const { data, error, reload } = useLoad("family-links", familyApi.links);
  const [params, setParams] = useSearchParams();
  const links = data?.links ?? [];
  const active = links.filter((l) => l.status === "active");
  const wanted = Number(params.get("s"));
  const current = active.find((l) => l.id === wanted) ?? active[0] ?? null;
  const pick = (id: number) => {
    const next = new URLSearchParams(params);
    next.set("s", String(id));
    setParams(next, { replace: true });
  };
  return { loaded: !!data, error, reload, links, active, current, pick };
}

export function StudentSwitcher({ links, current, pick }: { links: FamilyLink[]; current: FamilyLink | null; pick: (id: number) => void }) {
  const shown = links.filter((l) => l.status === "active" || l.status === "pending");
  if (shown.length < 2 && shown[0]?.status !== "pending") return null;
  return (
    <div className="flex flex-wrap gap-1.5" role="group" aria-label="Students">
      {shown.map((l) => {
        const ini = l.student?.initials ?? l.name.split(/\s+/).map((w) => w[0]).join("").slice(0, 2).toUpperCase();
        if (l.status !== "active") {
          return (
            <Link key={l.id} to={`${paths.parentSettings}#students`} className="inline-flex min-h-10 items-center gap-2 rounded-full border border-dashed border-slate-300 bg-white py-0 pl-1.5 pr-3.5 text-sm font-semibold text-slate">
              <span className="grid size-7 place-items-center rounded-full bg-slate-100 font-display text-xs font-extrabold">{ini}</span>{l.name} · invite sent
            </Link>
          );
        }
        const on = current?.id === l.id;
        return (
          <button key={l.id} type="button" aria-pressed={on} onClick={() => pick(l.id)}
            className={`inline-flex min-h-10 cursor-pointer items-center gap-2 rounded-full py-0 pl-1.5 pr-3.5 text-sm font-semibold ${on ? "bg-navy text-white" : "border border-line bg-white text-navy"}`}>
            <span className="grid size-7 place-items-center rounded-full bg-[#dbe8fe] font-display text-xs font-extrabold text-blue-deep">{ini}</span>{l.name}
          </button>
        );
      })}
    </div>
  );
}

export function NotShared({ what, name }: { what: string; name: string }) {
  return (
    <p className="flex items-start gap-2 text-sm leading-normal text-slate">
      <Lock className="mt-0.5 size-4 shrink-0" aria-hidden="true" />
      {name} isn't sharing {what.toLowerCase()}.
    </p>
  );
}

const lower = (s: string) => s.charAt(0).toLowerCase() + s.slice(1);
export const andList = (xs: string[]) => (xs.length <= 1 ? xs.join("") : `${xs.slice(0, -1).join(", ")} and ${xs[xs.length - 1]}`);

export function PrivacyNote({ name, shared }: { name: string; shared: Shared }) {
  return (
    <p className="flex items-start gap-2 text-[13px] leading-normal text-slate">
      <Lock className="mt-0.5 size-3.5 shrink-0" aria-hidden="true" />
      <span>
        {shared.on.length ? `${name} chose to share ${andList(shared.on.map(lower))}.` : `${name} isn't sharing anything right now.`}{" "}
        {FEATURE_TUTOR ? "Ask Ace chats, notes" : "Notes"} and individual answers stay private.
      </span>
    </p>
  );
}

export function NoStudent({ children }: { children?: ReactNode }) {
  return (
    <div className="flex flex-col items-start gap-3 rounded-[20px] border border-line bg-white p-6">
      <h2 className="text-xl font-extrabold">No student connected yet</h2>
      <p className="max-w-[520px] text-slate">Invite your student by email. Once they accept and choose what to share, their progress shows up here.</p>
      {children}
      <Link to={paths.parentOnboarding} className="btn btn-primary">Invite your student</Link>
    </div>
  );
}
