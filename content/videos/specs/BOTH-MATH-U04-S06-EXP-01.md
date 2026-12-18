---
video_id: BOTH-MATH-U04-S06-EXP-01
title: Rational expressions
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U04
skill_ids: [BOTH-MATH-U04-S06]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can simplify a rational expression by factoring and canceling common factors, and can add two rational expressions over a common denominator.

## Concepts
A rational expression is a fraction with polynomials on top and bottom, such as (x + 1) / (x - 2).
The denominator can never be 0, so some x values are excluded.
Simplify by factoring top and bottom completely, then canceling factors (whole multiplied pieces), never single terms.
To add or subtract, rewrite both fractions with a common denominator, then combine the numerators.

## Prerequisites
BOTH-MATH-U04-S03-EXP-01.

## Outline
- 0:00 Hook: (3x^2 + 6x) / (3x); can you just cross out the 3x?
- 0:20 What a rational expression is, and why the denominator cannot be 0
- 0:50 Factors versus terms: cancel only what is multiplied
- 1:30 Worked example 1 (easy): factor out 3x and cancel
- 2:15 Adding fractions: find the common denominator, scale each numerator
- 2:45 Worked example 2 (test level): 2/x + 3/(x + 1)
- 4:15 Recap card and practice prompt

## Script notes
- Term: a piece joined by + or -. Factor: a piece joined by multiplication. In 3x^2 + 6x the terms are 3x^2 and 6x; after factoring, 3x(x + 2), the factors are 3x and (x + 2).
- Canceling works because a factor over itself is 1: 3x / 3x = 1. It only works for factors of the whole top and the whole bottom.
- Excluded values: any x that makes an original denominator 0. They stay excluded after simplifying.
- Common denominator for 2/x and 3/(x + 1) is x(x + 1). Multiply the first fraction by (x + 1)/(x + 1) and the second by x/x.
- Distribute carefully: 2(x + 1) = 2x + 2.

## Worked examples
### Worked example 1 (easy)
On screen:
For x not 0, which expression is equivalent to (3x^2 + 6x) / (3x) ?
A) x + 6
B) x^2 + 2x
C) x + 2
D) 3x^2 + 2

Steps:
1. Factor the numerator: 3x^2 + 6x = 3x(x + 2).
2. Write the fraction: 3x(x + 2) / (3x).
3. Cancel the common factor 3x: x + 2.
4. Check with x = 1: (3 + 6) / 3 = 3, and 1 + 2 = 3.

Answer: C) x + 2.

Why the wrong choices are wrong:
- A) x + 6: cancels 3x from the first term only and then drops the x from 6x; the 6x term was never divided by 3x.
- B) x^2 + 2x: divides by 3 only and forgets the x.
- D) 3x^2 + 2: divides only the second term by 3x.

### Worked example 2 (test level)
On screen:
For x not 0 and x not -1, which expression is equivalent to 2/x + 3/(x + 1) ?
A) (5x + 2) / (x^2 + x)
B) 5 / (2x + 1)
C) (5x + 1) / (x^2 + x)
D) 5 / (x^2 + x)

Steps:
1. Common denominator: x(x + 1) = x^2 + x.
2. Rewrite: 2(x + 1) / (x(x + 1)) + 3x / (x(x + 1)).
3. Distribute: 2(x + 1) = 2x + 2.
4. Add numerators: 2x + 2 + 3x = 5x + 2.
5. Result: (5x + 2) / (x^2 + x).
6. Check with x = 1: 2 + 3/2 = 3.5, and 7 / 2 = 3.5.

Answer: A) (5x + 2) / (x^2 + x).

Why the wrong choices are wrong:
- B) 5 / (2x + 1): adds tops and adds bottoms, which is never how fractions add.
- C) (5x + 1) / (x^2 + x): writes 2(x + 1) as 2x + 1.
- D) 5 / (x^2 + x): uses the common denominator but never scales the numerators.

## Traps to call out
- `distribution_error` at 2:45: choice C multiplies the 2 by x but not by 1.
- None from traps.csv fits canceling terms instead of factors (worked example 1, at 1:30); the video names it as "canceling a term".

## Visuals
- 0:00 (3x^2 + 6x) / (3x) with a hand about to strike through 3x on top and bottom. Ace hesitates, hand raised.
- 0:20 Definition card; a red "x not 0" tag on the denominator.
- 0:50 Terms in blue boxes, factors in orange boxes; a cancel slash works only on the orange boxes.
- 1:30 Numerator factors into 3x(x + 2); the two 3x boxes cancel with a soft fade.
- 2:15 Pizza style fraction strip showing that 1/2 + 1/3 is not 2/5 but 5/6.
- 2:45 Two fractions with multipliers (x + 1)/(x + 1) and x/x written in orange beside them.
- 4:15 Recap card: "Factor, then cancel factors. Common denominator, then add tops." Ace gives one thumbs up.

## Desmos segment
None.

## Practice prompt
For x not 3 and x not -3, which expression is equivalent to (x^2 + 8x - 33) / (x^2 - 9) ?
A) (x + 11) / (x - 3)
B) (x + 11) / (x + 3)
C) (33 - 8x) / 9
D) (x - 11) / (x + 3)

Answer: B) (x + 11) / (x + 3). Factor: x^2 + 8x - 33 = (x + 11)(x - 3) and x^2 - 9 = (x - 3)(x + 3). Cancel (x - 3). A factors x^2 - 9 as (x - 3)^2. C cancels the x^2 terms, which are terms, not factors, leaving (8x - 33) / (-9). D flips the sign in (x + 11).

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
