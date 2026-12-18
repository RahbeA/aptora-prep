import { ArrowLeft, Printer } from "lucide-react";
import { Link, useParams } from "react-router";
import { Guard } from "../../components/app/AppShell";
import { CardSkeleton, ErrorState } from "../../components/ds/feedback";
import { PrintSheet } from "../../components/learn/blocks/cheatsheet";
import { useTitle } from "../../components/learn/bits";
import { courses, useLoad, type CheatsheetStep } from "../../lib/courses";
import { paths } from "../../routes";
import NotFound from "../NotFound";

/** Paper versions of cheat sheets: one lesson's sheet, or every sheet in a unit. The print CSS in
 *  index.css hides the bar on top; the sheet itself is sized for one page each. */
export function LessonCheatsheetPrint() {
  return <Guard role="student">{() => <LessonSheet />}</Guard>;
}

export function UnitCheatsheetPrint() {
  return <Guard role="student">{() => <UnitSheets />}</Guard>;
}

function Bar({ back, label }: { back: string; label: string }) {
  return (
    <div className="no-print sticky top-0 z-10 flex items-center justify-between gap-3 border-b border-line bg-white/95 px-4 py-3 backdrop-blur">
      <Link to={back} className="flex min-h-11 items-center gap-2 rounded-xl px-2 text-[15px] font-semibold text-navy focus-visible:outline-[3px] focus-visible:outline-blue-deep">
        <ArrowLeft className="size-4" aria-hidden="true" />{label}
      </Link>
      <button type="button" onClick={() => window.print()}
        className="flex min-h-11 cursor-pointer items-center gap-2 rounded-xl bg-blue-deep px-4 text-[15px] font-bold text-white focus-visible:outline-[3px] focus-visible:outline-offset-2 focus-visible:outline-blue-deep">
        <Printer className="size-4" aria-hidden="true" />Print
      </button>
    </div>
  );
}

function Shell({ children }: { children: React.ReactNode }) {
  return <main className="min-h-svh bg-canvas print:bg-white"><div className="flex flex-col gap-8 px-4 py-6 print:p-0 sm:px-6">{children}</div></main>;
}

function LessonSheet() {
  const { lesson: slug, step } = useParams();
  const { data, error, notFound, reload } = useLoad(slug ?? null, () => courses.lesson(slug!));
  const st = data?.steps[Number(step)] as CheatsheetStep | undefined;
  useTitle(st ? `${st.title}: cheat sheet` : "Cheat sheet");
  if (notFound || (data && st?.kind !== "cheatsheet")) return <NotFound />;
  if (error) return <div className="grid min-h-svh place-items-center p-6"><ErrorState title="Couldn't load this cheat sheet" onRetry={reload} /></div>;
  if (!data || !st) return <div className="mx-auto max-w-xl p-6"><CardSkeleton /></div>;
  return (
    <>
      <Bar back={`/app/lessons/${data.slug}`} label="Back to the lesson" />
      <Shell><PrintSheet kicker={`${data.course.title} · ${data.unit.name} · Cheat sheet`} title={st.title} sections={st.sections} /></Shell>
    </>
  );
}

function UnitSheets() {
  const { unit } = useParams();
  const { data, error, notFound, reload } = useLoad(unit ?? null, () => courses.unitCheatsheet(unit!));
  useTitle(data ? `${data.unit.name}: cheat sheets` : "Cheat sheets");
  if (notFound) return <NotFound />;
  if (error) return <div className="grid min-h-svh place-items-center p-6"><ErrorState title="Couldn't load these cheat sheets" onRetry={reload} /></div>;
  if (!data) return <div className="mx-auto max-w-xl p-6"><CardSkeleton /></div>;
  return (
    <>
      <Bar back={paths.unit(data.course.slug, data.unit.slug)} label={`Back to ${data.unit.name}`} />
      <Shell>
        {data.sheets.length === 0 ? (
          <p className="mx-auto max-w-md rounded-2xl bg-white p-6 text-center text-[15px] text-slate-600">This unit has no cheat sheets yet.</p>
        ) : data.sheets.map((sh, i) => (
          <div key={i} className={i ? "print:break-before-page" : ""}>
            <PrintSheet kicker={`${data.course.title} · ${data.unit.name} · ${sh.lesson_title}`} title={sh.title} sections={sh.sections} />
          </div>
        ))}
      </Shell>
    </>
  );
}
