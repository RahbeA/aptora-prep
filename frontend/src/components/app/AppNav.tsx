import { Bell, CalendarDays, FileText, Flame, House, Map, MessageCircle, Palette, PencilLine, Search, Settings, TrendingUp, User, type LucideIcon } from "lucide-react";
import { useParentUnread } from "../../lib/account";
import { Link, useLocation } from "react-router";
import type { User as AuthUser } from "../../lib/auth";
import type { StudentSummary } from "../../lib/student";
import { FEATURE_TUTOR } from "../../lib/features";
import { paths } from "../../routes";
import { Ace } from "../Ace";
import { LogoMark } from "../Logo";

type Item = { label: string; short: string; Icon: LucideIcon; to: string; match: string[] };

const STUDENT: Item[] = [
  { label: "Home", short: "Home", Icon: House, to: paths.dashboard, match: [paths.dashboard] },
  { label: "Learn", short: "Learn", Icon: Map, to: paths.courses, match: [paths.courses, "/app/chapters", "/app/lessons"] },
  { label: "Practice", short: "Practice", Icon: PencilLine, to: paths.practice, match: [paths.practice, paths.review, paths.assessments, paths.flashcards, paths.games] },  // not /app/results: diagnostic results are reached from Home, so no tab claims them
  ...(FEATURE_TUTOR ? [{ label: "Ask Ace", short: "Ace", Icon: MessageCircle, to: paths.tutor, match: [paths.tutor] }] : []),
  { label: "Progress", short: "Progress", Icon: TrendingUp, to: paths.progress, match: [paths.progress, paths.skills, paths.goals, paths.achievements] },
];

const PARENT: Item[] = [
  { label: "Overview", short: "Overview", Icon: House, to: paths.parentDashboard, match: [paths.parentDashboard] },
  { label: "My student", short: "Student", Icon: User, to: paths.parentStudents, match: [paths.parentStudents] },
  { label: "Reports", short: "Reports", Icon: FileText, to: paths.parentReports, match: [paths.parentReports] },
  { label: "Settings", short: "Settings", Icon: Settings, to: paths.parentSettings, match: [paths.parentSettings] },
];

// Phone tab bar for parents (ParentTabBar design). Settings is under the avatar in the top bar.
const PARENT_TABS: Item[] = [
  { label: "Home", short: "Home", Icon: House, to: paths.parentDashboard, match: [paths.parentDashboard] },
  { label: "Progress", short: "Progress", Icon: TrendingUp, to: paths.parentStudents, match: [paths.parentStudents] },
  { label: "Activity", short: "Activity", Icon: CalendarDays, to: `${paths.parentStudents}#activity`, match: [] },
  { label: "Reports", short: "Reports", Icon: FileText, to: paths.parentReports, match: [paths.parentReports] },
];

const initialsOf = (name: string, email: string) =>
  (name.trim().split(/\s+/).map((w) => w[0]).join("").slice(0, 2) || email[0] || "?").toUpperCase();

/** App navigation: sidebar at 900px and up, top bar + bottom tabs below. */
export function AppNav({ user, summary }: { user: AuthUser; summary: StudentSummary }) {
  const { pathname, hash } = useLocation();
  const parent = user.role === "parent";
  const items = parent ? PARENT : STUDENT;
  const tabs = parent ? PARENT_TABS : STUDENT;
  const isOn = (it: Item) =>
    it.to.includes("#") ? pathname + hash === it.to : it.match.some((m) => pathname === m || pathname.startsWith(`${m}/`)) && !(parent && hash === "#activity" && it.to === paths.parentStudents);
  const parentUnread = useParentUnread(parent);
  const unread = parent ? parentUnread : summary.unread;
  const home = parent ? paths.parentDashboard : paths.dashboard;
  const account = parent ? paths.parentSettings : paths.profile;
  const initials = initialsOf(user.name || user.first_name, user.email);
  const planLine = parent ? "Parent account" : [summary.plan, summary.examLine].filter(Boolean).join(" · ");
  const pct = Math.min(100, Math.round((summary.todayMinutes / Math.max(1, summary.goalMinutes)) * 100));

  const bell = (
    <Link to={parent ? paths.parentNotifications : paths.notifications} aria-label={unread ? `Notifications, ${unread} unread` : "Notifications"} className="relative flex p-1.5 text-slate hover:text-navy">
      <Bell className="size-[18px]" aria-hidden="true" />
      {unread > 0 && <span className="absolute right-[5px] top-[5px] size-[7px] rounded-full bg-blue-deep" />}
    </Link>
  );

  return (
    <>
      {/* Desktop sidebar */}
      <aside className="no-print sticky top-0 hidden h-svh w-[244px] shrink-0 flex-col overflow-y-auto border-r border-line bg-white px-3.5 pb-4 pt-5 min-[900px]:flex">
        <div className="flex items-center justify-between px-1.5">
          <Link to={home} className="inline-flex items-center gap-2" aria-label={parent ? "Aptora Parent home" : "Aptora home"}>
            <LogoMark className="h-[26px] w-auto text-blue" />
            <span className="font-display text-[22px] font-bold tracking-[-0.02em] text-navy">Aptora</span>{" "}
            {parent && <span className="rounded-md border border-line px-1.5 py-0.5 text-[11px] font-semibold text-slate">Parent</span>}
          </Link>
          {!parent && (
            <Link to={paths.search} aria-label="Search" className="grid size-[34px] place-items-center rounded-[10px] text-slate hover:bg-slate-100 hover:text-navy">
              <Search className="size-[18px]" aria-hidden="true" />
            </Link>
          )}
        </div>
        <nav aria-label="App" className="mt-7 flex flex-1 flex-col gap-1">
          {items.map((it) => {
            const on = isOn(it);
            return (
              <Link
                key={it.to}
                to={it.to}
                aria-current={on ? "page" : undefined}
                className={`flex h-[46px] items-center gap-3 rounded-xl px-3 font-display text-base transition ${on ? "bg-[#eef4ff] font-bold text-blue-deep" : "font-semibold text-slate-600 hover:bg-slate-100"}`}
              >
                <it.Icon className="size-5" aria-hidden="true" />
                {it.label}
              </Link>
            );
          })}
        </nav>
        {!parent && (
          <div className="my-3 flex items-center gap-2.5 rounded-[14px] bg-sky py-2.5 pl-1.5 pr-3">
            <Link to={paths.aceCustomize} aria-label="Customize Ace" title="Customize Ace" className="relative block size-12 shrink-0">
              <Ace name="nav" skin="student" interactive={false} className="size-12" />
              <span className="absolute -bottom-0.5 -right-1 grid size-5 place-items-center rounded-full border border-[#dbe8fe] bg-white text-blue-deep">
                <Palette className="size-[11px]" aria-hidden="true" />
              </span>
            </Link>
            <Link to={paths.goals} className="flex min-w-0 flex-1 flex-col gap-1.5 text-navy">
              <span className="flex items-center gap-1.5 font-display text-[15px] font-bold">
                <Flame className="size-4 text-[#ea8a0c]" aria-hidden="true" />
                {summary.streakDays ? `${summary.streakDays}-day streak` : "Start a streak"}
              </span>
              <span className="h-[5px] overflow-hidden rounded-full bg-[#dbe8fe]" aria-hidden="true">
                <span className="block h-full rounded-full bg-blue-deep" style={{ width: `${pct}%` }} />
              </span>
              <span className="text-xs text-slate">{summary.todayMinutes} of {summary.goalMinutes} min today</span>
            </Link>
          </div>
        )}
        <div className="flex items-center gap-2.5 border-t border-line px-1.5 pt-3">
          <Link to={account} className="flex min-w-0 flex-1 items-center gap-2.5">
            <span className="grid size-[34px] shrink-0 place-items-center rounded-full bg-[#dbe8fe] font-display text-[13px] font-bold text-blue-deep">{initials}</span>
            <span className="flex min-w-0 flex-col">
              <span className="truncate text-[13px] font-semibold text-navy">{user.first_name || user.email}</span>
              <span className="truncate text-xs text-slate">{planLine}</span>
            </span>
          </Link>
          {bell}
        </div>
      </aside>

      {/* Mobile top bar */}
      <div className="no-print h-14 min-[900px]:hidden" aria-hidden="true" />
      <header className="no-print fixed inset-x-0 top-0 z-30 flex h-14 items-center justify-between border-b border-line bg-white px-4 min-[900px]:hidden">
        <Link to={home} className="inline-flex items-center gap-[7px]" aria-label="Aptora home">
          <LogoMark className="h-6 w-auto text-blue" />
          <span className="font-display text-xl font-bold text-navy">Aptora</span>
        </Link>
        <div className="flex items-center gap-0.5">
          {!parent && (
            <Link to={paths.goals} className="flex items-center gap-1 px-2 py-1.5 font-display text-[15px] font-bold text-[#ea8a0c]" aria-label={`${summary.streakDays}-day streak`}>
              <Flame className="size-[18px]" aria-hidden="true" />
              {summary.streakDays}
            </Link>
          )}
          {bell}
          <Link to={account} aria-label="Account" className="flex p-1.5">
            <span className="grid size-[30px] place-items-center rounded-full bg-[#dbe8fe] font-display text-xs font-bold text-blue-deep">{initials}</span>
          </Link>
        </div>
      </header>

      {/* Mobile bottom tabs */}
      <nav aria-label="App" className="no-print fixed inset-x-0 bottom-0 z-30 grid h-16 border-t border-line bg-white/95 pb-[env(safe-area-inset-bottom)] backdrop-blur min-[900px]:hidden" style={{ gridTemplateColumns: `repeat(${tabs.length}, 1fr)` }}>
        {tabs.map((it) => {
          const on = isOn(it);
          return (
            <Link key={it.to} to={it.to} aria-current={on ? "page" : undefined} className={`flex min-h-11 flex-col items-center justify-center gap-[3px] text-[11px] font-semibold ${on ? "text-blue-deep" : "text-slate-600"}`}>
              <it.Icon className="size-[21px]" aria-hidden="true" />
              {it.short}
            </Link>
          );
        })}
      </nav>
    </>
  );
}
