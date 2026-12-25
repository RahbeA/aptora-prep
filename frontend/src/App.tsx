import { lazy, Suspense, useEffect } from "react";
import { Navigate, Route, Routes, useLocation, useParams } from "react-router";
import { ActillionPage } from "./actillion/ActillionPage";
import { DiagnosticPage } from "./components/diagnostic/DiagnosticPage";
import { DiagnosticsHub } from "./components/diagnostic/DiagnosticsHub";
import { BalancePage } from "./components/sims/BalancePage";
import { findDiagnostic } from "./diagnostics";
import { ToastProvider } from "./components/ds/feedback";
import { findPost } from "./content/blog";
import { PrefsEffects } from "./lib/account";
import Maintenance from "./pages/Maintenance";
import About from "./pages/About";
import Blog from "./pages/Blog";
import Exam from "./pages/Exam";
import FAQ from "./pages/FAQ";
import Home from "./pages/Home";
import Legal from "./pages/Legal";
import NotFound from "./pages/NotFound";
import Parents from "./pages/Parents";
import Pricing from "./pages/Pricing";
import Waitlist from "./pages/Waitlist";
import { LAUNCHED, paths, titleFor } from "./routes";

const Assessment = lazy(() => import("./pages/app/Assessment"));
const ActDiagnostic = lazy(() => import("./pages/app/ActDiagnostic"));
const ActTests = lazy(() => import("./pages/app/ActTests"));
const ActTestResultsPage = lazy(() => import("./pages/app/ActTests").then((m) => ({ default: m.ActTestResultsPage })));
const SatTests = lazy(() => import("./pages/app/SatTests"));
const SatTestResultsPage = lazy(() => import("./pages/app/SatTests").then((m) => ({ default: m.SatTestResultsPage })));
const SatTest = lazy(() => import("./pages/app/SatTest"));
const ActTest = lazy(() => import("./pages/app/ActTest"));
const Dashboard = lazy(() => import("./pages/app/Dashboard"));
const Onboarding = lazy(() => import("./pages/app/Onboarding"));
const Results = lazy(() => import("./pages/app/Results"));
const Lesson = lazy(() => import("./pages/app/Lesson"));
const Practice = lazy(() => import("./pages/app/Practice"));
const ReviewPage = lazy(() => import("./pages/app/Practice").then((m) => ({ default: m.ReviewPage })));
const PracticeSession = lazy(() => import("./pages/app/PracticeSession"));
const LessonCheatsheetPrint = lazy(() => import("./pages/app/CheatsheetPrint").then((m) => ({ default: m.LessonCheatsheetPrint })));
const UnitCheatsheetPrint = lazy(() => import("./pages/app/CheatsheetPrint").then((m) => ({ default: m.UnitCheatsheetPrint })));
// Gated at the import so the bundle has no Tutor chunk while the tutor is off.
const Tutor = import.meta.env.VITE_FEATURE_TUTOR === "1" ? lazy(() => import("./pages/app/Tutor")) : null; // same test as FEATURE_TUTOR, inlined so the build drops the chunk
const AssessmentsPage = lazy(() => import("./pages/app/Assessments"));
const ProgressPage = lazy(() => import("./pages/app/Progress"));
const GoalsPage = lazy(() => import("./pages/app/Progress").then((m) => ({ default: m.GoalsPage })));
const FlashcardsPage = lazy(() => import("./pages/app/Flashcards"));
const GamesPage = lazy(() => import("./pages/app/Games"));
const GamePage = lazy(() => import("./pages/app/Games").then((m) => ({ default: m.GamePage })));
const CoursesPage = lazy(() => import("./pages/app/Learn").then((m) => ({ default: m.CoursesPage })));
const UnitPage = lazy(() => import("./pages/app/Learn").then((m) => ({ default: m.UnitPage })));
const ChapterPage = lazy(() => import("./pages/app/Learn").then((m) => ({ default: m.ChapterPage })));
const SkillsPage = lazy(() => import("./pages/app/Skills").then((m) => ({ default: m.SkillsPage })));
const SkillPage = lazy(() => import("./pages/app/Skills").then((m) => ({ default: m.SkillPage })));
const ProfilePage = lazy(() => import("./pages/app/Account").then((m) => ({ default: m.ProfilePage })));
const SettingsPage = lazy(() => import("./pages/app/Account").then((m) => ({ default: m.SettingsPage })));
const NotificationsPage = lazy(() => import("./pages/app/Notifications"));
const SearchPage = lazy(() => import("./pages/app/Search"));
const AceCustomizePage = lazy(() => import("./pages/app/AceCustomize"));
const ParentOnboarding = lazy(() => import("./pages/parent/Onboarding"));
const ParentDashboard = lazy(() => import("./pages/parent/Dashboard"));
const ParentStudent = lazy(() => import("./pages/parent/Student"));
const ParentReports = lazy(() => import("./pages/parent/Reports"));
const ParentSettings = lazy(() => import("./pages/parent/Settings"));
const Pay = lazy(() => import("./pages/Pay"));
const OpsLogin = lazy(() => import("./pages/ops/Login").then((m) => ({ default: m.OpsLogin })));
const OpsAccept = lazy(() => import("./pages/ops/Login").then((m) => ({ default: m.OpsAccept })));
const OpsAnalytics = lazy(() => import("./pages/ops/Analytics"));
const OpsEvents = lazy(() => import("./pages/ops/Events"));
const OpsItemStats = lazy(() => import("./pages/ops/ItemStats"));
const OpsDatabase = lazy(() => import("./pages/ops/Database"));
const OpsUserDetail = lazy(() => import("./pages/ops/UserDetail"));
const OpsContent = lazy(() => import("./pages/ops/Content"));
const OpsPublish = lazy(() => import("./pages/ops/Publish"));
const OpsForms = lazy(() => import("./pages/ops/Forms"));
const OpsAudit = lazy(() => import("./pages/ops/Audit"));
const OpsControl = lazy(() => import("./pages/ops/Control"));
const OpsAdmins = lazy(() => import("./pages/ops/Admins"));
const OpsSettings = lazy(() => import("./pages/ops/Settings"));
const Auth = lazy(() => import("./pages/Auth"));
// /dev/* pages exist in dev builds only (production 404s them; the backend does too). CourseKit's fixtures carry answer keys.
const DesignSystem = import.meta.env.DEV ? lazy(() => import("./pages/dev/Showcase").then((m) => ({ default: m.DesignSystem }))) : null;
const GameKit = import.meta.env.DEV ? lazy(() => import("./games/Gallery")) : null;
const CourseKit = import.meta.env.DEV ? lazy(() => import("./pages/dev/CourseKit")) : null;
const States = import.meta.env.DEV ? lazy(() => import("./pages/dev/Showcase").then((m) => ({ default: m.States }))) : null;

export const pageTitle = (pathname: string) => titleFor(pathname, (slug) => findPost(slug)?.title);

export default function App() {
  return (
    <ToastProvider>
      <RouteEffects />
      <PrefsEffects />
      {/* Signed-in and auth pages load on demand, so public pages stay small. */}
      <Suspense fallback={<div className="grid min-h-svh place-items-center text-slate" role="status">Loading…</div>}>
      <Routes>
        {/* Until launch, "/" is the waitlist landing; the new homepage is previewable (see LAUNCHED). */}
        <Route path={paths.home} element={LAUNCHED ? <Home /> : <Waitlist />} />
        {!LAUNCHED && <Route path={paths.homePreview} element={<Home />} />}
        <Route path={paths.sat} element={<Exam exam="sat" />} />
        <Route path={paths.act} element={<Exam exam="act" />} />
        <Route path={paths.pricing} element={<Pricing />} />
        <Route path={paths.parents} element={<Parents />} />
        <Route path={paths.about} element={<About />} />
        <Route path={paths.faq} element={<FAQ />} />
        <Route path={paths.terms} element={<Legal page="terms" />} />
        <Route path={paths.privacy} element={<Legal page="privacy" />} />
        <Route path={paths.contact} element={<Legal page="contact" />} />
        <Route path={paths.blog} element={<Blog />} />
        <Route path="/blog/:slug" element={<Blog />} />
        <Route path={paths.login} element={<Auth view="login" />} />
        <Route path={paths.signup} element={<Auth view="signup" />} />
        <Route path={paths.forgot} element={<Auth view="forgot" />} />
        <Route path={paths.reset} element={<Auth view="reset" />} />
        <Route path={paths.verify} element={<Auth view="verify" />} />
        <Route path={paths.waitlist} element={<Waitlist />} />
        {/* Free pre-launch tools: diagnostics, the balance simulator and the Actillion daily game. */}
        <Route path={paths.diagnostics} element={<DiagnosticsHub />} />
        <Route path="/diagnostics/:slug" element={<DiagnosticRoute />} />
        <Route path={paths.balanceSim} element={<BalancePage />} />
        <Route path={paths.actillion} element={<ActillionPage />} />

        {/* Student app. /app and /parent on their own go to the dashboard (a trailing slash matches too). */}
        <Route path="/app" element={<Navigate to={paths.dashboard} replace />} />
        <Route path="/parent" element={<Navigate to={paths.parentDashboard} replace />} />
        <Route path={paths.dashboard} element={<Dashboard />} />
        <Route path={paths.onboarding} element={<Onboarding />} />
        <Route path={`${paths.assessments}/:id`} element={<Assessment />} />
        <Route path={paths.actDiagnostic} element={<ActDiagnostic />} />
        <Route path={paths.actTests} element={<ActTests />} />
        <Route path="/app/act-test/:id" element={<ActTest />} />
        <Route path="/app/act-test/:id/results" element={<ActTestResultsPage />} />
        <Route path={paths.satTests} element={<SatTests />} />
        <Route path="/app/sat-test/:id" element={<SatTest />} />
        <Route path="/app/sat-test/:id/results" element={<SatTestResultsPage />} />
        <Route path="/app/results/:id" element={<Results />} />
        <Route path={paths.courses} element={<CoursesPage />} />
        <Route path="/app/courses/:course" element={<CourseRedirect />} />
        <Route path="/app/courses/:course/units/:unit" element={<UnitPage />} />
        <Route path="/app/chapters/:chapter" element={<ChapterPage />} />
        <Route path="/app/lessons/:lesson" element={<Lesson />} />
        <Route path="/app/lessons/:lesson/cheatsheet/:step" element={<LessonCheatsheetPrint />} />
        <Route path="/app/units/:unit/cheatsheet" element={<UnitCheatsheetPrint />} />
        <Route path={paths.practice} element={<Practice />} />
        <Route path="/app/practice/session/:id" element={<PracticeSession />} />
        <Route path={paths.review} element={<ReviewPage />} />
        <Route path={paths.flashcards} element={<FlashcardsPage />} />
        <Route path={paths.assessments} element={<AssessmentsPage />} />
        <Route path={paths.games} element={<GamesPage />} />
        <Route path="/app/games/:slug" element={<GamePage />} />
        <Route path={paths.tutor} element={Tutor ? <Tutor /> : <NotFound />} />
        <Route path="/app/tutor/:id" element={Tutor ? <Tutor /> : <NotFound />} />
        <Route path={paths.progress} element={<ProgressPage />} />
        <Route path={paths.skills} element={<SkillsPage />} />
        <Route path="/app/skills/:skill" element={<SkillPage />} />
        <Route path={paths.goals} element={<GoalsPage />} />
        <Route path={paths.achievements} element={<GoalsPage />} />
        <Route path={paths.profile} element={<ProfilePage />} />
        <Route path={paths.settings} element={<SettingsPage />} />
        <Route path={paths.notifications} element={<NotificationsPage role="student" />} />
        <Route path={paths.search} element={<SearchPage />} />
        <Route path={paths.aceCustomize} element={<AceCustomizePage />} />

        {/* Parent app */}
        <Route path={paths.parentDashboard} element={<ParentDashboard />} />
        <Route path={paths.parentOnboarding} element={<ParentOnboarding />} />
        <Route path={paths.parentStudents} element={<ParentStudent />} />
        <Route path={paths.parentReports} element={<ParentReports />} />
        <Route path={paths.parentSettings} element={<ParentSettings />} />
        <Route path={paths.pay} element={<Pay />} />
        <Route path={paths.parentNotifications} element={<NotificationsPage role="parent" />} />

        {/* System */}
        <Route path={paths.maintenance} element={<Maintenance />} />
        {DesignSystem && <Route path={paths.designSystem} element={<DesignSystem />} />}
        {States && <Route path={paths.states} element={<States />} />}
        {GameKit && <Route path={paths.gameKit} element={<GameKit />} />}
        {CourseKit && <Route path={paths.courseKit} element={<CourseKit />} />}
        {/* Admin console (separate admin accounts with two-factor) */}
        <Route path="/ops" element={<Navigate to="/ops/analytics" replace />} />
        <Route path="/ops/login" element={<OpsLogin />} />
        <Route path="/ops/accept" element={<OpsAccept />} />
        <Route path="/ops/analytics" element={<OpsAnalytics />} />
        <Route path="/ops/events" element={<OpsEvents />} />
        <Route path="/ops/item-stats" element={<OpsItemStats />} />
        <Route path="/ops/database" element={<OpsDatabase />} />
        <Route path="/ops/database/users/:id" element={<OpsUserDetail />} />
        <Route path="/ops/database/:table" element={<OpsDatabase />} />
        <Route path="/ops/content" element={<OpsContent />} />
        <Route path="/ops/publish" element={<OpsPublish />} />
        <Route path="/ops/publish/:unit" element={<OpsPublish />} />
        <Route path="/ops/forms" element={<OpsForms />} />
        <Route path="/ops/audit" element={<OpsAudit />} />
        <Route path="/ops/control" element={<OpsControl />} />
        <Route path="/ops/admins" element={<OpsAdmins />} />
        <Route path="/ops/settings" element={<OpsSettings />} />

        <Route path="*" element={<NotFound />} />
      </Routes>
      </Suspense>
    </ToastProvider>
  );
}

/** The old course page address: there is one course page now, the folded Learn view. */
function CourseRedirect() {
  const { course } = useParams();
  return <Navigate to={paths.forCourse(paths.courses, course ?? "")} replace />;
}

function DiagnosticRoute() {
  const d = findDiagnostic(useParams().slug ?? "");
  return d ? <DiagnosticPage key={d.slug} d={d} /> : <NotFound />;
}

/** On client-side navigation: update the tab title and start at the top (or at #hash). */
function RouteEffects() {
  const { pathname, hash } = useLocation();
  useEffect(() => {
    document.title = pageTitle(pathname);
    if (hash) document.getElementById(hash.slice(1))?.scrollIntoView();
    else window.scrollTo(0, 0);
  }, [pathname, hash]);
  return null;
}
