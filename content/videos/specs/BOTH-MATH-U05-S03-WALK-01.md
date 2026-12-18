---
video_id: BOTH-MATH-U05-S03-WALK-01
title: Completing the square: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U05
skill_ids: [BOTH-MATH-U05-S03]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can complete the square when the leading coefficient is not 1, by factoring it out first and multiplying it back in at the end.

## Concepts
When a is not 1, factor a out of the x^2 and x terms only: ax^2 + bx + c = a(x^2 + (b/a)x) + c.
Complete the square inside the parentheses.
Whatever is subtracted inside the parentheses is multiplied by a when it comes out.

## Prerequisites
BOTH-MATH-U05-S03 (video BOTH-MATH-U05-S03-EXP-01).

## Outline
- 0:00 The question on screen; Ace pauses on the 2 in front
- 0:15 Step 1: factor 2 out of the first two terms
- 0:45 Step 2: complete the square inside
- 1:25 Step 3: bring the -9 out, multiplied by 2
- 1:55 Check by expanding, and the wrong choices
- 2:35 Recap and practice prompt

## Script notes
- The leading coefficient is the number in front of x^2. Completing the square needs it to be 1, so factor it out of the x^2 and x terms only. Leave the constant outside.
- 2x^2 + 12x = 2(x^2 + 6x). Check by distributing: 2 times x^2 and 2 times 6x.
- Inside: half of 6 is 3, and 3^2 = 9. Add and subtract 9 inside: 2(x^2 + 6x + 9 - 9) + 7.
- The -9 is inside the parentheses, so it is really 2 times -9 = -18 when it comes out.
- Expanding the answer is the fastest check.

## Worked examples
### Worked example 1 (test level)
On screen:
The expression 2x^2 + 12x + 7 can be written as 2(x + h)^2 + k, where h and k are constants. What is the value of k?
A) -29
B) -11
C) -2
D) 7

Steps:
1. Factor 2 from the first two terms: 2(x^2 + 6x) + 7.
2. Half of 6 is 3; 3^2 = 9. Add and subtract 9 inside: 2(x^2 + 6x + 9 - 9) + 7.
3. Group the square: 2((x + 3)^2 - 9) + 7.
4. Distribute the 2: 2(x + 3)^2 - 18 + 7.
5. Combine: 2(x + 3)^2 - 11. So h = 3 and k = -11.
6. Check: 2(x^2 + 6x + 9) - 11 = 2x^2 + 12x + 18 - 11 = 2x^2 + 12x + 7.

Answer: B) -11.

Why the wrong choices are wrong:
- A) -29: squares 6 instead of half of 6, then 7 - 36 = -29. Expanding 2(x + 6)^2 - 29 gives 2x^2 + 24x + 43.
- C) -2: forgets to multiply the -9 by 2, so 7 - 9 = -2. Expanding 2(x + 3)^2 - 2 gives 2x^2 + 12x + 16.
- D) 7: copies the original constant without adjusting it.

## Traps to call out
- `distribution_error` at 1:25: bringing the -9 out without multiplying it by 2 (choice C).
- `dropped_term` at 1:55: copying the original constant 7 without the -18 that comes out of the parentheses (choice D).

## Visuals
- 0:00 Question card with choices A to D. Ace circles the 2 in front of x^2 and tilts his head.
- 0:15 The expression with 2x^2 + 12x boxed and the 7 set off to the side in gray.
- 0:45 Inside the parentheses, "half of 6 = 3, 3^2 = 9" in yellow; +9 and -9 written in matching yellow.
- 1:25 An arrow from the outside 2 to the -9, with the callout "2 times -9 = -18".
- 1:55 Expansion check line by line; wrong-choice panel with each expansion. Ace nods at B.
- 2:35 Recap card: "Factor out a. Complete inside. Multiply what comes out by a."

## Desmos segment
None.

## Practice prompt
The expression 3x^2 - 12x + 5 can be written as 3(x - h)^2 + k, where h and k are constants. What is the value of h + k?

Answer: -5. 3x^2 - 12x + 5 = 3(x^2 - 4x) + 5. Half of -4 is -2, and (-2)^2 = 4. So 3(x^2 - 4x + 4 - 4) + 5 = 3(x - 2)^2 - 12 + 5 = 3(x - 2)^2 - 7. Then h = 2 and k = -7, so h + k = -5. Check: 3(x^2 - 4x + 4) - 7 = 3x^2 - 12x + 5.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
