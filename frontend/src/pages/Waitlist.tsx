import { ActillionSection } from "../components/ActillionSection";
import { DiagnosticsSection } from "../components/DiagnosticsSection";
import { CoursesSection } from "../components/waitlist/CoursesSection";
import { FAQSection } from "../components/waitlist/FAQSection";
import { FinalCTA } from "../components/waitlist/FinalCTA";
import { Footer } from "../components/waitlist/Footer";
import { HeroSection } from "../components/waitlist/HeroSection";
import { HowItWorks } from "../components/waitlist/HowItWorks";
import { KentuckyBanner } from "../components/home/KentuckyBanner";
import { Navbar } from "../components/waitlist/Navbar";
import { ParentSection } from "../components/waitlist/ParentSection";
import { PricingSection } from "../components/waitlist/PricingSection";
import { ProblemSection } from "../components/waitlist/ProblemSection";
import { ProductPreview } from "../components/waitlist/ProductPreview";
import { SolutionSection } from "../components/waitlist/SolutionSection";
import { StickyCta } from "../components/waitlist/StickyCta";
import { StudentSection } from "../components/waitlist/StudentSection";
import { WaitlistSection } from "../components/waitlist/WaitlistSection";
import { SkipLink } from "./Home";

/** The pre-launch waitlist landing: "/" until launch (see LAUNCHED in routes.ts), then /waitlist. Collects signups via /api/waitlist/. */
export default function Waitlist() {
  return (
    <>
      <SkipLink />
      <KentuckyBanner />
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
        <PricingSection />
        <WaitlistSection />
        <FAQSection />
        <FinalCTA />
      </main>
      <Footer />
      <StickyCta />
    </>
  );
}
