import type { Faq } from "../components/FaqList";

// Every answer must match what the app does today. Check the code before changing one.

export const faqCategories = ["All", "How Aptora works", "ACT and SAT", "Pricing", "Student accounts", "Parent accounts", "Progress tracking", "Practice questions"] as const;

/** Full FAQ (/faq). */
export const faqs: Faq[] = [
  { cat: "How Aptora works", q: "How does Aptora decide what I study?", a: "Your diagnostic shows where you stand. Each day, your plan suggests the next lesson in your course, practice on the skill where your diagnostic was weakest, and a review of the diagnostic questions you missed." },
  { cat: "How Aptora works", q: "How long should I study each day?", a: "You choose a daily goal of 15, 30, 45 or 60 minutes in onboarding, and you can change it any time in Goals. Meeting it each day keeps your streak going." },
  { cat: "ACT and SAT", q: "Can I prepare for both the SAT and the ACT?", a: "Yes. Choose both during onboarding and pick which diagnostic to take first. Each exam has its own course, and you can add the other exam later in your account." },
  { cat: "ACT and SAT", q: "Does Aptora cover ACT Science and ACT Writing?", a: "Not at launch. The ACT course starts with English, Math and Reading. Science and Writing courses are planned for after launch." },
  { cat: "Pricing", q: "What does Aptora cost?", a: "There is a Free plan, and Pro at $25 a month with the price locked for as long as you stay subscribed. Paid plans aren't open yet, so there's nothing to pay today." },
  { cat: "Pricing", q: "Is there a free trial?", a: "No. The Free plan has no time limit, so you can use it for as long as you like before deciding on Pro." },
  { cat: "Pricing", q: "What is the Founding 100?", a: "The first 100 people to join the waitlist get Pro free, permanently, while spots remain. Create your Aptora account with the same email you used on the waitlist." },
  { cat: "Student accounts", q: "How old do I need to be to create an account?", a: "Aptora student accounts are for students 13 and older." },
  { cat: "Parent accounts", q: "How do I connect to my student?", a: "Send an invite from your parent account to the email your student uses for Aptora. Your student accepts it from their account and chooses what to share. You can't connect without their approval." },
  { cat: "Parent accounts", q: "Can parents see my answers or notes?", a: "No. Notes, bookmarks and individual answers are always private to the student. Parents see totals and trends in the areas you share." },
  { cat: "Progress tracking", q: "What does mastery mean?", a: "A skill is mastered when you answer hard questions on it correctly, then do it again at least a week later. Finishing a lesson and its checks makes a skill familiar, not mastered." },
  { cat: "Progress tracking", q: "Is my Aptora score an official SAT or ACT score?", a: "No. It's an estimate from Aptora's diagnostic. It's useful for tracking improvement but is not an official or guaranteed result." },
  { cat: "Practice questions", q: "Are these real SAT or ACT questions?", a: "No. They are original questions written to match the format, content and difficulty of each exam. Aptora is not affiliated with College Board or ACT, Inc." },
  { cat: "Practice questions", q: "Can I retry questions I got wrong?", a: "Yes. Missed practice and diagnostic questions go to Mistake review, where you can try them again. Each one clears once you get it right on two different days." },
];

/** Parents page FAQ. */
export const parentFaqs: Faq[] = [
  { q: "Does my student have to agree?", a: "Yes. Your account stays empty until your student accepts the invite. They pick which areas to share and can change or end sharing from their settings." },
  { q: "Can I see their answers or notes?", a: "No. Notes, bookmarks and individual answers always stay private. You see totals and trends, not what they typed." },
  { q: "Do I need to pay for a parent account?", a: "No. Parent accounts are free. Students can use the Free plan, or Pro at $25 a month." },
  { q: "Can I connect more than one student?", a: "Yes. Invite each student separately." },
];
