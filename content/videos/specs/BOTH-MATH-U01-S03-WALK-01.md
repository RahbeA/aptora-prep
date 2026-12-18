---
video_id: BOTH-MATH-U01-S03-WALK-01
title: Solving linear and compound inequalities: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U01
skill_ids: [BOTH-MATH-U01-S03]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can solve a compound inequality whose middle has a negative x-coefficient, flip both signs at the right moment, and pick the interval with the correct open and closed ends.

## Concepts
A compound inequality like a < expression <= b is two inequalities that must both be true.
Whatever you do to the middle, do to all three parts.
Dividing or multiplying by a negative number reverses both inequality signs.
After flipping, rewrite the answer from smallest to largest, keeping each sign attached to its number.
Check an endpoint: a strict sign (<) leaves the endpoint out; a non-strict sign (<=) keeps it in.

## Prerequisites
BOTH-MATH-U01-S01 (video BOTH-MATH-U01-S01-EXP-01). Video BOTH-MATH-U01-S03-EXP-01.

## Outline
- 0:00 The question on screen; Ace divides by -3 without flipping and picks D
- 0:15 Step 1: subtract 5 from all three parts
- 0:40 Step 2: divide all three parts by -3 and flip both signs
- 1:10 Step 3: rewrite from smallest to largest; which end is open, which is closed
- 1:40 Endpoint check with x = -2 and x = 4
- 2:05 Why A, C and D are wrong
- 2:30 Quick Desmos check
- 2:45 Recap and practice prompt

## Script notes
- An inequality says one side is less than (or greater than) the other. A compound inequality packs two of them into one line: -7 < 5 - 3x and 5 - 3x <= 11 at the same time.
- Treat the three parts like a balanced row: subtract the same number from all three, divide all three by the same number.
- Dividing by a negative reverses the order of numbers on the number line (2 < 5, but -2 > -5), so every inequality sign flips. With two signs, both flip.
- After flipping we get 4 > x >= -2. Read it from the x outward: x is less than 4, and x is at least -2. Rewritten from smallest to largest: -2 <= x < 4.
- The sign that started next to 11 was <=, so the endpoint that came from 11 (which is -2) is included. The strict < next to -7 became the strict > next to 4, so 4 is excluded. Each sign travels with its own number.
- Always test an endpoint in the original: it is the fastest way to catch a wrong open or closed end.
- Desmos is optional here (built into Bluebook for the SAT, and into the ACT online test); paper ACT testers can do the endpoint check by hand.

## Worked examples
### Worked example 1 (test level)
On screen:
Which of the following describes all solutions to the inequality -7 < 5 - 3x <= 11 ?
A) -2 < x <= 4
B) -2 <= x < 4
C) x >= -2
D) There is no solution.

Steps:
1. Subtract 5 from all three parts: -7 - 5 < 5 - 3x - 5 <= 11 - 5, so -12 < -3x <= 6.
2. Divide all three parts by -3 and flip both signs: -12 / -3 > x >= 6 / -3, so 4 > x >= -2.
3. Rewrite from smallest to largest: -2 <= x < 4.
4. Check x = -2: 5 - 3(-2) = 11, and -7 < 11 <= 11 is true, so -2 is included.
5. Check x = 4: 5 - 3(4) = -7, and -7 < -7 is false, so 4 is excluded.
6. Check a middle value, x = 0: -7 < 5 <= 11 is true.

Answer: B) -2 <= x < 4

Why the wrong choices are wrong:
- A) The right numbers, but the open and closed ends are swapped: it includes 4 (which gives -7 < -7, false) and leaves out -2 (which works).
- C) Keeps only one of the two inequalities. x = 10 gives 5 - 30 = -25, which is not greater than -7.
- D) This is Ace's choice. Dividing by -3 without flipping gives 4 < x <= -2, which no number satisfies, so it looks like there is no solution. But x = 0 works, so there are solutions.

## Traps to call out
- `inequality_flip` at 0:00 and 0:40: dividing by -3 without reversing the signs leads to the impossible 4 < x <= -2 and choice D.
- `partial_check` at 2:05: choice C satisfies only one of the two inequalities.

## Visuals
- 0:00 Question card with the four choices. Ace writes "-12 < -3x <= 6", divides by -3 with no flip, gets "4 < x <= -2", frowns at it, and confidently taps D.
- 0:15 Three-column layout: left part, middle, right part. "-5" drops under each column in the same color.
- 0:40 Both inequality signs rotate 180 degrees with a click sound as "/ (-3)" lands under each column. Callout: "Divide by a negative: flip EVERY sign."
- 1:10 Arrow animation: "4 > x >= -2" slides into "-2 <= x < 4", each sign glued to its number.
- 1:25 Number line from -5 to 6: closed (filled) dot at -2, open dot at 4, segment shaded between.
- 1:40 Two check cards: "x = -2: 11 <= 11, in" with a green check; "x = 4: -7 < -7, out" with a red cross.
- 2:05 Choices A, C, D each get a one-line reason. Ace looks at the number line, scratches his head, and moves his pick from D to B.
- 2:45 Recap card: "Same move to all three parts. Negative divide: flip both. Test the endpoints."

## Desmos segment
1. Type `-7<5-3x<=11`.
2. Desmos shades a vertical strip: a solid boundary at x = -2 and a dashed boundary at x = 4. Solid means the edge is included; dashed means it is not.
3. Read the strip as -2 <= x < 4, which matches choice B.

## Practice prompt
Which of the following describes all solutions to the inequality -1 <= 3 - 2x < 9 ?
A) -3 <= x < 2
B) x <= 2
C) There is no solution.
D) -3 < x <= 2

Answer: D) -3 < x <= 2. Subtract 3 from all three parts: -4 <= -2x < 6. Divide by -2 and flip both signs: 2 >= x > -3, which is -3 < x <= 2. Check: x = 2 gives -1, and -1 <= -1 is true, so 2 is included; x = -3 gives 9, and 9 < 9 is false, so -3 is excluded. A swaps the open and closed ends. B keeps only one inequality (x = -5 gives 13, not less than 9). C comes from not flipping.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
