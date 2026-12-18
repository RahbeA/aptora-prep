---
video_id: ACT-MATH-U02-S02-EXP-01
title: Composite functions
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S02]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can evaluate a composite function at a number by working inside out, and can write a composite as an expression by substituting the whole inner function in parentheses.

## Concepts
- A composite function puts one function inside another: f(g(x)), also written (f o g)(x).
- The inner function acts first. In f(g(x)), g works on x, and f works on g's output.
- At a number, work inside out, one value at a time.
- As an expression, replace every x in the outer function with the whole inner expression, wrapped in parentheses.
- f(g(x)) and g(f(x)) are usually different, so the order you read them in matters.
- A composite is not a product: f(g(x)) is not f(x) times g(x).

## Prerequisites
BOTH-MATH-U06-S01 (function notation), video BOTH-MATH-U06-S01-EXP-01. BOTH-MATH-U04-S02 (multiplying polynomials), soft prerequisite.

## Outline
- 0:00 Hook: worked example 1 on screen. Ace computes f(3) first and gets 11.
- 0:20 The machine picture: x goes into g, and g's output goes into f.
- 0:50 Worked example 1 (easy): f(g(3)) inside out.
- 1:50 Composite as an expression: substitute the whole inner function in parentheses.
- 2:30 Worked example 2 (test level): g(f(x)) as a polynomial.
- 3:50 Order check: f(g(x)) and g(f(x)) side by side give different results.
- 4:15 On the ACT.
- 4:30 Recap and practice prompt.

## Script notes
- Function notation f(x) means "the output of f when the input is x." So f(g(3)) means "the output of f when the input is g(3)."
- Picture two machines in a row. The machine written on the inside, closest to the x, runs first. In f(g(3)), the 3 goes into g first. Whatever comes out goes into f.
- Inside out at a number: find g(3), write that number down, then put that number into f.
- As an expression, replace every x in the outer function with the whole inner expression, in parentheses. The parentheses matter: if the outer function squares x, it must square the entire inner expression, not just its first term.
- To square a binomial, multiply it by itself: (2x - 7)^2 = (2x - 7)(2x - 7) = 4x^2 - 28x + 49. Squaring each term on its own misses the middle term.
- f(g(x)) and g(f(x)) are usually different. Reading the order backward is the most common mistake.
- Composition is not multiplication. f(g(x)) feeds one function into the other; f(x)g(x) multiplies their outputs.
- On the ACT: 4 answer choices, and a calculator is allowed on Math (Desmos is built in for online testers; paper testers bring a permitted calculator). Plugging a number like x = 2 into the original functions and into each choice is a quick check on expression questions.

## Worked examples
### Worked example 1 (easy)
On screen: Let f(x) = x^2 - 4 and g(x) = 2x + 1. Find f(g(3)).
A. 7
B. 11
C. 35
D. 45
- Inner first: g(3) = 2(3) + 1 = 7.
- Feed it to f: f(7) = 7^2 - 4 = 49 - 4 = 45.
- Answer: D (45).
- A: 7 is g(3), the halfway value. It stops one step early. B: 11 is g(f(3)): f(3) = 5, then g(5) = 11, the order reversed. C: 35 is f(3) x g(3) = 5 x 7, a product, not a composite.

### Worked example 2 (test level)
On screen: Let f(x) = 2x - 7 and g(x) = x^2 + x. Which expression is equal to g(f(x))?
A. 4x^2 - 26x + 42
B. 2x^2 + 2x - 7
C. 4x^2 + 2x + 42
D. 4x^2 - 27x + 49
- Outer function g, inner function f. Replace every x in g with (2x - 7).
- g(f(x)) = (2x - 7)^2 + (2x - 7).
- Square the binomial: (2x - 7)^2 = 4x^2 - 28x + 49.
- Add: 4x^2 - 28x + 49 + 2x - 7 = 4x^2 - 26x + 42.
- Check with x = 4: f(4) = 1 and g(1) = 1 + 1 = 2. Choice A at x = 4: 64 - 104 + 42 = 2.
- Answer: A (4x^2 - 26x + 42).
- B: is f(g(x)) = 2(x^2 + x) - 7, the order reversed. C: squares 2x and -7 separately, (2x)^2 + (-7)^2 = 4x^2 + 49, and loses the -28x. D: puts (2x - 7) into the x^2 term but leaves the second x alone: (2x - 7)^2 + x.

## Traps to call out
- `wrong_order` at 0:00 and 3:50: choice B in both examples runs the functions in the reverse order.
- `partial_step` at 0:50: choice A in worked example 1 stops at g(3).
- `composition_as_product` at 0:50: choice C in worked example 1 multiplies f(3) by g(3).
- `exponent_rule` at 2:30: choice C in worked example 2 squares each term on its own.
- `substitution_error` at 2:30: choice D in worked example 2 replaces only one of the x's.

## Visuals
- 0:00 Blueprint grid background. Worked example 1 card. Ace plugs 3 into f first, writes 11 and points at B, nonverbal.
- 0:20 Two machines in a row labeled g then f, with arrows: "3 -> g -> 7 -> f -> 45". The g machine glows first.
- 0:50 Worked example 1 steps: "g(3) = 7", "f(7) = 45". Choice D highlighted. Ace's 11 slides over to a label "that's g(f(3))".
- 1:50 Text card: "Replace every x with ( inner )". The outer function g(x) = x^2 + x with both x's boxed, then the boxes filled with (2x - 7).
- 2:30 Worked example 2 card. An area model for (2x - 7)(2x - 7): a 2 by 2 grid with 4x^2, -14x, -14x, 49. Then the line "4x^2 - 28x + 49 + 2x - 7 = 4x^2 - 26x + 42".
- 3:50 Side-by-side cards: "g(f(x)) = 4x^2 - 26x + 42" and "f(g(x)) = 2x^2 + 2x - 7" with a not-equal sign between.
- 4:15 Card: "On the ACT: 4 choices. Calculator allowed on Math: Desmos built in online; paper testers bring a permitted calculator."
- 4:30 Recap card: "Inside first. Substitute in parentheses. Order matters." Practice prompt card.

## Desmos segment
None.

## Practice prompt
Let f(x) = 5 - x and g(x) = x^2. What is the value of g(f(7)) - f(g(7))?

Answer: 48. g(f(7)): f(7) = -2, then g(-2) = 4. f(g(7)): g(7) = 49, then f(49) = 5 - 49 = -44. So 4 - (-44) = 48. If the two composites came out the same, the difference would be 0; it is not, because order matters.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
