---
video_id: ACT-MATH-U02-S02-TRAP-01
title: Trap: Steps in the wrong order
type: TRAP
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S02, ACT-MATH-U01-S02, BOTH-MATH-U06-S06]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student applies functions (and other steps) in the order the notation says, starting with the innermost function in a composite.

## Concepts
In f(g(x)), the function closest to x acts first: g runs, then f.
Reading left to right and starting with f answers a different question, g(f(x)).
The two orders usually give different numbers, so the order can't be skipped.
The same habit protects order of operations and graph transformations: do the steps in the order the expression sets.

## Prerequisites
ACT-MATH-U02-S02-EXP-01.

## Outline
- 0:00 The question on screen; viewer gets a few seconds to pick
- 0:12 Ace reads left to right, plugs -1 into p first, and picks B
- 0:25 Reveal: -11 is q(p(-1)), a different composite
- 0:45 Why: the inner function is the one next to the number, so it runs first
- 1:00 The fix, worked in full: q(-1) first, then p
- 1:30 Fix in one sentence, and practice prompt

## Script notes
- p(q(-1)) is read from the inside out. The -1 sits right next to q, so q gets it first.
- Ace's version starts with p: p(-1) = 1 - 5 = -4, then q(-4) = 3(-4) + 1 = -11. That is a real number, and it is even one of the choices, but it is the value of q(p(-1)), not p(q(-1)).
- The correct order: q(-1) = 3(-1) + 1 = -2. Then p(-2) = (-2)^2 - 5 = 4 - 5 = -1.
- Wrong answers come from the same mix-up in other ways: stopping after q gives -2, and multiplying p(-1) by q(-1) gives 8.
- This trap shows up beyond composites. In 20 - 6 / 2 the division comes before the subtraction, and in a graph transformation the order of a stretch and a shift changes the result. Always do the steps in the order the expression sets, not the order you read the symbols.
- The fix in one sentence: start with the function closest to the input, then work outward.

## Worked examples
### Worked example 1 (test level)
On screen:
Let p(x) = x^2 - 5 and q(x) = 3x + 1.
Find p(q(-1)).
A. -1
B. -11
C. -2
D. 8

Steps:
1. Inner function first: q(-1) = 3(-1) + 1 = -2.
2. Feed that to p: p(-2) = (-2)^2 - 5 = 4 - 5 = -1.
3. Check the other order to see it is different: p(-1) = -4 and q(-4) = -11.

Answer: A (-1).

Why the wrong choices are wrong:
- B (-11): runs p first, then q, which is q(p(-1)).
- C (-2): is q(-1), the inside value. It stops before using p.
- D (8): multiplies p(-1) = -4 by q(-1) = -2, treating the composite as a product.

## Traps to call out
- `wrong_order` at 0:12 and 0:45: Ace applies p before q and picks B.
- `partial_step` at 1:00: stopping after q(-1) gives choice C.
- `composition_as_product` at 1:00: multiplying the two outputs gives choice D.

## Visuals
- 0:00 Question card with choices A to D and a 5 second countdown ring.
- 0:12 Ace at a whiteboard writes "p(-1) = -4", then "q(-4) = -11", and taps B confidently.
- 0:25 The notation "p(q(-1))" with a label under Ace's work: "this is q(p(-1))". Ace's smile drops.
- 0:45 Two machines in a row: the -1 enters the q machine first (it glows), then the p machine. An arrow shows "closest to the input runs first".
- 1:00 Correct solve, two lines: "q(-1) = -2", "p(-2) = -1". Choice A boxed with a green check. Small red tags on C ("stopped early") and D ("multiplied").
- 1:30 Fix card: "Start with the function closest to the input. Work outward."

## Desmos segment
None.

## Practice prompt
Let h(x) = x^2 and k(x) = x - 6. Which expression is equal to k(h(x))?
A. x^2 - 12x + 36
B. x^3 - 6x^2
C. x^2 + 36
D. x^2 - 6

Answer: D (x^2 - 6). h is inside, so it runs first: h(x) = x^2. Then k subtracts 6: k(x^2) = x^2 - 6. A is h(k(x)) = (x - 6)^2, the order reversed. B multiplies h(x) by k(x). C reverses the order and also squares (x - 6) as x^2 + 36. Check with x = 2: h(2) = 4 and k(4) = -2, and 2^2 - 6 = -2.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
