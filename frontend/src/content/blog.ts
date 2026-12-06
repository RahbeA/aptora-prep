/** Blog posts. Each `body` block is either a heading (h) or a paragraph (p). Newest first. */
export type BlogPost = {
  slug: string;
  cat: string;
  title: string;
  date: string;
  read: string;
  author: string;
  excerpt: string;
  body: ({ h: string } | { p: string })[];
};

export const blogCategories = ["All", "TEST CHOICE", "READING AND WRITING", "MATH", "STUDY HABITS", "TEST DAY", "FOR PARENTS"] as const;

export const posts: BlogPost[] = [
  {
    slug: "sat-vs-act", cat: "TEST CHOICE", title: "SAT or ACT? How to pick the test that fits you", date: "Nov 24, 2026", read: "6 min read", author: "Aptora team",
    excerpt: "Both tests are accepted everywhere. The better choice comes down to pacing, the kind of math you like, and whether science passages help or hurt you.",
    body: [
      { p: "Every four-year college in the US accepts both the SAT and the ACT, and none prefers one over the other. That means the right test is the one where you score higher." },
      { h: "Start with pacing" },
      { p: "The ACT gives you less time per question. If you work carefully and run out of time on timed tests, the digital SAT’s adaptive modules may suit you better." },
      { h: "Look at the math" },
      { p: "The ACT covers more geometry and trigonometry. The SAT leans harder on algebra and data analysis and lets you use a calculator for the whole Math section." },
      { h: "Take one diagnostic of each" },
      { p: "The quickest way to decide is to take a diagnostic for both tests and compare where you land. Skills you build for one carry over to the other." },
    ],
  },
  {
    slug: "transitions", cat: "READING AND WRITING", title: "The three-step trick for transition questions", date: "Nov 17, 2026", read: "4 min read", author: "Aptora team",
    excerpt: "Summarize each sentence, name the relationship, then pick the word. It turns a guess into a rule.",
    body: [
      { p: "Transition questions ask which word best connects two ideas. Most wrong answers come from reading too fast and missing how the ideas relate." },
      { h: "Summarize, name, pick" },
      { p: "Summarize each sentence in a few words. Decide whether the second one continues, contrasts with, or results from the first. Then choose the word that matches that relationship." },
      { p: "If the second idea is surprising given the first, you want contrast: however, even so, nevertheless." },
    ],
  },
  {
    slug: "study-plan", cat: "STUDY HABITS", title: "How to build a study plan you’ll actually follow", date: "Nov 10, 2026", read: "5 min read", author: "Aptora team",
    excerpt: "Thirty focused minutes a day beats a four-hour cram on Sunday. Here’s how to make it stick.",
    body: [
      { p: "Short, regular sessions help you remember more than long, occasional ones. Spacing practice over days gives your memory time to consolidate." },
      { h: "Pick a fixed time" },
      { p: "Attach study to something you already do, like right after dinner. A fixed time removes the daily decision." },
      { h: "Work on weak skills first" },
      { p: "Start each session with the skill you’re most likely to miss on test day, while your focus is freshest." },
    ],
  },
  {
    slug: "test-day", cat: "TEST DAY", title: "What to do the night before and the morning of", date: "Nov 3, 2026", read: "3 min read", author: "Aptora team",
    excerpt: "Pack your bag, charge your device, sleep. The last 24 hours are about logistics, not learning.",
    body: [
      { p: "By the night before, your score is mostly set. The goal now is to arrive calm and on time." },
      { h: "The night before" },
      { p: "Pack your admission ticket, photo ID, a charged device for the digital SAT, a calculator, snacks and water. Then stop studying and go to bed at your usual time." },
      { h: "The morning of" },
      { p: "Eat breakfast, leave early, and do two or three easy warm-up questions to get your brain moving." },
    ],
  },
  {
    slug: "desmos", cat: "MATH", title: "Using the built-in graphing calculator on the digital SAT", date: "Oct 27, 2026", read: "5 min read", author: "Aptora team",
    excerpt: "Graphing both sides of an equation can turn a messy algebra problem into a ten-second check.",
    body: [
      { p: "The digital SAT includes a graphing calculator for the whole Math section. Knowing when to use it saves real time." },
      { h: "Systems and intersections" },
      { p: "Type each equation on its own line. The point where the graphs cross is the solution to the system." },
      { p: "Use it to check answers too. If an algebra solution doesn’t match the graph, look for a sign error." },
    ],
  },
  {
    slug: "parents-help", cat: "FOR PARENTS", title: "How to support your teen’s test prep without nagging", date: "Oct 20, 2026", read: "4 min read", author: "Aptora team",
    excerpt: "Ask about what they learned, not how long they studied. Small habits make a bigger difference than pressure.",
    body: [
      { p: "Most students respond better to curiosity than to reminders. A short weekly check-in works better than daily questions." },
      { h: "Ask them to teach you" },
      { p: "Asking “what’s one thing you learned this week?” helps them remember it and shows you’re interested in the learning, not just the score." },
      { h: "Protect practice test time" },
      { p: "Full-length practice tests take over two hours. Help keep that block free and quiet." },
    ],
  },
];

export const findPost = (slug: string) => posts.find((p) => p.slug === slug);
export const categoryLabel = (c: string) => (c === "All" ? "All" : c.charAt(0) + c.slice(1).toLowerCase());
