# Course UI progress

Branch `course-ui` (from `prototype`). Build prompt: CLAUDE_CODE_PROMPT.md (kept outside the repo).
A row is ticked only when it's built, tested, and compared with its boards at 1280 and 375.

Local tryout: `DJANGO_DEBUG=1 .venv/bin/python manage.py load_course_examples` loads the example lesson
`course-kit-example` (docs/examples/course). It isn't published in any course outline students browse.

## Gaps

- [x] 1. Lesson check public payload (`practice.public` with a per-student seed; no key before answering)
- [x] 2. Check returns the full reveal plus `trap`
- [x] 3. `courses.check` sends `{step, response, confidence}`
- [x] 4. Per-step passes (`LessonProgress.passed_steps`, migration 0014 carries `check_passed` over)
- [x] 5. Practice accepts every kind
- [x] 6. Admin shows other kinds read-only (preview plus key)
- [x] 7. `record_round` takes `seconds` (clamped per game, chunked for `record_study`)

## Phase 1: check shell and question kinds

- [x] Shared pieces: CheckShell, CourseTop (lesson header kept), CheckConfidence, CheckFeedback, CheckBar (lesson footer). MiniCheck is built with the video and trap blocks (Phase 2)
- [x] `mcq`, `spr` (CheckShell). Enter submits a typed answer.
- [x] `graph` (CheckGraph): point, line, pick_graph
- [x] `order` (CheckOrder)
- [x] `spot_mistake` (CheckSpot)
- [x] `highlight` (CheckEvidence)
- [x] `tap_fix` (CheckFix)
- [x] `match` (CheckMatch)

Checked in a lesson, a practice session (with reload), and mistake review, at 1280 and 375.

## Phase 2: lesson blocks

- [x] `video` (VideoBlock): YouTube, Cloudflare Stream and Mux embeds load only on play; chapters seek; captions on;
  watched at 90% (YouTube) or "I've watched it"; empty `video_id` shows coming soon with written steps; MiniCheck practice
- [x] `trap` (TrapSpotlight): trap and fix side by side, checklist, two practice questions (its `examples`, else bank
  questions whose distractors carry the code, never the lesson's own checks, else none)
- [x] `cheatsheet` (CheatSheet, CheatSheetPrint) plus per-unit printable page (`/app/units/:unit/cheatsheet`)
- [x] `cards` (LessonCards): existing decks, `progressApi.rate`
- [x] `mastery` (MasteryCheck) plus practice mode `mastery`: no feedback until the end, then pass or not yet by skill
  with review links. Levels still come from `update_mastery`. It never gates the lesson.

Checked in the example lesson at 1280 and 375 (no horizontal scroll). The video player with a real id was not
played here (it loads a third-party embed); its URL building is plain code shared with `/dev/course-kit`.

## Phase 3: simulators

- [x] Shared sim frame (`sims/frame.tsx`) and `sim` step kind; engines load with `lazy()`; server shapes in `learning/sims.py`
- [x] `graph` (SimGraph)
- [x] `unit_circle` (SimTrig)
- [x] `geometry` (SimGeometry)
- [x] `sentence_builder` (SimSentence)
- [x] `passage_annotator` (SimAnnotate)
- [x] `data_explorer` (SimData)
- [x] `number_line` (SimNumber)
- [x] `balance` (SimBalance)
- [x] `percent_bar` (SimPercent)
- [x] `function_machine` (SimFunction)
- [x] `shape` (SimShape)

Math is in `sims/*.math.ts` with tests (`npm run test:unit`, Node's built-in runner, no new dependency).
Every goal in `docs/examples/.../course-kit-sims.json` was met at 1280 with buttons and keys only; all 11 have
no horizontal scroll at 375.

## Phase 4: arcade games

- [x] Game kit installed (Tower, Kart, Boat, Boss, Obby), seconds passed through. The patch didn't apply to
  games.py and Games.tsx, so those edits were made by hand. All five played to the end at /dev/game-kit.
- [x] Obby server gate and ObbyCard on the Games page. `ObbyRun` (one per user per local day), `GET obby/`,
  `POST obby/start/` (403 unless today's goal is met and today's run isn't finished; a reload picks up the same
  run), `POST obby/finish/` (coins capped at `OBBY_MAX_COINS` = 150 per run; 409 without an open run). The card
  links to Practice when locked, `/app/games/obby` when open and the Ace customizer ("Customize Ace") when played.

## Phase 5: quick games

- [x] `a-or-b` (GameAorB): 60 seconds, A/B keys and left/right arrows, the fix shows on a miss
- [x] `beat-ace` (GameBeatAce): 5 rounds, answer then trap, both needed to win the round
- [x] `speed-sprint` (GameSprint): 90 seconds, a level every 3 right, +10 seconds for 5 in a row, accuracy per level
- [x] `trap-hunter` (GameTrapHunter): 8 cards, the bad line lights up with its fix after the pick
- [x] Wobble trap code (`partial_division`, in trap_codes.json)
- [x] ~~`GET games/<slug>/bank/`~~ removed in review: it sent practice questions with their answers and trap codes
  to the browser. Every game now keeps its own content (`games/quick.ts`).

## Phase 6

- [x] `/dev/course-kit` (dev builds only): every kind live plus Ready, Answer chosen, Confidence picked, Right,
  Wrong with the trap, Saving and a failed save; video (ready, watched, coming soon), trap spotlight and cheat sheet
  players, each block's preview and editor; all 11 sims with a chip per board state that starts the engine there.
  Transient board states (keyboard focus, dragging, picked up, tipped, doubled) are reached by using the live ones.
  Cards and mastery need the server, so they're checked in the example lesson.
- [x] docs/course-system.md and docs/codebase-brief.md
- [x] Example course file in docs/examples (passes `validate_course --root`)
- [x] Backend tests: every kind right, wrong and malformed in a lesson and in practice, no keys or trap names before
  answering, per-step gating, a second submit can't replace the first, mastery mode, obby gate, every game slug,
  round seconds capped by real time
- [x] Playwright at 1280 and 375 (`e2e/course-ui.spec.ts`): every kind by mouse and by keyboard, one goal per sim,
  the example lesson start to finish as a student, one round of every game (saved through the real route).
  Fails on console errors and sideways scroll. Needs a local student in `E2E_EMAIL`/`E2E_PASSWORD`.
- [x] Migrations 0014 to 0016 run on a copy of a prototype-era database with lesson progress: passed checks carried
  into `passed_steps`; steps, notes, time, completion, answers and sessions unchanged.

## Review fixes (Phase 6)

- Games bank removed (answer keys reached the browser).
- `record_round` credits no more study time than has passed since the student's previous round, so posting rounds
  back to back can't fill the daily goal and open the Obby.
- Order: after a move to the top or bottom, focus moved in a later animation frame, so a fast key press could
  land on another card's button. Focus now moves right after the render.
- Order feedback: a fully reversed list marked the first card as in place. A run of one card no longer counts.
- Match review text named graphs by their equation ("y = 2x + 1 – y = 2x + 1"). It now says "→ Graph C", as on screen.
- Mastery card: "Not yet , 1 of 5 right" lost its stray space.
- Kit page gutter matches the lesson player's 20px (the sim frame bleeds 20px on phones).

## Notes: where the repo and the prompt differ

- Confidence lines on the boards promise a "similar question tomorrow". The backend doesn't schedule that, so the
  app says what's true: a wrong first try goes to Mistake review.
- `record_study` takes at most 300 seconds a call, so a round's seconds are sent in pieces.
- Order feedback marks the longest run already in order as in place, and the rest as out of place.
- The boards' mastery result shows a per-lesson percent "estimate". The app shows each skill's real mastery level
  instead, labelled as an estimate, so no new score formula was added.
- "Most people take about 10 minutes" (mastery start card) was left out: there's no data behind it.
- "Tell me when it's ready" (video coming soon) was left out: nothing stores or sends that reminder.
- There's no Content-Security-Policy in the repo (Caddyfile sets none), so the video embeds needed no CSP change.
- New optional step fields beyond the prompt's shapes: video `steps` (written steps while coming soon), trap `wrong`,
  `right`, `bad`, and fix items `{t, d}`; cheat sheet items `{t, d, ex}`. The validator refuses any other field.
- Every Ace inside the app now passes `skin="student"`.
- Sim goals: `when` names values the engine reports (listed per engine in learning/sims.py). A number can be
  `{"min": n, "max": n}`, so "at least 5 below" is `{"gap": {"min": 5}}`. Graph's `through` and the function
  machine's `f` take `[x, y]`.
- A sim's state resets when the student leaves the step and comes back. Goals are a guide, never graded, so
  this wasn't worth a per-engine state format.
- The boards' sentence and annotator content and the balance equations are the defaults when a config leaves
  them out.
- The ObbyCard board's played state says "Spend coins on Ace". Nothing in the app sells anything for coins, so the
  button says "Customize Ace" instead. Coins are stored per run with a total, and nothing spends them yet.
- An Obby run adds no study time, XP or game round. It's a reward, not practice.
- Beat Ace and Trap Hunter need wrong worked steps. Bank questions don't carry those, so both use the hand-checked
  starter sets in `games/quick.ts`. Of the 9 practice questions in sat-linear-equations, 5 have trap codes and
  none use `distribution_error` or `partial_division`, so there was nothing to move over yet.
- The boards give Beat Ace and Trap Hunter different fourth traps, and Trap Hunter's ("Moved a term without
  changing its sign") overlaps with "Lost a negative sign". Both games use the same four: sign_error,
  distribution_error, partial_division and wrong_quantity ("Solved for the wrong thing").
- Board points (10 or 30 a right answer) are replaced by `Tally` points (100 times the streak multiplier), so the
  screen shows exactly what the server stores.
- In a lesson, an answer that was submitted is graded and stored on the server, but a reload shows the check fresh
  (or "already passed"). Practice sessions restore the submitted answer and its feedback.
- Graph-matching and pick-the-graph questions draw their graphs from data in the browser, so the answer can be
  worked out from that data. Keys still never reach the browser.
- Moving pieces in the arcade games and the Obby are the gameplay, so they keep moving with reduced motion on;
  decorative animation is off (index.css).
- Speed Sprint's +10 seconds for five in a row has no ceiling, so a very fast player can keep a round going. The
  server still counts at most 300 seconds and 120 answers per round.
- The timed quick games keep time with a wall-clock tick (`games/countdown.ts`), not animation frames: a throttled
  page kept rAF near 2 frames a second and the clock stalled. Each tick counts at most a second, so a hidden tab
  still pauses the round.
