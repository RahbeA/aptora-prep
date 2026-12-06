import {
  Award, Bell, Calendar, ClipboardCheck, Clock, Flame, RotateCcw, Settings, Trophy, UserCheck, Users, UserX, Zap, type LucideIcon,
} from "lucide-react";
import { useState } from "react";
import { Link, useNavigate } from "react-router";
import { Ace } from "../../components/Ace";
import { AppShell } from "../../components/app/AppShell";
import { CardSkeleton, ErrorState, useToast } from "../../components/ds/feedback";
import { useTitle } from "../../components/learn/bits";
import { accountApi, publishUnread, type Notice } from "../../lib/account";
import { useLoad } from "../../lib/courses";
import { loadSummary } from "../../lib/learning";
import { paths } from "../../routes";

const ICONS: Record<string, LucideIcon> = {
  flame: Flame, trophy: Trophy, "rotate-ccw": RotateCcw, award: Award, calendar: Calendar, users: Users, clock: Clock, zap: Zap,
  "user-check": UserCheck, "user-x": UserX, "clipboard-check": ClipboardCheck, bell: Bell,
};
const TONES: Record<string, [string, string]> = {
  flame: ["#fffaf0", "#ea8a0c"], trophy: ["#101c38", "#fbbf24"], "rotate-ccw": ["#fef2f2", "#dc2626"], award: ["#f0f6ff", "#2563eb"],
  zap: ["#f0f6ff", "#2563eb"], clock: ["#f0f6ff", "#2563eb"], "user-check": ["#f0fdf4", "#16a34a"], "clipboard-check": ["#f0f6ff", "#2563eb"],
};

type Filter = "All" | "Unread" | "Reminders" | "Achievements" | "Account";

function groupOf(date: string) {
  const d = new Date(`${date}T12:00:00`);
  const today = new Date();
  today.setHours(12, 0, 0, 0);
  const days = Math.round((today.getTime() - d.getTime()) / 86400000);
  return days <= 0 ? "Today" : days === 1 ? "Yesterday" : days < 7 ? "This week" : "Earlier";
}

function when(n: Notice) {
  const at = new Date(n.at);
  const mins = Math.round((Date.now() - at.getTime()) / 60000);
  if (mins < 1) return "now";
  if (mins < 60) return `${mins}m ago`;
  if (groupOf(n.date) === "Today") return `${Math.round(mins / 60)}h ago`;
  if (groupOf(n.date) === "Earlier") return at.toLocaleDateString("en-US", { month: "short", day: "numeric" });
  return at.toLocaleDateString("en-US", { weekday: "short" });
}

export default function NotificationsPage({ role }: { role: "student" | "parent" }) {
  useTitle("Notifications");
  return (
    <AppShell role={role}>
      <Body role={role} />
    </AppShell>
  );
}

function Body({ role }: { role: "student" | "parent" }) {
  const { data, error, reload } = useLoad(`notices:${role}`, accountApi.notifications);
  const [read, setRead] = useState<Set<number>>(new Set());
  const [filter, setFilter] = useState<Filter>("All");
  const nav = useNavigate();
  const toast = useToast();
  const settings = role === "parent" ? `${paths.parentSettings}#notifications` : `${paths.settings}#notifications`;

  const sync = (unread: number) => (role === "parent" ? publishUnread(unread) : void loadSummary(true));
  const items = (data?.items ?? []).map((n) => ({ ...n, unread: n.unread && !read.has(n.id) }));
  const filters: Filter[] = role === "parent" ? ["All", "Unread"] : ["All", "Unread", "Reminders", "Achievements", "Account"];
  const shown = items.filter((n) =>
    filter === "All" ? true : filter === "Unread" ? n.unread : filter === "Reminders" ? n.category === "reminder" : filter === "Achievements" ? n.category === "achievement" : n.category === "account");
  const groups = ["Today", "Yesterday", "This week", "Earlier"].map((g) => ({ g, items: shown.filter((n) => groupOf(n.date) === g) })).filter((x) => x.items.length);

  const open = async (n: Notice) => {
    if (n.unread) {
      setRead(new Set(read).add(n.id));
      accountApi.read({ ids: [n.id] }).then((r) => sync(r.unread)).catch(() => {});
    }
    if (n.href) nav(n.href);
  };
  const markAll = async () => {
    setRead(new Set(items.map((n) => n.id)));
    try {
      sync((await accountApi.read({ all: true })).unread);
    } catch {
      toast.show({ tone: "dark", text: "Couldn't mark them as read. Try again." });
    }
  };

  return (
    <div className="flex max-w-[860px] flex-col gap-[18px]">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <h1 className="text-[34px] font-extrabold tracking-[-0.025em]">Notifications</h1>
        <div className="flex gap-2">
          <button type="button" onClick={markAll} disabled={!items.some((n) => n.unread)} className="cursor-pointer rounded-[10px] border border-line bg-white px-3 py-2 text-[13px] font-semibold text-navy disabled:cursor-default disabled:text-slate-400">Mark all as read</button>
          <Link to={settings} aria-label="Notification settings" className="flex rounded-[10px] border border-line bg-white px-2.5 py-2 text-slate-600 hover:text-navy"><Settings className="size-4" aria-hidden="true" /></Link>
        </div>
      </div>
      <div className="flex flex-wrap gap-1.5" role="group" aria-label="Filter notifications">
        {filters.map((f) => (
          <button key={f} type="button" aria-pressed={filter === f} onClick={() => setFilter(f)}
            className={`cursor-pointer rounded-full border px-3 py-[7px] text-[13px] font-semibold ${filter === f ? "border-navy bg-navy text-white" : "border-line bg-white text-slate-600"}`}>{f}</button>
        ))}
      </div>
      {error && <ErrorState title="Couldn't load notifications" onRetry={reload} />}
      {!data && !error && <CardSkeleton />}
      {groups.map(({ g, items }) => (
        <section key={g} className="flex flex-col gap-2" aria-label={g}>
          <p className="text-[11px] font-bold tracking-[0.07em] text-slate-400">{g.toUpperCase()}</p>
          <div className="overflow-hidden rounded-2xl border border-line bg-white">
            {items.map((n) => {
              const Icon = ICONS[n.icon] ?? Bell;
              const [bg, ink] = TONES[n.icon] ?? ["#f1f5f9", "#475569"];
              return (
                <button key={n.id} type="button" onClick={() => open(n)}
                  className={`flex w-full cursor-pointer items-start gap-3.5 border-b border-slate-100 px-4 py-3.5 text-left last:border-0 hover:bg-slate-50 ${n.unread ? "bg-[#fbfdff]" : "bg-white"}`}>
                  <span className="grid size-[38px] shrink-0 place-items-center rounded-[11px]" style={{ background: bg, color: ink }}><Icon className="size-[18px]" aria-hidden="true" /></span>
                  <span className="flex min-w-0 flex-1 flex-col gap-0.5">
                    <span className={`text-sm ${n.unread ? "font-bold" : "font-semibold"}`}>{n.title}</span>
                    {n.body && <span className="text-[13px] leading-[1.45] text-slate">{n.body}</span>}
                  </span>
                  <span className="flex shrink-0 flex-col items-end gap-1.5">
                    <span className="text-xs text-slate-400">{when(n)}</span>
                    {n.unread && <span className="size-2 rounded-full bg-blue-deep" aria-label="Unread" />}
                  </span>
                </button>
              );
            })}
          </div>
        </section>
      ))}
      {data && !groups.length && (
        <div className="flex flex-col items-center gap-2.5 rounded-2xl border border-dashed border-slate-300 bg-white px-5 py-14 text-center">
          <Ace mood="happy" className="size-16" interactive={false} skin={role === "parent" ? "official" : "student"} />
          <p className="font-display text-lg font-bold">You're all caught up</p>
          <p className="text-sm text-slate">{role === "parent" ? "Invite replies and test results will show up here." : "New reminders and achievements will show up here."}</p>
        </div>
      )}
    </div>
  );
}
