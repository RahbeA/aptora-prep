import { SiteFooter } from "../components/SiteFooter";
import { SiteNav } from "../components/SiteNav";
import { Hero } from "../components/home/Hero";
import { HomeFAQ } from "../components/home/HomeFAQ";
import { KentuckyBanner } from "../components/home/KentuckyBanner";
import { DailyPlan, Exams, FinalCTA, ForParents, HowItWorks, Mastery, Motivation, PricingSection } from "../components/home/Sections";

export default function Home() {
  return (
    <>
      <SkipLink />
      <SiteNav />
      <KentuckyBanner />
      <main id="main">
        <Hero />
        <HowItWorks />
        <Exams />
        <Mastery />
        <DailyPlan />
        <Motivation />
        <ForParents />
        <PricingSection />
        <HomeFAQ />
        <FinalCTA />
      </main>
      <SiteFooter />
    </>
  );
}

export function SkipLink() {
  return (
    <a href="#main" className="sr-only focus:not-sr-only focus:fixed focus:left-3 focus:top-3 focus:z-50 focus:rounded-lg focus:bg-white focus:p-3">
      Skip to content
    </a>
  );
}
