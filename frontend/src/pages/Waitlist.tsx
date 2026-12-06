import { CoursesSection } from "../components/waitlist/CoursesSection";
import { FAQSection } from "../components/waitlist/FAQSection";
import { FinalCTA } from "../components/waitlist/FinalCTA";
import { Footer } from "../components/waitlist/Footer";
import { HeroSection } from "../components/waitlist/HeroSection";
import { HowItWorks } from "../components/waitlist/HowItWorks";
import { Navbar } from "../components/waitlist/Navbar";
import { ParentSection } from "../components/waitlist/ParentSection";
import { ProblemSection } from "../components/waitlist/ProblemSection";
import { ProductPreview } from "../components/waitlist/ProductPreview";
import { SolutionSection } from "../components/waitlist/SolutionSection";
import { StickyCta } from "../components/waitlist/StickyCta";
import { StudentSection } from "../components/waitlist/StudentSection";
import { WaitlistSection } from "../components/waitlist/WaitlistSection";
import { SkipLink } from "./Home";

/** The pre-launch waitlist page (formerly the homepage). Still collects signups via /api/waitlist/. */
export default function Waitlist() {
  return (
    <>
      <SkipLink />
      <Navbar />
      <main id="main">
        <HeroSection />
        <ProblemSection />
        <SolutionSection />
        <CoursesSection />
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
