# Local walkthrough, Dec 18 2026

`course-ui` at 4cf30cb, run locally against a throwaway Postgres database. One test student and one test parent, both made locally.

## Worked
- Student sign-up, email code, onboarding (ACT, Kentucky state ACT date, study days, daily goal)
- ACT diagnostic: four sections, optional Science, results with score, priorities and per-question explanations
- Home: up-next lesson, today's plan, daily game, countdown
- Lessons: an existing lesson end to end, and the new draft lessons (once published locally): trap spotlight, "video coming soon" placeholders, worked examples, checks
- Desmos: the lesson calculator works once `VITE_DESMOS_API_KEY` is set, and falls back cleanly without it
- Games (A or B played), ACT practice test section, score report with skills to work on
- Progress page
- Parent sign-up, invite by email, student accepts and picks what to share, parent dashboard

## Broken or wrong
1. **Fresh database loads no draft lessons.** `deploy/start.sh` runs `load_content` before `import_course_map`, so on a new database (staging, the Dec 28 cutover) the drafts are skipped until the next deploy. Fix: run `load_content` after the course-map import.
2. **Published lessons can lock behind unpublished ones.** A lesson whose prerequisite lesson is still a draft shows a lock, and its "Go to …" link 404s (the skill page only exists once its lesson is published). This breaks unit-by-unit publishing. Fix: ignore prerequisites with no published lesson, or publish in prerequisite order.
3. **Recommends ACT Science to a student who skipped Science.** After the first lesson, the up-next lesson and the Learn page both switch to ACT Science. Seen with only the 9 older lessons live; recheck after publishing, but skipped Science should be ranked last.
4. **No calculator in the ACT diagnostic.** The Math section says a calculator is allowed, but the diagnostic page never shows the calculator (the practice test and lessons do).
5. **Test time doesn't count toward the daily goal or streak.** `act_dx.py` and `act_runner.py` never record study time; only lessons, practice and the SAT test do.
6. **Two different scores on Progress.** "Your Aptora score 14" sits next to "Predicted score 17", and predicted English rose to 17 right after a practice English section scored 1 (0 of 50 right, 49 blank). The predictor's handling of blanks needs a check.

## Smaller
7. `/app` is a 404, and the 404 page inside the app shows the public header (Log in, Join the waitlist) while signed in.
8. Game cards show the wrong skill: A or B (punctuation) says "Linear equations in one variable".
9. Onboarding pre-selects SAT; launch is ACT-first.
10. Invite emails always link to aptoraprep.com, so staging emails would send people to production.
11. On `course-ui`, `frontend/vite.config.ts` hardcodes the API on port 8000 (the other project's port). Your main checkout has an uncommitted fix for this.

## Not covered
Payments (#50, #55 not merged; every practice test is currently free), Google sign-in (no Firebase config locally), phone and Chromebook sizes, Actillion, flashcards, question bank, password reset, the SAT side.
