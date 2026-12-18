---
video_id: ACT-MATH-U02-S02-WALK-01
title: Composite functions: worked problem 1
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S02]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can write f(g(x)) as a simplified polynomial when the outer function has more than one x, and can check the result against the choices with a test number.

## Concepts
- Find the inner function first: in f(g(x)), it is g.
- Substitute the whole inner expression, in parentheses, for every x in the outer function.
- Distribute a coefficient to every term inside the parentheses, signs included.
- Simplify, then check by plugging one number into the original functions and into the choice.

## Prerequisites
ACT-MATH-U02-S02-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:10 Step 1: find the inner function. In f(g(x)), g(x) = x + 3 is inside.
- 0:25 Step 2: substitute (x + 3) for both x's in f.
- 0:45 Step 3: expand (x + 3)^2 and distribute -2 to both terms.
- 1:15 Step 4: combine like terms and check with x = 1.
- 1:40 Why each wrong choice is wrong.
- 2:30 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- The question asks for f(g(x)). Read it from the inside: g is closest to x, so g goes first and f is the outer function.
- The outer function f(x) = x^2 - 2x has two x's. Both get replaced by (x + 3). Forgetting the second one is a common slip.
- (x + 3)^2 is (x + 3)(x + 3) = x^2 + 6x + 9, not x^2 + 9.
- -2(x + 3) means -2 times x and -2 times 3: -2x - 6. Both terms get the -2, and the sign comes along.
- Combine: x^2 + 6x + 9 - 2x - 6 = x^2 + 4x + 3.
- Check with x = 1: g(1) = 4, f(4) = 16 - 8 = 8. The answer at x = 1: 1 + 4 + 3 = 8. A match.
- On the ACT: 4 answer choices, and a calculator is allowed on Math (Desmos is built in for online testers; paper testers bring a permitted calculator). The number check works on any calculator, or in your head.

## Worked examples
### The problem
On screen: Let f(x) = x^2 - 2x and g(x) = x + 3. Which expression is equal to f(g(x))?
A. x^2 - 2x + 3
B. x^2 + 4x + 3
C. x^2 + 4x + 9
D. x^2 + 4x + 15
- Inner function: g(x) = x + 3. Outer function: f.
- Substitute: f(g(x)) = (x + 3)^2 - 2(x + 3).
- Expand: (x + 3)^2 = x^2 + 6x + 9, and -2(x + 3) = -2x - 6.
- Combine: x^2 + 6x + 9 - 2x - 6 = x^2 + 4x + 3.
- Check with x = 1: g(1) = 4 and f(4) = 16 - 8 = 8. Choice B: 1 + 4 + 3 = 8.
- Answer: B (x^2 + 4x + 3).
- A: is g(f(x)) = (x^2 - 2x) + 3, the order reversed. The same expression also comes from writing (x + 3)^2 as x^2 + 9. C: multiplies only the x by -2 and drops the -6. D: turns -2 times 3 into +6.

## Traps to call out
- `wrong_order` at 1:40: choice A computes g(f(x)).
- `distribution_error` at 1:40: choice C distributes the -2 to only part of the parentheses.
- `sign_error` at 1:40: choice D loses the negative on -2 x 3.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices.
- 0:10 The f(g(x)) notation with g circled: "inside: runs first".
- 0:25 f(x) = x^2 - 2x with both x's boxed. Each box fills with (x + 3), shown in a matching color.
- 0:45 Two expansions stacked: "(x + 3)^2 = x^2 + 6x + 9" with a 2 by 2 area grid (x^2, 3x, 3x, 9), and "-2(x + 3) = -2x - 6" with two arrows from the -2.
- 1:15 Combine line, then the x = 1 check with green checks: "f(g(1)) = 8" and "choice B at 1 = 8". Choice B highlighted. Ace gives a thumbs up, nonverbal.
- 1:40 Red labels: A "g(f(x))", C "-2 hit only the x", D "-2 x 3 is -6".
- 2:30 Card: "On the ACT: 4 choices. Calculator allowed on Math."
- 2:45 Recap: "Find the inside. Substitute every x. Distribute with signs. Check a number." Practice prompt card.

## Desmos segment
None.

## Practice prompt
Let m(x) = 4x - 3 and n(x) = x^2 + 6. Which expression is equal to n(m(x))?
A. 4x^2 + 21
B. 16x^2 + 15
C. 16x^2 - 24x + 15
D. 4x^2 - 24x + 15
Answer: C (16x^2 - 24x + 15). n(m(x)) = (4x - 3)^2 + 6 = 16x^2 - 24x + 9 + 6 = 16x^2 - 24x + 15. Check with x = 1: m(1) = 1, n(1) = 7, and 16 - 24 + 15 = 7. A is m(n(x)) = 4(x^2 + 6) - 3, the order reversed. B squares each term separately and loses the -24x. D forgets to square the 4.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
