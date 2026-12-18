import { CalendarClock, ClipboardCheck, FlaskConical, Network, TimerReset, Users } from "lucide-react";
import { Link } from "react-router";
import { Ace } from "../components/Ace";
import { PublicPage } from "../components/PublicPage";
import { LaunchLink } from "../components/home/Plans";
import { Eyebrow } from "../components/ui";
import { paths } from "../routes";

const h2 = "text-[clamp(30px,3.8vw,44px)] font-extrabold leading-[1.08] tracking-[-0.025em]";

/**
 * /kentucky: DRAFT landing page for Kentucky families (post-launch item P2). Not linked from the nav, footer or
 * sitemap, not pre-rendered, and kept out of search with noindex until it's approved.
 * The state test day isn't announced, so it says "March 2027 (TBC)" and never counts down.
 */
export default function Kentucky() {
  return (
    <PublicPage>
      <meta name="robots" content="noindex" />
      <section className="sheet bg-sky">
        <div className="mx-auto flex max-w-[1200px] flex-wrap items-end gap-12 px-6 pb-16 pt-[72px]">
          <div className="flex min-w-0 flex-[1_1_520px] flex-col gap-[18px]">
            <Eyebrow>For Kentucky juniors and families</Eyebrow>
            <h1 className="text-[clamp(40px,5.6vw,68px)] font-extrabold leading-[1.02] tracking-[-0.03em]">Get ready for the state ACT.</h1>
            <p className="max-w-[580px] text-[19px] leading-relaxed text-slate">
              Kentucky public school juniors take the ACT at school in spring 2027. Aptora's ACT course covers English, Math and Reading, skill by skill, with timed practice paced like the real test.
            </p>
            <div className="mt-1.5 flex flex-wrap gap-3">
              <a href={paths.diagnostics} className="btn btn-primary min-h-[52px] px-6 text-[17px]">Try a free diagnostic</a>
              <LaunchLink to={paths.signup} className="btn btn-secondary min-h-[52px] px-5 text-[17px]" waitlistLabel="Join the waitlist">Create a free account</LaunchLink>
            </div>
          </div>
          <dl className="grid flex-[0_1_380px] grid-cols-2 gap-px overflow-hidden rounded-2xl border border-line bg-line">
            {[
              { k: "State ACT", v: "March 2027 (TBC)" },
              { k: "Who takes it", v: "Public juniors" },
              { k: "Aptora covers", v: "English, Math, Reading" },
              { k: "Aptora diagnostic", v: "30 min" },
            ].map((f) => (
              <div key={f.k} className="bg-white p-[18px]">
                <dt className="text-xs font-medium text-slate">{f.k}</dt>
                <dd className="mt-1 font-display text-xl font-extrabold">{f.v}</dd>
              </div>
            ))}
          </dl>
        </div>
      </section>

      <section className="mx-auto flex max-w-[1200px] flex-col gap-9 px-6 py-[88px]" aria-labelledby="ky-how-title">
        <div className="max-w-[700px]">
          <Eyebrow>How to use Aptora before test day</Eyebrow>
          <h2 id="ky-how-title" className={`mt-3 ${h2}`}>Find the gaps, then work on them a little each day.</h2>
        </div>
        <div className="grid grid-cols-[repeat(auto-fit,minmax(min(100%,300px),1fr))] gap-4">
          {[
            { Icon: ClipboardCheck, title: "Start with the diagnostic", body: "A 30-minute ACT diagnostic shows where you stand in English, Math and Reading. Aptora scores are estimates, not official ACT scores." },
            { Icon: Network, title: "Learn skill by skill", body: "Each ACT section is split into the skills the test checks, and every skill has its own mastery level, so you can see what's left to work on." },
            { Icon: TimerReset, title: "Practice at test pace", body: "Practice questions come with explanations, and timed sets are paced like the real test so test day doesn't feel rushed." },
          ].map(({ Icon, title, body }) => (
            <div key={title} className="flex flex-col gap-2.5 rounded-[18px] border border-line bg-white p-6">
              <span className="grid size-11 place-items-center rounded-xl bg-sky text-blue-deep"><Icon className="size-[22px]" aria-hidden="true" /></span>
              <h3 className="text-[21px] font-bold">{title}</h3>
              <p className="leading-relaxed text-slate">{body}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="mx-auto grid max-w-[1200px] grid-cols-[repeat(auto-fit,minmax(260px,1fr))] gap-8 px-6 pb-[88px]" aria-label="Good to know">
        {[
          { Icon: CalendarClock, title: "The exact day is TBC", body: "The state hasn't announced the exact day yet, so we say March 2027 (TBC). Check with your school for the confirmed date." },
          { Icon: FlaskConical, title: "About Science", body: "The ACT includes a Science section. Aptora's Science course isn't ready yet; it's planned for after launch." },
          { Icon: Users, title: "For parents", body: "Parent accounts are free. Your student chooses what you can see, such as study time and progress." },
        ].map(({ Icon, title, body }) => (
          <div key={title} className="flex flex-col gap-2.5">
            <span className="grid size-11 place-items-center rounded-xl bg-sky text-blue-deep"><Icon className="size-[22px]" aria-hidden="true" /></span>
            <h3 className="text-[21px] font-bold">{title}</h3>
            <p className="leading-relaxed text-slate">{body}</p>
          </div>
        ))}
      </section>

      <section className="px-6 pb-24">
        <div className="mx-auto flex max-w-[1152px] flex-wrap items-center justify-between gap-6 rounded-3xl border border-line bg-sky px-[clamp(24px,5vw,56px)] py-12">
          <div className="flex items-center gap-5">
            <Ace mood="happy" name="kentucky" className="size-20 shrink-0" />
            <h2 className="max-w-[520px] text-[clamp(26px,3vw,36px)] font-extrabold tracking-[-0.02em]">See where you stand before spring.</h2>
          </div>
          <div className="flex flex-wrap gap-3">
            <a href={paths.diagnostics} className="btn btn-primary min-h-[52px] px-6 text-[17px]">Try a free diagnostic</a>
            <Link to={paths.act} className="btn btn-secondary min-h-[52px] px-5 text-[17px]">About the ACT course</Link>
          </div>
        </div>
      </section>
    </PublicPage>
  );
}
