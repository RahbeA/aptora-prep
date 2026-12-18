---
video_id: ACT-MATH-U00-S03-TRAP-01
title: Trap: Check every condition
type: TRAP
test: ACT
section: MATH
unit_id: ACT-MATH-U00
skill_ids: [ACT-MATH-U00-S03, BOTH-MATH-U03-S01, BOTH-MATH-U01-S03]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student tests a plugged-in answer choice against every condition in the question before picking it, not just the first one.

## Concepts
A question with two equations (or a compound inequality) gives two conditions, and the answer has to meet both.
Wrong choices are often built to pass one condition and fail the other.
A choice that passes the first check is only a candidate until it passes the second.
A quick table, one column per condition, makes it hard to skip a check.

## Prerequisites
ACT-MATH-U00-S03-EXP-01.

## Outline
- 0:00 The question on screen; viewer gets a few seconds to pick
- 0:12 Ace starts with B, checks the first equation, and picks B
- 0:25 Reveal: B fails the second equation
- 0:45 Why: one condition checked, two given
- 1:00 The fix, worked in full: a two-column check table
- 1:35 Fix in one sentence, and practice prompt

## Script notes
- Plugging in the answers means putting a choice into the question and seeing whether it works. "Works" means every condition comes out true.
- Here there are two conditions: 3x + 2y = 16 and x - y = 7. A choice is right only if it makes both equations true.
- Ace does the first half well. He starts with B, as the strategy says, and 3(4) + 2(2) = 12 + 4 = 16. That is true, so he stops. But 4 - 2 = 2, not 7, so B is wrong.
- Choices A and B were built to pass the first equation. Choice C passes only the second. Only D passes both.
- The habit: draw a small table with one column per condition. Fill in every box for a choice before you circle it.
- The same trap shows up in compound inequalities such as 1 < 3x - 5 <= 10: a value can pass the left part and fail the right part.
- The fix in one sentence: a choice is the answer only after it passes every condition in the question.

## Worked examples
### Worked example 1 (test level)
On screen: Which ordered pair (x, y) satisfies both equations below?
3x + 2y = 16
x - y = 7
A. (2, 5)
B. (4, 2)
C. (8, 1)
D. (6, -1)

Steps:
1. Test B in the first equation: 3(4) + 2(2) = 12 + 4 = 16. True.
2. Test B in the second equation: 4 - 2 = 2, not 7. B fails.
3. Test D in the first equation: 3(6) + 2(-1) = 18 - 2 = 16. True.
4. Test D in the second equation: 6 - (-1) = 6 + 1 = 7. True. D passes both.
5. Same answer by solving: from x - y = 7, x = y + 7. Then 3(y + 7) + 2y = 16, so 5y + 21 = 16, 5y = -5, y = -1 and x = 6.

Answer: D ((6, -1)).

Why the wrong choices are wrong:
- A. (2, 5): 3(2) + 2(5) = 16 passes the first equation, but 2 - 5 = -3, not 7.
- B. (4, 2): 3(4) + 2(2) = 16 passes the first equation, but 4 - 2 = 2, not 7. This is Ace's pick.
- C. (8, 1): 8 - 1 = 7 passes the second equation, but 3(8) + 2(1) = 26, not 16.

## Traps to call out
- `partial_check` at 0:12 and 0:45: Ace checks only the first equation for B and stops; A also passes only the first equation and C passes only the second.

## Visuals
- 0:00 Blueprint grid background. Question card with choices A to D and a 5 second countdown ring.
- 0:12 Ace at a whiteboard writes "3(4) + 2(2) = 16" with a check mark, circles B, and taps it confidently.
- 0:25 A second line appears under Ace's work: "4 - 2 = 2, not 7" with a red X. Ace's smile drops.
- 0:45 Callout: "Two conditions. Ace checked one."
- 1:00 Check table, columns "Choice | 3x + 2y = 16? | x - y = 7?", rows: A yes no, B yes no, C no yes, D yes yes. Row D turns green and D is boxed.
- 1:35 Fix card: "Every condition, every choice you pick." Then the practice prompt card.

## Desmos segment
- Type `3x+2y=16`: a line appears.
- Type `x-y=7`: a second line appears. Click the point where they cross: (6, -1), matching choice D.

## Practice prompt
Which of the following values of x satisfies 1 < 3x - 5 <= 10?
A. 1
B. 2
C. 5
D. 6

Answer: C (5). 3(5) - 5 = 10, and 1 < 10 <= 10 is true (10 <= 10 holds). A: 3(1) - 5 = -2 passes the right part but fails 1 < -2. B: 3(2) - 5 = 1 passes the right part but fails 1 < 1, since the left sign is strict. D: 3(6) - 5 = 13 passes the left part but fails 13 <= 10. Each wrong choice passes one condition only.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
