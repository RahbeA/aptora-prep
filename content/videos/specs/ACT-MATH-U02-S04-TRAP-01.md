---
video_id: ACT-MATH-U02-S04-TRAP-01
title: Trap: Logs don't distribute
type: TRAP
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S04]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student never splits log(a + b) into log(a) + log(b), and uses the log rules only in the forms they actually take.

## Concepts
log is a function, not a number multiplying what is inside, so it does not distribute over a sum: log(a + b) is not log(a) + log(b).
A sum of logs is the log of a product: log(a) + log(b) = log(ab).
There is no rule that simplifies log(a + b); work out the inside first.
The same trap runs backward when solving: log(x) + log(x + 2) is log(x(x + 2)), not log(2x + 2).

## Prerequisites
ACT-MATH-U02-S04-EXP-01.

## Outline
- 0:00 The question on screen; viewer gets a few seconds to pick
- 0:12 Ace splits log(a + b) into log(a) + log(b) and picks A
- 0:25 Reveal: 5 is log(ab), the log of the product, not the sum
- 0:45 Why: log is a function, not a multiplier, so it doesn't distribute
- 1:00 The fix, worked in full: find a and b, add, then take the log
- 1:30 Fix in one sentence, and practice prompt

## Script notes
- 3(a + b) = 3a + 3b because 3 is a number multiplying the parentheses. log(a + b) looks the same, but log is not a number. It is a function: it asks "10 to what power gives this?"
- Ace's version: log(a + b) = log(a) + log(b) = 3 + 2 = 5. But log(a) + log(b) is the log of the product: log(ab) = log(1000 x 100) = log(100000) = 5. So 5 answers a different question.
- The fix: turn each log back into a number. log(a) = 3 means a = 10^3 = 1000. log(b) = 2 means b = 10^2 = 100. Then a + b = 1100, and the answer is log(1100), a little more than 3 (about 3.04). It must be between log(1000) = 3 and log(10000) = 4.
- Multiplying the logs, 3 x 2 = 6, has no rule behind it either. And 1100 is the inside, not its log.
- The fix in one sentence: logs split only over multiplication and division, never over addition or subtraction, so work out a sum inside the log first.

## Worked examples
### Worked example 1 (test level)
On screen:
If log(a) = 3 and log(b) = 2, what is the value of log(a + b)?
A. 5
B. log(1100)
C. 6
D. 1100

Steps:
1. log with no base means base 10. log(a) = 3, so a = 10^3 = 1000.
2. log(b) = 2, so b = 10^2 = 100.
3. a + b = 1000 + 100 = 1100.
4. So log(a + b) = log(1100), about 3.04.
5. Sense check: 1100 is between 1000 and 10000, so its log is between 3 and 4.

Answer: B (log(1100)).

Why the wrong choices are wrong:
- A (5): splits log(a + b) into log(a) + log(b). That sum is log(ab) = log(100000) = 5, the log of the product.
- C (6): multiplies the two logs, 3 x 2. No log rule does that.
- D (1100): is a + b, the inside, not its log.

## Traps to call out
- `log_rule` at 0:12 and 0:45: Ace distributes log over a sum and picks A; choice C multiplies logs.
- `log_definition` at 1:00: choice D stops at the inside, 1100, and never takes the log.

## Visuals
- 0:00 Question card with choices A to D and a 5 second countdown ring.
- 0:12 Ace at a whiteboard draws distribution arrows from "log" to the a and to the b, writes "3 + 2 = 5", and taps A confidently.
- 0:25 Panel: "log(a) + log(b) = log(ab) = log(100000) = 5". A label points at it: "that's the product, not the sum". Ace's smile drops.
- 0:45 Side by side: "3(a + b) = 3a + 3b" with a green check, and "log(a + b) = log a + log b" with a big red X. Caption: "log is a function, not a multiplier."
- 1:00 Correct solve: "a = 10^3 = 1000", "b = 10^2 = 100", "a + b = 1100", "log(1100), about 3.04". A number line with 3 and 4 marked and 3.04 just past 3. Choice B boxed with a green check.
- 1:30 Fix card: "Logs split over x and /, never over + or -. Work out the inside first."

## Desmos segment
None.

## Practice prompt
What is the solution set of log_2(x) + log_2(x + 2) = 3?
A. {3}
B. {-4, 2}
C. {2}
D. {-4}

Answer: C ({2}). The sum of logs is the log of the product: log_2(x(x + 2)) = 3, so x(x + 2) = 2^3 = 8. Then x^2 + 2x - 8 = 0, (x + 4)(x - 2) = 0, and x = 2 or x = -4. x = -4 makes log_2(-4) undefined, so only 2 is left. Check: log_2(2) + log_2(4) = 1 + 2 = 3. A falls for the trap in reverse: it writes log_2(x + x + 2) = 3, so 2x + 2 = 8 and x = 3 (but log_2(3) + log_2(5) = log_2(15), not 3). B keeps the root that fails the check. D keeps only the failing root.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
