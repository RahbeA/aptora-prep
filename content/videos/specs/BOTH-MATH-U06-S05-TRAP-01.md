---
video_id: BOTH-MATH-U06-S05-TRAP-01
title: Trap: The solution that doesn't check
type: TRAP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U06
skill_ids: [BOTH-MATH-U06-S05, ACT-MATH-U02-S04]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student checks every solution of a radical equation in the original equation and rejects the extraneous one instead of keeping both.

## Concepts
- Squaring both sides of an equation can create an extraneous solution: a number that solves the squared equation but not the original.
- The principal square root, sqrt(...), is never negative, so a solution that makes the other side negative must be thrown out.
- The fix: plug each candidate into the original equation before choosing.
- The same habit applies to logarithm equations (ACT-MATH-U02-S04), where an answer that puts a 0 or negative number inside a log does not check.

## Prerequisites
BOTH-MATH-U06-S05-EXP-01 (Rational and radical equations).

## Outline
- 0:00 The question on screen. "Can you beat Ace? Pause and pick."
- 0:15 Ace picks C, confident. Reveal: the answer is B.
- 0:25 Ace's work: square, factor, two answers. Where it went wrong: he never checked.
- 0:55 The check: x = 9 works; x = -3 gives 3 = -3, false.
- 1:20 The fix in one sentence. Quick note on log equations.
- 1:40 Recap and practice prompt.

## Script notes
- Squaring both sides is a legal move, but it is not reversible: both 3 = 3 and 3 = -3 become 9 = 9 after squaring. That is how a fake answer sneaks in.
- An extraneous solution is an answer the algebra produces that fails the original equation.
- sqrt(9) means the principal square root, which is 3, never -3. So sqrt(6x + 27) = x needs x to be 0 or positive.
- The fix in one sentence: after you square, plug every answer back into the original equation and keep only the ones that work.
- On ACT logarithm equations the same rule holds: an answer that makes the inside of a log 0 or negative is thrown out.

## Worked examples
### Worked example 1 (test level)
On screen: Which choice lists every value of x that satisfies sqrt(6x + 27) = x?
A. {-3}
B. {9}
C. {-3, 9}
D. {3, 9}
- Square both sides: 6x + 27 = x^2.
- Set to 0: x^2 - 6x - 27 = 0.
- Factor: (x - 9)(x + 3) = 0, so x = 9 or x = -3.
- Check x = 9: sqrt(48 + 27) = sqrt(81) = 9. True.
- Check x = -3: sqrt(-18 + 27) = sqrt(9) = 3, and 3 is not -3. False, so -3 is extraneous.
- Answer: B ({9}).
- A keeps only the extraneous answer. C (the trap) keeps both without checking. D treats sqrt(9) = 3 as making x = 3 a solution, but x = 3 gives sqrt(45), which is not 3.

## Traps to call out
- `extraneous_root` at 0:15 and 0:55: Ace keeps x = -3, which fails the original equation.

## Visuals
- 0:00 Blueprint grid. Question card with all four choices. A "Can you beat Ace?" banner and a 3 second countdown ring.
- 0:15 Ace taps C and gives a thumbs up. A red X lands on C; B glows green.
- 0:25 Ace's work in a column: "6x + 27 = x^2", "x^2 - 6x - 27 = 0", "(x - 9)(x + 3) = 0", "x = 9, x = -3". A spotlight on the empty space where a check should be.
- 0:55 Two check cards side by side: "x = 9: sqrt(81) = 9, check mark" | "x = -3: sqrt(9) = 3, not -3, X". Ace scratches his head and crosses out -3.
- 1:20 Fix card: "Squared? Check every answer in the original equation." Small note: "Same for logs: nothing 0 or negative inside a log."
- 1:40 Recap card, then the practice prompt card.

## Desmos segment
None

## Practice prompt
What value of x satisfies x + 3 = sqrt(x + 23)? (Enter your answer.)
Answer: 2. Square both sides: x^2 + 6x + 9 = x + 23, so x^2 + 5x - 14 = 0, and (x + 7)(x - 2) = 0. Check x = 2: 5 = sqrt(25) = 5, true. Check x = -7: -4 and sqrt(16) = 4, false, so -7 is extraneous.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
