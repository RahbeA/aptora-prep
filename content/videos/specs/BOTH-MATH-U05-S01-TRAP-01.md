---
video_id: BOTH-MATH-U05-S01-TRAP-01
title: Trap: The second solution
type: TRAP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U05
skill_ids: [BOTH-MATH-U05-S01, BOTH-MATH-U05-S02, BOTH-MATH-U01-S06]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student never divides both sides of an equation by the variable, and always looks for every solution of a quadratic (or absolute value) equation.

## Concepts
Dividing both sides by x is only allowed if x is not 0, so it silently throws away the solution x = 0.
The safe move: get 0 on one side and factor out the common x.
A quadratic can have two solutions; factoring, the quadratic formula (with its plus or minus) and absolute value equations all produce two candidates.
Square roots work the same way: x^2 = 25 means x = 5 or x = -5.

## Prerequisites
BOTH-MATH-U05-S01-EXP-01.

## Outline
- 0:00 The question on screen; viewer gets a few seconds to pick
- 0:12 Ace divides both sides by x, gets x = 6, and picks A
- 0:25 Reveal: plug in x = 0 and it works too
- 0:45 Why: dividing by x assumes x is not 0
- 1:00 The fix, worked in full: zero on one side, factor out x
- 1:30 Fix in one sentence, and practice prompt

## Script notes
- The equation x^2 = 6x has the variable on both sides. Dividing both sides by x gives x = 6, which is a real solution, so it feels finished.
- But x = 0 also works: 0^2 = 0 and 6 times 0 = 0. Dividing by x quietly assumed x was not 0, so that solution vanished.
- The fix: subtract 6x to get x^2 - 6x = 0, factor out x to get x(x - 6) = 0, and use the zero product property: x = 0 or x = 6.
- Same habit elsewhere: x^2 = 25 has solutions 5 and -5; the plus or minus in the quadratic formula gives two roots; an absolute value equation like |x - 2| = 3 gives x = 5 and x = -1.
- The fix in one sentence: never divide by the variable; move everything to one side and factor so every solution shows up.

## Worked examples
### Worked example 1 (test level)
On screen:
What are all the solutions to the equation x^2 = 6x?
A) x = 6 only
B) x = 0 and x = 6
C) x = -6 and x = 6
D) x = 0 only

Steps:
1. Subtract 6x from both sides: x^2 - 6x = 0.
2. Factor out x: x(x - 6) = 0.
3. Zero product property: x = 0 or x - 6 = 0, so x = 0 or x = 6.
4. Check x = 0: 0 = 0. Check x = 6: 36 = 36.

Answer: B) x = 0 and x = 6.

Why the wrong choices are wrong:
- A) 6 only: divides both sides by x and loses x = 0.
- C) -6 and 6: treats the equation like x^2 = 36 and takes plus or minus 6. Check x = -6: 36 on the left, -36 on the right.
- D) 0 only: spots that 0 works and stops looking.

## Traps to call out
- `missed_root` at 0:12 and 0:45: dividing by x drops the solution x = 0 (choice A); choice D stops after one root the other way.

## Visuals
- 0:00 Question card with choices A to D and a 5 second countdown ring.
- 0:12 Ace at a whiteboard writes "divide by x", cancels one x on each side, writes x = 6 and taps A confidently.
- 0:25 Check panel: x = 0 gives 0 = 0 with a green check. Ace's eyebrows shoot up.
- 0:45 The step "divide by x" with a red warning tag: "Only allowed if x is not 0."
- 1:00 Correct solve in three lines; x(x - 6) = 0 with arrows to x = 0 and x = 6, both boxed.
- 1:30 Fix card: "Never divide by the variable. Zero on one side, then factor."

## Desmos segment
None.

## Practice prompt
The equation 3x^2 = 12x has two solutions. What is the sum of the solutions?

Answer: 4. Subtract 12x: 3x^2 - 12x = 0. Factor: 3x(x - 4) = 0. So x = 0 or x = 4, and the sum is 4. Dividing by 3x would give only x = 4; the sum is the same here, but only because the lost root is 0, so the habit still matters.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
