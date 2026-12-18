import { Plus } from "lucide-react";
import { useState } from "react";
import { SectionHeading } from "../ui";

const faqs = [
  ["What is Aptora?", "Aptora is an upcoming ACT and SAT preparation platform built around structured learning, targeted practice and progress tracking."],
  ["Is Aptora for the ACT or SAT?", "Aptora is being developed to support both ACT and SAT preparation."],
  ["Does Aptora cover SAT Subject Tests?", "College Board discontinued SAT Subject Tests in 2021, so there is no current exam to prepare for. Aptora's SAT course is being built around the sections on today's SAT: Reading and Writing, and Math."],
  ["When will Aptora launch?", "We're working toward our first release. Join the waitlist to receive launch updates and early-access announcements."],
  ["Is Aptora free?", "Aptora will have a Free plan, and Pro at $25 a month with the price locked while you stay subscribed. There's no free trial. The first 100 people on the waitlist get Pro free, for good, while spots remain."],
  ["Can parents use Aptora?", "We're designing features that will help parents better understand and follow their student's preparation progress."],
  ["How do I get early access?", "Join the waitlist using your email address. We'll contact you with updates and information about early access."],
  ["What happens after I join the waitlist?", "You'll receive updates about Aptora's development and launch. You'll also have the opportunity to hear about early access."],
];

export function FAQSection() {
  const [open, setOpen] = useState(0);
  return (
    <section id="faq" className="section" aria-labelledby="faq-title">
      <div className="wrap grid gap-10 lg:grid-cols-[1fr_1.6fr]">
        <SectionHeading id="faq-title" title="Questions, answered." />
        <div className="divide-y divide-line border-y border-line">
          {faqs.map(([q, a], i) => (
            <div key={q}>
              <h3>
                <button type="button" id={`faq-q${i}`} aria-expanded={open === i} aria-controls={`faq-a${i}`} onClick={() => setOpen(open === i ? -1 : i)} className="flex w-full cursor-pointer items-center justify-between gap-4 py-5 text-left text-xl font-semibold">
                  {q}
                  <Plus className={`size-5 shrink-0 text-blue transition-transform ${open === i ? "rotate-45" : ""}`} aria-hidden="true" />
                </button>
              </h3>
              <div id={`faq-a${i}`} role="region" aria-labelledby={`faq-q${i}`} className={`faq-body ${open === i ? "open" : ""}`}>
                <div className="overflow-hidden">
                  <p className="max-w-2xl pb-5 leading-relaxed text-slate">{a}</p>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
