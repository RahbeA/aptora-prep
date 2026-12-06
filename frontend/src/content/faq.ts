import type { Faq } from "../components/FaqList";

export const faqCategories = ["All", "How Aptora works", "ACT and SAT", "Subscriptions", "Student accounts", "Parent accounts", "Progress tracking", "Practice questions", "Canceling"] as const;

/** Full FAQ (/faq). */
export const faqs: Faq[] = [
  { cat: "How Aptora works", q: "How does Aptora decide what I study?", a: "Your diagnostic sets a starting mastery level for every skill. Each day, your plan picks lessons and practice for the skills that are weakest and most tested, paced to finish before your test date." },
  { cat: "How Aptora works", q: "How long should I study each day?", a: "Most students choose 20 to 45 minutes. You set a daily goal in onboarding and can change it any time in Goals." },
  { cat: "ACT and SAT", q: "Can I prepare for both the SAT and the ACT?", a: "Yes. Add both exams in your profile. Skills the tests share, like linear equations or subject-verb agreement, carry mastery across. Exam-specific skills, like ACT Science data interpretation, are taught separately." },
  { cat: "ACT and SAT", q: "Does Aptora cover ACT Writing?", a: "Yes, as an optional course with essay planning, structure lessons and sample prompts." },
  { cat: "Subscriptions", q: "What is included in the free plan?", a: "The diagnostic, the first unit of every course, 20 practice questions a day, the daily game challenge, and streaks." },
  { cat: "Subscriptions", q: "Is there a free trial of Premium?", a: "Yes, 7 days. You will get a reminder email two days before the trial ends." },
  { cat: "Student accounts", q: "How old do I need to be to create an account?", a: "Students 13 and older can sign up on their own. Students under 13 need a parent to create the account first." },
  { cat: "Parent accounts", q: "How do I connect to my student?", a: "Send an invite from your parent account. Your student accepts it from their account and chooses what to share. You cannot connect without their approval." },
  { cat: "Parent accounts", q: "Can parents read tutor conversations?", a: "No. Tutor conversations, notes and individual answers are always private to the student." },
  { cat: "Progress tracking", q: "What does mastery mean?", a: "A skill is mastered when you answer hard questions on it correctly, then do it again at least a week later. Watching a lesson alone makes a skill familiar, not mastered." },
  { cat: "Progress tracking", q: "Is my practice score an official SAT or ACT score?", a: "No. Aptora shows an estimated practice score range. It is useful for tracking improvement but is not an official or guaranteed result." },
  { cat: "Practice questions", q: "Are these real SAT or ACT questions?", a: "They are original questions written to match the format, content and difficulty of each exam. Aptora is not affiliated with College Board or ACT, Inc." },
  { cat: "Practice questions", q: "Can I retry questions I got wrong?", a: "Yes. Missed questions go to Mistake review, and similar new questions are added to your plan." },
  { cat: "Canceling", q: "How do I cancel my subscription?", a: "Go to Settings, then Subscription, then Cancel plan. You keep Premium until the end of your billing period, and your progress is saved on the free plan." },
  { cat: "Canceling", q: "Do I get a refund if I cancel?", a: "Yearly plans canceled within 14 days of purchase are refunded in full. Monthly plans are not prorated." },
];

/** Homepage FAQ. */
export const homeFaqs: Faq[] = [
  { q: "Is Aptora for the SAT, the ACT, or both?", a: "Both. You pick a primary exam during onboarding, and you can add the other at any time. Skills both tests share carry your mastery across." },
  { q: "How is this different from a question bank?", a: "Questions are one part. Every skill has a lesson, worked examples and practice, and your plan tells you which to do next based on what you have and have not mastered." },
  { q: "Is the practice score my real SAT or ACT score?", a: "No. Aptora shows a practice score range from our assessments. It is useful for tracking improvement but is not an official or guaranteed score." },
  { q: "What can parents see?", a: "Only what the student agrees to share: study time, progress, goals and practice test results. Tutor conversations and individual answers stay private." },
  { q: "Can I cancel anytime?", a: "Yes. Cancel from Settings and you keep Premium until the end of the billing period, then move to the free plan with your progress saved." },
];

/** Parents page FAQ. */
export const parentFaqs: Faq[] = [
  { q: "Does my student have to agree?", a: "Yes. Your account stays empty until your student accepts the invite. They pick which areas to share and can change or end sharing from their settings." },
  { q: "Can I see their tutor conversations or answers?", a: "No. Ace tutor chats, notes and individual answers always stay private. You see totals and trends, not what they typed." },
  { q: "Do I need to pay for a parent account?", a: "No. Parent accounts are free. The student needs Premium or a Family plan for full courses, and the Free plan still shares progress." },
  { q: "Can I connect more than one student?", a: "Yes. Invite each student separately. The Family plan covers Premium for up to 3 students in one household." },
];
