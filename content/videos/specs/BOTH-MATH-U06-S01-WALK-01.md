---
video_id: BOTH-MATH-U06-S01-WALK-01
title: Function notation and evaluating functions: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U06
skill_ids: [BOTH-MATH-U06-S01]
target_minutes: 3
priority: 1
visual_style: blueprint-lab
---

## Goal
The student can evaluate a function at two inputs, one negative, and combine the outputs, working start to finish on a test-level question.

## Concepts
- f(x) means the output for input x, not f times x.
- Evaluate each piece separately, then combine.
- Put every substituted value in parentheses, especially negatives.
- A function does not have to give the same output for x and -x.

## Prerequisites
BOTH-MATH-U06-S01-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Plan: find h(-2), find h(2), then subtract.
- 0:30 Step 1: h(-2) with parentheses.
- 1:10 Step 2: h(2).
- 1:35 Step 3: subtract and match a choice.
- 1:50 Why each wrong choice is wrong, with Ace's trap.
- 2:30 On the ACT / On the SAT, and the Desmos check.
- 2:45 Recap and practice prompt.

## Script notes
- Read the question twice: it asks for h(-2) - h(2), a difference of two outputs, not a single output.
- Plan before computing: two evaluations, then one subtraction. Writing the plan keeps you from stopping after the first piece.
- h(-2): replace each x with (-2). 3(-2)^2 = 3(4) = 12. -2(-2) = +4. So h(-2) = 12 + 4 = 16.
- h(2): 3(2)^2 = 12, -2(2) = -4, so h(2) = 8.
- h(-2) - h(2) = 16 - 8 = 8.
- Some functions give the same output for x and -x (like x^2), but this one has a -3x term, so the outputs differ. Never assume; compute.
- On the ACT: 4 choices, so you can match 8 to C. On the SAT: the same question could be a student-produced response, where you enter 8 yourself, and Desmos is available for the whole Math section in Bluebook.

## Worked examples
### The problem
On screen: The function h is defined by h(x) = 3x^2 - 2x. What is the value of h(-2) - h(2)?
A. -16
B. 0
C. 8
D. 24
- Step 1: h(-2) = 3(-2)^2 - 2(-2) = 3(4) + 4 = 12 + 4 = 16.
- Step 2: h(2) = 3(2)^2 - 2(2) = 12 - 4 = 8.
- Step 3: h(-2) - h(2) = 16 - 8 = 8.
- Answer: C (8).
- A: -16 comes from writing 3(-2)^2 as -12 (squaring without parentheses), so h(-2) = -12 + 4 = -8, and -8 - 8 = -16. B: 0 assumes h(-2) and h(2) are equal. D: 24 adds the outputs (16 + 8) instead of subtracting.

## Traps to call out
- `substitution_error` at 1:50: Ace picks A after computing 3(-2)^2 as -12.
- `wrong_operation` at 1:50: choice D adds h(-2) and h(2) instead of subtracting.

## Visuals
- 0:00 Blueprint grid background. The problem card with all four choices.
- 0:15 A three-box plan: "h(-2)" then "h(2)" then "subtract".
- 0:30 The rule 3x^2 - 2x with each x replaced by (-2) in a bright color. Lines appear: "3(4) + 4", "= 16". The h(-2) box fills with 16.
- 1:10 Same layout for (2): "12 - 4 = 8". The h(2) box fills with 8.
- 1:35 "16 - 8 = 8", choice C highlighted.
- 1:50 Ace, who had circled A, watches "3(-2)^2 = 12" in green appear next to his "3(-2^2) = -12" in red and frowns, then moves his circle to C. Each wrong choice gets a one-line red label: A "no parentheses", B "assumed equal", D "added".
- 2:30 Two-column card: "On the ACT: 4 choices" | "On the SAT: may be enter-your-answer; Desmos for all of Math". Then the Desmos screen.
- 2:45 Recap: "Plan the pieces. Parentheses on negatives. Do the operation the question asks." Then the practice prompt card.

## Desmos segment
- Type `h(x)=3x^2-2x`. Desmos graphs the parabola.
- On a new line type `h(-2)-h(2)`. Desmos shows = 8.
- Optional: type `h(-2)` and `h(2)` on separate lines to see 16 and 8.

## Practice prompt
If k(x) = 3x^2 - x, what is the value of k(-1) + k(1)?
A. 0
B. 2
C. 4
D. 6
Answer: D (6). k(-1) = 3(-1)^2 - (-1) = 3 + 1 = 4. k(1) = 3(1)^2 - 1 = 2. 4 + 2 = 6. A comes from writing 3(-1)^2 as -3, so k(-1) = -3 + 1 = -2 and -2 + 2 = 0. B is k(1) alone. C is k(-1) alone.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
