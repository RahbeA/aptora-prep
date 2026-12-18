/**
 * Terms and Privacy text. DRAFT: Rahbe must review it (ideally with a lawyer) before it is published.
 * The audience includes teens. Keep every line true about what the product does today, and keep
 * the version in step with TERMS_VERSION in backend/accounts/consent.py.
 */
export const legalUpdated = "Draft, not final · Last updated December 2026 · Version 2026-12-draft";

export const terms = [
  { h: "1. Using Aptora", p: "Aptora provides ACT and SAT preparation content, practice and progress tracking. You must be 13 or older to create an account. Aptora is not available to children under 13." },
  { h: "2. Your account", p: "Keep your password secure and do not share your account. You are responsible for activity on your account. A parent account can connect to a student account only after the student accepts." },
  { h: "3. Plans and billing", p: "Aptora is free to use. A paid Pro plan is planned but can't be bought yet. These terms will be updated to cover billing before it can be." },
  { h: "4. Content and scores", p: "All questions are written by Aptora. The Aptora score is an estimate on each exam's own scale and is not an official SAT or ACT score. SAT is a trademark of College Board and ACT is a trademark of ACT, Inc.; neither is affiliated with Aptora." },
  { h: "5. Acceptable use", p: "Do not copy, resell or redistribute Aptora content, or attempt to access other users’ data." },
  { h: "6. Changes", p: "We may update these terms. The date at the top shows when they last changed." },
];

export const privacy = [
  { h: "What we collect", p: "Account details: your name, email, account type (student or parent), grade, and your birth month and year. Study details you choose to give us, such as your exam, test date and target score. Your learning activity: answers, time spent and skill progress. Product usage events that we record ourselves, such as signing up, finishing a lesson or viewing a page, stored in our own database. If you join the waitlist, your first name and email, whether you're a student, parent or educator, and, if you joined from a quiz or practice test, your score on it. We also keep IP addresses in security logs." },
  { h: "Age and terms", p: "Aptora is not for children under 13. Signup asks for your birth month and year, never your full date of birth. If you may be under 13, we don't create an account and don't save what you entered. If the owner of an existing account tells us they are under 13, we close the account; a parent or guardian can contact us to have it deleted. When you accept the Terms and this Privacy Policy, we record when you accepted and which version." },
  { h: "How you found us", p: "On your first visit we set a first-party cookie named aptora_ft that lasts 30 days. It holds only the campaign details in the link you followed (such as utm_source, series and episode), the page you landed on and the website that sent you, without any query string. It holds no name, email or other personal details. If you join the waitlist or create an account, these details are saved with it so we can see which videos and links bring people to Aptora. If the link had a referral code in it (the ref= part), we also save that code with your waitlist signup or account, so we can see who sent you." },
  { h: "How we use it", p: "To run your account, personalize your practice, show your progress and improve our content. We do not sell personal data, do not show ads, and do not use third-party advertising or analytics trackers. When Google sign-in is turned on, the login and signup pages load Google's Firebase sign-in code so you can choose “Continue with Google”." },
  { h: "Services we use", p: "Railway hosts the site and its database. Emails are sent through an email delivery service. If you choose “Continue with Google”, Google handles that sign-in." },
  { h: "Parent access", p: "A connected parent sees only the categories the student chooses to share: study time and streaks, course and skill progress, practice test results, goals, and areas needing attention." },
  { h: "Your choices", p: "You can download your data or delete your account in Settings, under Privacy. Deleting your account removes it and your learning history from Aptora. Copies can remain in our database backups for a time. Our security audit log keeps a record that the account was deleted, including its email address." },
  { h: "Contact", p: "Questions about privacy can be sent through the Contact page." },
];

export const contactTopics = ["General question", "Parent accounts", "Report a problem with a question", "Schools and partnerships"] as const;
