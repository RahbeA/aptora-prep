---
video_id: ACT-MATH-U00-S07-EXP-01
title: When to use the calculator and Desmos
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U00
skill_ids: [ACT-MATH-U00-S07]
target_minutes: 4
priority: 1
visual_style: clean-white
---

## Goal
The student knows the ACT calculator rules and can decide, question by question, whether mental math, a calculator, or a Desmos graph is fastest.

## Concepts
- Calculators are allowed only on the ACT Math section.
- Online testers have the Desmos graphing calculator built into the test platform.
- Paper testers bring their own permitted calculator; calculators with CAS (computer algebra system) are banned.
- Short arithmetic: do it in your head; typing takes time too.
- Long arithmetic: use the calculator, and estimate first to catch typing slips.
- Graph it when the question asks where graphs meet, how many solutions there are, or the equation is messy.

## Prerequisites
None. Overview: ACT-MATH-U00-STRAT-01.

## Outline
- 0:00 Hook: Ace reaches for the calculator to find 25% of 48. On-screen: "Faster in your head?"
- 0:20 The rules: Math only, Desmos online, your own permitted calculator on paper, banned calculators.
- 1:00 Worked example 1: mental math wins.
- 1:40 Worked example 2: Desmos wins (sum of the x-coordinates of two intersection points).
- 3:00 Ace's trap: a calculator typing slip and how an estimate catches it.
- 3:30 Recap and practice prompt.

## Script notes
- Rules: calculators are allowed only on the Math section. On the online test, the Desmos graphing calculator is built into the test platform. On paper, you must bring your own permitted calculator. Calculators with computer algebra system (CAS) functionality, which can solve equations symbolically, are banned; examples are the TI-89, TI-92 and TI-Nspire CAS (the non-CAS TI-Nspire is allowed). No phones, tablets, laptops, or calculators with QWERTY (typewriter-style) keys, and no sharing a calculator. Check the full current list on act.org before test day.
- The ACT gives no formula sheet, so the calculator cannot replace knowing formulas.
- Mental math wins when the numbers are friendly: 25% of 48 is 48 / 4 = 12. Typing it takes longer than doing it.
- The calculator wins for long multiplication, division with decimals, and square roots of non-perfect squares.
- Desmos wins when a question is about graphs meeting: "where do these intersect", "how many solutions", or an equation that is slow to solve by hand. Graph each side as its own equation and click the intersection points; Desmos shows their coordinates.
- Estimate first. If you expect "about 300" and the screen says 3,000, you mistyped. Most calculator errors are typing errors, not math errors.
- Paper testers: practice with the exact calculator you will bring, so you know its keys.

## Worked examples
### Worked example 1 (easy, mental math wins)
On screen: What is 25% of 48?
A. 12
B. 23
C. 36
D. 192
- 25% is one fourth. 48 / 4 = 12.
- Answer: A (12). Faster in your head than on any calculator.
- B: 23 is 48 - 25, treating the percent as a number to subtract. C: 36 is 75% of 48. D: 192 is 48 x 4, multiplying instead of dividing.

### Worked example 2 (test level, Desmos wins)
On screen: In the standard (x, y) coordinate plane, the graphs of y = x^2 - 4x + 1 and y = 2x - 7 intersect at two points. What is the sum of the x-coordinates of the two points?
A. -6
B. -2
C. 6
D. 8
- Desmos route: graph both equations and click the two intersection points: (2, -3) and (4, 1).
- Sum of x-coordinates: 2 + 4 = 6.
- By hand check: x^2 - 4x + 1 = 2x - 7, so x^2 - 6x + 8 = 0, (x - 2)(x - 4) = 0, x = 2 or x = 4.
- Answer: C (6).
- A: -6 has the sign wrong. B: -2 is the sum of the y-coordinates (-3 + 1). D: 8 is the product of the x-coordinates (2 x 4).

## Traps to call out
- `arithmetic_error` at 3:00: a correct setup followed by a typing slip on the calculator (Ace types 48 x 4 instead of 48 / 4 and gets 192); an estimate first ("a quarter of about 50 is about 12") catches it.
- `wrong_quantity` at 1:40: choice B in worked example 2 adds the y-coordinates when the question asks for the x-coordinates.

## Visuals
- 0:00 Clean white board. "25% of 48" in large text. Ace grabs a big handheld calculator and starts tapping.
- 0:20 Rules card: "Math section only | Online: Desmos built in | Paper: bring your own permitted calculator | Banned: CAS (TI-89, TI-92, TI-Nspire CAS), phones, tablets, laptops, QWERTY keys | No sharing | No formula sheet".
- 1:00 Worked example 1 card. "25% = 1/4, 48 / 4 = 12" appears while Ace is still tapping.
- 1:40 Worked example 2 card, then the Desmos screen from the Desmos segment, with the two intersection points labeled.
- 3:00 Ace's calculator screen shows 192. An estimate bubble "about 12" pops up next to it. Ace looks from one to the other and shrugs, then retypes.
- 3:30 Recap card: "Friendly numbers: head. Long arithmetic: calculator, with an estimate. Graphs meeting: Desmos." Then the practice prompt card.

## Desmos segment
- Type `y=x^2-4x+1`: an upward parabola with vertex at (2, -3).
- Type `y=2x-7`: a line with slope 2 and y-intercept -7.
- Click the intersections: gray points appear at (2, -3) and (4, 1).
- Suggested window: x from -2 to 7, y from -12 to 6.
- Note on screen: this works on the online ACT, where Desmos is built in. Paper testers can do the same with a permitted graphing calculator, or factor by hand.

## Practice prompt
In the standard (x, y) coordinate plane, the graphs of y = x^2 + 2x - 5 and y = 4x + 3 intersect at two points. What is the greater of the two x-coordinates?
A. -2
B. 2
C. 4
D. 8
Answer: C (4). Graph both and click the intersections: (-2, -5) and (4, 19). By hand: x^2 + 2x - 5 = 4x + 3 gives x^2 - 2x - 8 = 0, so (x - 4)(x + 2) = 0 and x = 4 or x = -2. A is the smaller x-coordinate. B is the sum of the x-coordinates (4 + (-2)). D is -8, the product, with the sign dropped.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
