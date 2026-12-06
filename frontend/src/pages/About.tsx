import { Link } from "react-router";
import { Ace } from "../components/Ace";
import { SiteFooter } from "../components/SiteFooter";
import { SiteNav } from "../components/SiteNav";
import { Eyebrow } from "../components/ui";
import { paths } from "../routes";
import { SkipLink } from "./Home";

const principles = [
  ["Concepts before questions", "Every practice question links to the lesson that teaches it. When a student misses one, the explanation names the skill and the misconception behind the wrong choice."],
  ["Mastery you can trust", "Completing a lesson makes a skill familiar. Mastery takes correct answers on harder questions, spaced over time. Progress bars only move when understanding does."],
  ["Small steps, every day", "Thirty focused minutes beat a three-hour cram. Streaks, games and a daily plan exist to make that habit easy to keep."],
  ["Honest numbers", "We show practice score ranges, never promised scores. Students and parents see accuracy, time and mastery, not vanity metrics."],
  ["Students own their data", "Parents connect only with a student's consent, and students choose what is shared. Our audience includes minors, and we design for that."],
];

export default function About() {
  return (
    <>
      <SkipLink />
      <SiteNav />
      <main id="main">
        <section className="mx-auto flex max-w-[1000px] flex-col gap-[22px] px-6 pb-14 pt-[88px]">
          <Eyebrow>About Aptora</Eyebrow>
          <h1 className="text-[clamp(40px,5.6vw,68px)] font-extrabold leading-[1.03] tracking-[-0.03em]">Test prep should teach you something.</h1>
          <p className="max-w-[760px] text-xl leading-relaxed text-slate-600">
            Most prep hands students a pile of questions and a score. We think the score follows from understanding, so Aptora is built to teach the concept, check that it stuck, and show the student exactly what's left.
          </p>
        </section>

        <section className="mx-auto max-w-[1000px] px-6 pb-[88px]">
          <div className="border-t-2 border-navy">
            {principles.map(([title, body], i) => (
              <div key={title} className={`flex flex-wrap gap-6 py-7 ${i < principles.length - 1 ? "border-b border-line" : ""}`}>
                <h2 className="flex-[0_0_280px] text-2xl font-bold">{title}</h2>
                <p className="flex-[1_1_360px] leading-[1.7] text-slate-600">{body}</p>
              </div>
            ))}
          </div>
        </section>

        <section className="bg-sky">
          <div className="mx-auto flex max-w-[1000px] flex-wrap items-center gap-8 px-6 py-[72px]">
            <Ace intro="wave" name="about" className="size-[140px] shrink-0" />
            <div className="flex flex-[1_1_400px] flex-col gap-3">
              <h2 className="text-[30px] font-extrabold">Meet Ace.</h2>
              <p className="leading-[1.7] text-slate-600">
                Ace is the Aptora mascot and the voice of the AI tutor. Ace celebrates mastered skills, nudges you when your streak is at risk, and walks you through mistakes one hint at a time.
              </p>
              <Link to={paths.contact} className="self-start font-semibold text-blue-deep hover:text-[#1d54d0]">Get in touch with the team</Link>
            </div>
          </div>
        </section>
      </main>
      <SiteFooter />
    </>
  );
}
