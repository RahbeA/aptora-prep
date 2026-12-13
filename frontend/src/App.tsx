import { CoursesSection } from "./components/CoursesSection";
import { DiagnosticPage } from "./components/diagnostic/DiagnosticPage";
import { DiagnosticsHub } from "./components/diagnostic/DiagnosticsHub";
import { ActillionSection } from "./components/ActillionSection";
import { DiagnosticsSection } from "./components/DiagnosticsSection";
import { ActillionPage } from "./actillion/ActillionPage";
import { BalancePage } from "./components/sims/BalancePage";
import { FAQSection } from "./components/FAQSection";
import { FinalCTA } from "./components/FinalCTA";
import { Footer } from "./components/Footer";
import { HeroSection } from "./components/HeroSection";
import { HowItWorks } from "./components/HowItWorks";
import { Navbar } from "./components/Navbar";
import { ParentSection } from "./components/ParentSection";
import { ProblemSection } from "./components/ProblemSection";
import { ProductPreview } from "./components/ProductPreview";
import { SolutionSection } from "./components/SolutionSection";
import { StickyCta } from "./components/StickyCta";
import { StudentSection } from "./components/StudentSection";
import { WaitlistSection } from "./components/WaitlistSection";
import { findDiagnostic } from "./diagnostics";
import { normalizePath } from "./routes";

export default function App({ path = "/" }: { path?: string }) {
  const route = normalizePath(path);
  if (route === "/diagnostics") return <DiagnosticsHub />;
  if (route === "/simulators/balance") return <BalancePage />;
  if (route === "/actillion") return <ActillionPage />;
  const diagnostic = route.startsWith("/diagnostics/") ? findDiagnostic(route.slice("/diagnostics/".length)) : undefined;
  if (diagnostic) return <DiagnosticPage key={diagnostic.slug} d={diagnostic} />;

  return (
    <>
      <a href="#main" className="sr-only focus:not-sr-only focus:fixed focus:left-3 focus:top-3 focus:z-50 focus:rounded-lg focus:bg-white focus:p-3">Skip to content</a>
      <Navbar />
      <main id="main">
        <HeroSection />
        <ActillionSection />
        <ProblemSection />
        <SolutionSection />
        <CoursesSection />
        <DiagnosticsSection />
        <ProductPreview />
        <StudentSection />
        <ParentSection />
        <HowItWorks />
        <WaitlistSection />
        <FAQSection />
        <FinalCTA />
      </main>
      <Footer />
      <StickyCta />
    </>
  );
}
