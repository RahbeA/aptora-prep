---
video_id: BOTH-MATH-U01-S06-EXP-01
title: Absolute value equations and inequalities
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U01
skill_ids: [BOTH-MATH-U01-S06]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can solve absolute value equations by splitting into two cases, and absolute value inequalities by turning "less than" into a between statement and "greater than" into an "or" statement.

## Concepts
Absolute value is distance from zero on the number line, so it is never negative.
|A| = k with k > 0 splits into two cases: A = k or A = -k. If k = 0 there is one case; if k < 0 there is no solution.
Isolate the absolute value first, before splitting.
|A| < k (or <=) means A is within k of zero: -k < A < k. One "between" interval.
|A| > k (or >=) means A is farther than k from zero: A < -k or A > k. Two separate rays.
Check one value from each piece of the answer.

## Prerequisites
BOTH-MATH-U01-S01 (video BOTH-MATH-U01-S01-EXP-01). Helpful: BOTH-MATH-U01-S03 (video BOTH-MATH-U01-S03-EXP-01).

## Outline
- 0:00 Hook: "|x + 4| = 6" on screen; Ace answers x = 2 and walks away
- 0:20 Absolute value as distance: |5| = 5 and |-5| = 5 on a number line
- 0:50 Two cases for an equation; worked example 1
- 1:40 Special cases: |A| = 0 has one solution; |A| = -3 has none
- 2:05 Less than means between; greater than means outside
- 2:45 Worked example 2: |3x - 6| <= 12
- 3:50 Why each wrong choice fails
- 4:30 Recap and practice prompt

## Script notes
- Absolute value, written with two bars, is the distance a number is from zero. Distances are never negative, so |5| = 5 and |-5| = 5.
- |x + 4| = 6 says "x + 4 is 6 units from zero." Two numbers are 6 units from zero: 6 and -6. So x + 4 = 6 or x + 4 = -6, which gives x = 2 or x = -10. Stopping after the first case loses half the answer.
- Before splitting, the absolute value must be alone on one side. For 2|x| + 1 = 9, first subtract 1 and divide by 2 to get |x| = 4.
- If the absolute value equals a negative number, there is no solution, because a distance cannot be negative.
- |A| <= 12 means A is within 12 of zero: -12 <= A <= 12. Solve the three-part inequality like any compound inequality.
- |A| > 7 means A is more than 7 from zero: A > 7 or A < -7. The word "or" matters: one number cannot be both bigger than 7 and smaller than -7.
- A memory hook: "less than" gives "between" (one connected piece); "greater than" gives "outside" (two pieces). Say it, then show it on the number line.

## Worked examples
### Worked example 1 (easy)
On screen:
Which of the following is the set of all solutions to |x + 4| = 6 ?
A) {2}
B) {-2, 10}
C) {-10, 2}
D) {-10}

Steps:
1. The absolute value is already alone. Split: x + 4 = 6 or x + 4 = -6.
2. Case 1: x = 2. Case 2: x = -10.
3. Check: |2 + 4| = 6 and |-10 + 4| = |-6| = 6.

Answer: C) {-10, 2}

Why the wrong choices are wrong:
- A) Keeps only the first case; -10 also works.
- B) Solves |x - 4| = 6 instead: the sign inside was flipped. Check: |-2 + 4| = 2, not 6.
- D) Keeps only the second case; 2 also works.

### Worked example 2 (test level)
On screen:
Which of the following describes all solutions to the inequality |3x - 6| <= 12 ?
A) -2 <= x <= 6
B) x <= -2 or x >= 6
C) x <= 6
D) -6 <= x <= 2

Steps:
1. "Less than or equal" means between: -12 <= 3x - 6 <= 12.
2. Add 6 to all three parts: -6 <= 3x <= 18.
3. Divide all three parts by 3 (positive, no flip): -2 <= x <= 6.
4. Check x = 0: |-6| = 6 <= 12, true. Check x = 10: |24| = 24, not <= 12, so values outside fail.

Answer: A) -2 <= x <= 6

Why the wrong choices are wrong:
- B) Uses the "outside" pattern, which is for greater than. x = 0 works but is not in B.
- C) Keeps only the right half of the inequality. x = -10 is in C, but |-36| = 36 is not <= 12.
- D) Solves |3x + 6| <= 12 instead (sign inside flipped). x = -6 is in D, but |-24| = 24.

## Traps to call out
- `missed_root` at 0:00 and 0:50: stopping at x = 2 and losing x = -10.
- `absolute_value_error` at 0:20: treating the bars like parentheses, as if |-5| were -5.
- `partial_check` at 3:50: choice C satisfies only one side of the between statement.

## Visuals
- 0:00 "|x + 4| = 6" on screen. Ace writes "x = 2", dusts off his hands, and starts to walk off.
- 0:20 Number line from -8 to 8: two arrows of length 5 from 0, one to 5 and one to -5, both labeled "distance 5."
- 0:50 Number line from -12 to 4 centered at -4: arrows of length 6 reach 2 and -10. Ace turns back, sees the second arrow, and slaps his forehead.
- 1:40 Two small cards: "|A| = 0: one answer (A = 0)" and "|A| = -3: no answer (distance cannot be negative)."
- 2:05 Two number lines. "|A| < k": shaded segment between -k and k. "|A| > k": two rays pointing outward from -k and k. Labels "between" and "outside."
- 2:45 Three-column layout for the compound inequality, with "+6" then "/3" under each column.
- 3:30 Number line from -4 to 8 with closed dots at -2 and 6 and shading between.
- 4:30 Recap card: "Isolate. Two cases. Less than: between. Greater than: outside. Check."

## Desmos segment
Optional check for worked example 2: type `|3x-6|<=12`. Desmos shades a vertical strip between solid boundaries at x = -2 and x = 6, matching choice A.

## Practice prompt
Which of the following describes all solutions to the inequality |2x + 1| > 7 ?
A) -4 < x < 3
B) x < -4 or x > 3
C) x > 3
D) x < -3 or x > 4

Answer: B) x < -4 or x > 3. "Greater than" means outside: 2x + 1 > 7 or 2x + 1 < -7. The first gives x > 3; the second gives 2x < -8, so x < -4. Check x = 5: |11| = 11 > 7, true; x = -5: |-9| = 9 > 7, true; x = 0: |1| = 1, false. A uses the "between" pattern. C keeps only one case. D flips the sign inside the bars (it is the answer for 2x minus 1 instead of 2x plus 1).

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
