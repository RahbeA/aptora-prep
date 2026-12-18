import { ClipboardCheck, Gamepad2, Layers, Network, PencilLine, RotateCcw, Target, TrendingUp, type LucideIcon } from "lucide-react";
import { Link, useLocation } from "react-router";
import { paths } from "../../routes";

type Tab = { key: string; label: string; Icon: LucideIcon; to: string };

const GROUPS: Record<"practice" | "progress", Tab[]> = {
  practice: [
    { key: "practice", label: "Question bank", Icon: PencilLine, to: paths.practice },
    { key: "review", label: "Mistakes", Icon: RotateCcw, to: paths.review },
    { key: "flashcards", label: "Flashcards", Icon: Layers, to: paths.flashcards },
    { key: "assessments", label: "Tests", Icon: ClipboardCheck, to: paths.assessments },
    { key: "games", label: "Games", Icon: Gamepad2, to: paths.games },
  ],
  progress: [
    { key: "progress", label: "Overview", Icon: TrendingUp, to: paths.progress },
    { key: "skills", label: "Skill map", Icon: Network, to: paths.skills },
    { key: "goals", label: "Goals and achievements", Icon: Target, to: paths.goals },
  ],
};

/** Pill tabs at the top of the Practice and Progress areas. `badges` = counts by tab key (e.g. { review: 9 }). */
export function SectionTabs({ group, badges = {} }: { group: keyof typeof GROUPS; badges?: Record<string, number> }) {
  const { pathname } = useLocation();
  return (
    <nav aria-label="Section" className="flex flex-wrap gap-1.5">
      {GROUPS[group].map((t) => {
        const on = pathname === t.to || pathname.startsWith(`${t.to}/`) || (t.key === "goals" && pathname.startsWith(paths.achievements)) || (t.key === "assessments" && pathname.startsWith("/app/act-test"));
        const badge = badges[t.key];
        return (
          <Link
            key={t.key}
            to={t.to}
            aria-current={on ? "page" : undefined}
            className={`inline-flex min-h-[38px] shrink-0 items-center gap-[7px] rounded-full border px-3 font-display text-sm font-semibold transition ${
              on ? "border-navy bg-navy text-white" : "border-line bg-white text-slate-600 hover:border-slate-300"
            }`}
          >
            <t.Icon className="size-[15px]" aria-hidden="true" />
            {t.label}
            {badge ? (
              <span className={`rounded-full px-[7px] py-px text-[11px] font-bold ${on ? "bg-blue-deep text-white" : "bg-[#eef4ff] text-blue-deep"}`}>{badge}</span>
            ) : null}
          </Link>
        );
      })}
    </nav>
  );
}
