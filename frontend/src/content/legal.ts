/**
 * Terms and Privacy text. DRAFT: Rahbe must review it (ideally with a lawyer) before it is published.
 * The audience includes teens. Keep every line true about what the product does today, and keep
 * the version in step with TERMS_VERSION in backend/accounts/consent.py.
 *
 * Section 3 matches billing/gating.py as wired in the gating PR: one free full-length test, Pro for the rest;
 * no course unit is gated. If Rahbe later marks units as Pro, add them here.
 * Sections 3-7 (Free, Pro and billing) are a DRAFT for legal review before Stripe live keys. Each line matches
 * the code as of B2 (#55):
 * - Price lock: a subscription keeps the Stripe price it started on; the app shows that price from
 *   Subscription.price. A new Checkout (after canceling) uses the price configured at that time.
 * - Cancel: "Manage subscription" opens the Stripe customer portal. "Pro stays on until the end of the paid
 *   period" is true only while the portal is set to cancel at period end (Stripe dashboard setting).
 * - past_due keeps Pro while Stripe retries a failed renewal; if the retries fail Stripe cancels it.
 * - Deleting either account cancels at once (billing.cancel.stop_billing); unlinking never does.
 * - Refunds the code promises today. Each is audited with needs_refund, and ops refunds it by hand in the
 *   Stripe dashboard: the duplicate subscription's charge, otherwise what was paid for the current billing
 *   period (the latest invoice), to the card that paid. The cases, and the email that says so:
 *   a duplicate subscription it cancels (webhooks.REFUND_BODY); a payment for a student account that no longer
 *   exists (ORPHAN_BODY); and any subscription on a closed (under-13) account, whoever paid, canceled by a
 *   webhook or by the closure itself (CLOSED_BODY to a parent who paid). A student who paid for it themselves
 *   gets no email: a closed under-13 account is never contacted again, and the audit row
 *   (notice: webhooks.SELF_PAID_NOTICE) tells ops to refund the paying card without notice. Cancels from
 *   deleting an account are not refunded. §7 says the same.
 * Decisions for Rahbe before publishing: any wider refund policy (e.g. a first-payment window), sales tax,
 * and bumping TERMS_VERSION so people accept the new version.
 */
export const legalUpdated = "Draft, not final · Last updated December 2026 · Version 2026-12-draft";

export const terms = [
  { h: "1. Using Aptora", p: "Aptora provides ACT and SAT preparation content, practice and progress tracking. You must be 13 or older to create an account. Aptora is not available to children under 13." },
  { h: "2. Your account", p: "Keep your password secure and do not share your account. You are responsible for activity on your account. A parent account can connect to a student account only after the student accepts." },
  { h: "3. Free and Pro", p: "The Free plan costs nothing and has no time limit. It includes one full-length practice test. Starting it uses it, even if you don't finish. Each section is timed: once a section starts, its clock keeps running even if you leave, and the section is submitted when time runs out. You can come back later to the sections you haven't started. Pro adds every other full-length practice test. A test you have already started stays open to you whatever your plan. Founding 100 members get Pro free for good and never pay. Parent accounts are always free. Until we turn payments on, Pro can't be bought, and every full-length test is open to everyone." },
  { h: "4. Paying for Pro", p: "Pro is a subscription that renews automatically each billing period, monthly unless the price you're shown says otherwise. The price is shown before you pay. Payments are handled by Stripe; Aptora never sees or stores your card number. A parent can pay for a student's Pro through a link the student sends. The parent doesn't need to be connected to the student's account to pay, and paying doesn't connect them. The person who pays manages the subscription." },
  { h: "5. Your price stays the same", p: "Your price is locked for as long as your subscription stays active: if we raise the price of Pro, you keep paying the price you signed up at. If you cancel and subscribe again later, the new subscription is at the price at that time." },
  { h: "6. Canceling", p: "You can cancel any time under Manage subscription in Settings, with no cancellation fee. Pro stays on until the end of the period you've already paid for, and you won't be charged again. If a renewal payment fails, Pro stays on while Stripe tries the payment again; if it still fails, the subscription ends. Deleting your account cancels any subscription on it straight away, including one a parent pays for. Disconnecting a parent and a student doesn't cancel a subscription; it keeps going until the person who pays cancels it." },
  { h: "7. Refunds", p: "Payments for a period that has started aren't refunded, including when you cancel or delete your account partway through, unless the law requires it. If a second Pro subscription is started for the same account by mistake, we cancel it and refund any charge for it. If a payment goes through after a student's account was deleted, or we close an account because its owner is under 13, we cancel the subscription on it and refund what was paid for the current billing period to the card that paid. A parent who paid is told by email; we don't contact an account we closed because its owner is under 13. If you think you were charged in error, contact us through the Contact page." },
  { h: "8. Content and scores", p: "All questions are written by Aptora. The Aptora score is an estimate on each exam's own scale and is not an official SAT or ACT score. SAT is a trademark of College Board and ACT is a trademark of ACT, Inc.; neither is affiliated with Aptora." },
  { h: "9. Acceptable use", p: "Do not copy, resell or redistribute Aptora content, or attempt to access other users’ data." },
  { h: "10. Changes", p: "We may update these terms. The date at the top shows when they last changed." },
];

export const privacy = [
  { h: "What we collect", p: "Account details: your name, email, account type (student or parent), grade, and your birth month and year. Study details you choose to give us, such as your exam, test date and target score. Your learning activity: answers, time spent and skill progress. Product usage events that we record ourselves, such as signing up, finishing a lesson or viewing a page, stored in our own database. If you join the waitlist, your first name and email, whether you're a student, parent or educator, and, if you joined from a quiz or practice test, your score on it. We also keep IP addresses in security logs." },
  { h: "Age and terms", p: "Aptora is not for children under 13. Signup asks for your birth month and year, never your full date of birth. If you may be under 13, we don't create an account and don't save what you entered. If the owner of an existing account tells us they are under 13, we close the account; a parent or guardian can contact us to have it deleted. When you accept the Terms and this Privacy Policy, we record when you accepted and which version." },
  { h: "How you found us", p: "On your first visit we set a first-party cookie named aptora_ft that lasts 30 days. It holds only the campaign details in the link you followed (such as utm_source, series and episode), the page you landed on and the website that sent you, without any query string. It holds no name, email or other personal details. If you join the waitlist or create an account, these details are saved with it so we can see which videos and links bring people to Aptora. If the link had a referral code in it (the ref= part), we also save that code with your waitlist signup or account, so we can see who sent you." },
  { h: "How we use it", p: "To run your account, personalize your practice, show your progress and improve our content. We do not sell personal data, do not show ads, and do not use third-party advertising or analytics trackers. When Google sign-in is turned on, the login and signup pages load Google's Firebase sign-in code so you can choose “Continue with Google”." },
  { h: "Services we use", p: "Railway hosts the site and its database. Emails are sent through an email delivery service. If you pay for Pro, Stripe handles the payment and your card details. To set up the payment we send Stripe your email address and your Aptora account number (user id), and we keep only what Stripe tells us about the subscription, such as its status, price and renewal date. If you choose “Continue with Google”, Google handles that sign-in." },
  { h: "Parent access", p: "A connected parent sees only the categories the student chooses to share: study time and streaks, course and skill progress, practice test results, goals, and areas needing attention." },
  { h: "Asking a parent to pay", p: "If a student sends a parent a link to pay for Pro, a parent account that opens it sees the student's first name, whether they already have Pro, and the note the student wrote. It doesn't show their email, and paying doesn't connect the parent to the student's account or show their progress. The parent who pays sees that student's Pro status and renewal date in their own settings." },
  { h: "Your choices", p: "You can download your data or delete your account in Settings, under Privacy. Deleting your account removes it and your learning history from Aptora. Copies can remain in our database backups for a time. Our security audit log keeps a record that the account was deleted, including its email address." },
  { h: "Contact", p: "Questions about privacy can be sent through the Contact page." },
];

export const contactTopics = ["General question", "Parent accounts", "Report a problem with a question", "Schools and partnerships"] as const;
