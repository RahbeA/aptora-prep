---
video_id: BOTH-MATH-U01-S05-WALK-01
title: Solving a formula for one variable: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U01
skill_ids: [BOTH-MATH-U01-S05]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can solve a rational equation for a variable that appears in two places by clearing the fraction, collecting the variable's terms on one side, and factoring it out.

## Concepts
If the variable you want appears twice, you cannot isolate it in one move; gather both terms first.
Clear a fraction by multiplying both sides by the denominator, and distribute to every term.
Move every term with x to one side and every term without x to the other.
Factor x out of the x terms, then divide by what is left.
Check with one pair of numbers that fits the original equation.

## Prerequisites
BOTH-MATH-U01-S01 (video BOTH-MATH-U01-S01-EXP-01). Video BOTH-MATH-U01-S05-EXP-01.

## Outline
- 0:00 The question on screen; Ace swaps x and y and picks D
- 0:15 Why this is harder than the formulas in the explainer: x shows up twice
- 0:30 Step 1: multiply both sides by (x - 5) and distribute y
- 0:55 Step 2: gather x terms on the left, other terms on the right
- 1:20 Step 3: factor out x, divide by (y - 3)
- 1:45 Check with x = 6, y = 20
- 2:05 Why B, C and D are wrong
- 2:45 Recap and practice prompt

## Script notes
- The equation y = (3x + 2)/(x - 5) has x in the top and the bottom of the fraction. "Express x in terms of y" means get x = (an expression with only y).
- Multiply both sides by x - 5 to clear the fraction: y(x - 5) = 3x + 2. Distribute y to both terms: xy - 5y = 3x + 2. Missing the 5y here is the most common slip.
- Gather: subtract 3x from both sides and add 5y to both sides: xy - 3x = 5y + 2.
- Factoring means pulling out a common factor: xy - 3x = x(y - 3). Then divide both sides by y - 3: x = (5y + 2)/(y - 3).
- The problem says x is not 5 (that would make the original denominator 0). The answer also needs y not equal to 3, which is fine: y can never equal 3 in the original equation, because 3x + 2 = 3(x - 5) would give 2 = -15.
- Check: if x = 6, y = (18 + 2)/(1) = 20. Plug y = 20 into the answer: (100 + 2)/(17) = 102/17 = 6. It matches.

## Worked examples
### Worked example 1 (test level)
On screen:
y = (3x + 2)/(x - 5)
The equation above relates the variables x and y, where x is not equal to 5. Which of the following correctly expresses x in terms of y?
A) x = (5y + 2)/(y - 3)
B) x = (5y + 2)/(y + 3)
C) x = 7/(y - 3)
D) x = (3y + 2)/(y - 5)

Steps:
1. Multiply both sides by (x - 5): y(x - 5) = 3x + 2.
2. Distribute: xy - 5y = 3x + 2.
3. Subtract 3x from both sides: xy - 3x - 5y = 2.
4. Add 5y to both sides: xy - 3x = 5y + 2.
5. Factor out x: x(y - 3) = 5y + 2.
6. Divide by (y - 3): x = (5y + 2)/(y - 3).
7. Check: x = 6 gives y = 20/1 = 20; then (5(20) + 2)/(20 - 3) = 102/17 = 6.

Answer: A) x = (5y + 2)/(y - 3)

Why the wrong choices are wrong:
- B) Moves 3x to the left by adding it instead of subtracting, giving x(y + 3). Check: 102/23 is not 6.
- C) Distributes y to x only, writing xy - 5 instead of xy - 5y, which leads to x(y - 3) = 7. Check: 7/17 is not 6.
- D) Just trades the letters x and y. Check: (60 + 2)/(15) = 62/15 is not 6.

## Traps to call out
- `distribution_error` at 0:30 and 2:05: distributing y to only the x in y(x - 5), which produces choice C.
- `sign_error` at 0:55 and 2:05: moving 3x across with the wrong sign, which produces choice B.

## Visuals
- 0:00 Question card. Ace swaps every x for y and every y for x with a quick shuffle animation, looks pleased, and taps D.
- 0:15 Both x's in the equation pulse in orange. Callout: "x appears twice: gather, then factor."
- 0:30 "(x - 5)" slides over to multiply the left side; two arrows from y to x and to -5 show the distribution.
- 0:55 Terms with x get orange tiles, terms without x get blue tiles; tiles slide to their sides.
- 1:20 "xy - 3x" wraps into "x(y - 3)"; then "(y - 3)" drops below "5y + 2" as a fraction bar.
- 1:45 Check card: "x = 6 gives y = 20; 102/17 = 6" with a green check. Choice checks below: B gives 102/23, C gives 7/17, D gives 62/15, each with a red cross. Ace reads D's red cross and facepalms.
- 2:45 Recap card: "Clear the fraction. Gather x terms. Factor out x. Divide. Check."

## Desmos segment
None

## Practice prompt
s = (2t - 1)/(t + 4)
The equation above relates s and t, where t is not equal to -4. Which of the following correctly expresses t in terms of s?
A) t = (4s - 1)/(s - 2)
B) t = (2s - 1)/(s + 4)
C) t = (4s + 1)/(2 - s)
D) t = (4s + 1)/(s - 2)

Answer: C) t = (4s + 1)/(2 - s). Multiply by (t + 4): st + 4s = 2t - 1. Gather t terms: st - 2t = -4s - 1. Factor: t(s - 2) = -(4s + 1), so t = (4s + 1)/(2 - s). Check: t = 1 gives s = 1/5; then (4/5 + 1)/(2 - 1/5) = (9/5)/(9/5) = 1. A gives 1/9 at s = 1/5. B just trades the letters. D has the right top but the wrong sign on the bottom (gives -1).

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
