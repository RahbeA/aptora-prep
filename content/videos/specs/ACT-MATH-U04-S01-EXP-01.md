---
video_id: ACT-MATH-U04-S01-EXP-01
title: Conic sections: parabolas, ellipses and hyperbolas
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U04
skill_ids: [ACT-MATH-U04-S01]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can tell a parabola, an ellipse and a hyperbola apart from their equations, read the vertex or center with the signs flipped, and turn each denominator into a distance by taking its square root.

## Concepts
- Parabola: only one variable is squared. In vertex form, y equals a times (x - h) squared, plus k; the vertex is (h, k), and it opens up when a > 0 and down when a < 0.
- Ellipse: two squared terms joined by a plus sign, (x - h)^2/a^2 + (y - k)^2/b^2 = 1. The center is (h, k); a and b are the square roots of the denominators.
- The ellipse reaches a units left and right of the center and b units up and down.
- Hyperbola: two squared terms joined by a minus sign. It opens along the positive term: x term first opens left and right, y term first opens up and down.
- Signs inside the parentheses flip for the center: (x + 3) means h = -3.
- Not in standard form? Compare the squared terms: one squared variable is a parabola, same signs is an ellipse (a circle if the coefficients match too), opposite signs is a hyperbola.

## Prerequisites
None. Helpful: BOTH-MATH-U11-S04 (circle equations).

## Outline
- 0:00 Hook: four curves on one grid (a U shape, an oval, a circle and a pair of opposite curves) and four equations beside them. "Which equation draws which?"
- 0:20 Parabola: one squared variable, vertex form, up or down.
- 0:55 Ellipse: the plus sign, the denominators as squared distances, signs flip for the center.
- 1:35 Worked example 1 (easy): describe an ellipse.
- 2:25 Hyperbola: the minus sign, opens along the positive term.
- 3:00 Worked example 2 (test level): which equation is a hyperbola, when none is in standard form.
- 4:05 On the ACT.
- 4:30 Recap and practice prompt.

## Script notes
- A conic section is a curve you get by slicing a cone: a parabola, an ellipse (a circle is a special ellipse) or a hyperbola. On the test you work with their equations, not cones.
- Parabola: exactly one variable is squared. In vertex form, y equals a times (x - h) squared, plus k, and the vertex (the turning point) is (h, k). Positive a opens up, negative a opens down. If y is the squared variable, as in x = a(y - k)^2 + h, the parabola opens right or left.
- Ellipse: both variables are squared and the terms are added. In (x - h)^2/a^2 + (y - k)^2/b^2 = 1, the numbers under the squares are squared distances. Take the square root to get how far the ellipse reaches from the center: a to the left and right, b up and down.
- Signs flip: the form has minus signs built in, so (x + 3) is x - (-3) and h = -3, while (y - 4) gives k = 4.
- Hyperbola: both variables are squared, but the terms are subtracted. It opens along the variable whose term is positive. Its vertices (the two points where the curves turn) sit a units from the center along that direction.
- When an equation is multiplied out, look only at the squared terms. x^2 and y^2 with the same sign: ellipse (circle if the coefficients are equal). Opposite signs: hyperbola. Only one of them: parabola. The x and y terms only move the center; they never change the type.
- Don't count on a formula sheet (check act.org for your test), so learn these forms. If a question gives you a formula, use the one it gives.
- On the ACT: 4 choices per Math question. A calculator is allowed on Math: online testers have Desmos built in, and paper testers bring a permitted calculator. Desmos will graph any of these equations (see ACT-MATH-U04-S01-DESMOS-01).

## Worked examples
### Worked example 1 (easy)
On screen: Which of the following describes the graph of (x + 3)^2/25 + (y - 4)^2/9 = 1 in the xy-plane?
A. An ellipse with center (-3, 4) that reaches 5 units to the left and right of its center
B. An ellipse with center (3, -4) that reaches 5 units to the left and right of its center
C. An ellipse with center (-3, 4) that reaches 25 units to the left and right of its center
D. A hyperbola with center (-3, 4) that opens to the left and right
- Two squared terms joined by a plus sign: an ellipse.
- Center: (x + 3) is x - (-3), so h = -3. (y - 4) gives k = 4. Center (-3, 4).
- Horizontal reach: 25 is under the x term, so a^2 = 25 and a = sqrt(25) = 5.
- Check: the point (-3 + 5, 4) = (2, 4) gives 25/25 + 0/9 = 1. It is on the ellipse.
- Answer: A (center (-3, 4), reaches 5 units left and right).
- B: (3, -4) copies the signs from the equation instead of flipping them. C: 25 is the squared distance; the reach is its square root. D: a hyperbola needs a minus sign between the squared terms, and this equation has a plus sign.

### Worked example 2 (test level)
On screen: Which of the following equations has a graph in the xy-plane that is a hyperbola?
A. 2x^2 + 2y^2 = 18
B. 5x^2 + y^2 - 10x = 20
C. y = 3x^2 - 6x + 1
D. 4y^2 - x^2 + 8y = 12
- Look only at the squared terms of each equation.
- A: 2x^2 and 2y^2, same sign and same coefficient: a circle (x^2 + y^2 = 9).
- B: 5x^2 and y^2, same sign, different coefficients: an ellipse. Completing the square gives (x - 1)^2/5 + y^2/25 = 1.
- C: only x is squared: a parabola.
- D: 4y^2 and -x^2 have opposite signs: a hyperbola. Completing the square: 4(y^2 + 2y + 1) - x^2 = 12 + 4, so 4(y + 1)^2 - x^2 = 16, which is (y + 1)^2/4 - x^2/16 = 1. The y term is positive, so it opens up and down.
- Answer: D (4y^2 - x^2 + 8y = 12).
- A: equal coefficients with the same sign make a circle. B: the -10x term moves the center but does not make the signs of the squared terms opposite, so it is still an ellipse. C: one squared variable is a parabola.

## Traps to call out
- `sign_error` at 1:35: choice B in worked example 1 takes the center's signs straight from the parentheses.
- `forgot_root` at 1:35: choice C in worked example 1 uses the denominator 25 as a distance.
- `conic_type` at 3:00: choices A, B and C in worked example 2, and choice D in worked example 1, name the wrong conic.

## Visuals
- 0:00 Blueprint grid background, x from -10 to 10 and y from -10 to 10. Four curves in four colors: the parabola y = (x - 2)^2 - 6, the ellipse x^2/36 + y^2/9 = 1, the circle x^2 + y^2 = 4, and the hyperbola x^2/4 - y^2/4 = 1. Their equations sit in a column on the right, not yet matched. Ace looks from curve to equation, nonverbal.
- 0:20 Parabola card: "one squared variable" and a vertex form line, written out as "y equals a times (x - h) squared, plus k", labeled "vertex (h, k)", with an up arrow for a > 0 and a down arrow for a < 0.
- 0:55 Ellipse card: "(x - h)^2/a^2 + (y - k)^2/b^2 = 1". The denominators are highlighted with the label "squared distances: take the root". A small ellipse shows a and b as arrows from the center.
- 1:35 Worked example 1 card with choices A to D. The ellipse (x + 3)^2/25 + (y - 4)^2/9 = 1 is drawn on a grid from x = -10 to 4 and y = -1 to 9, center dot at (-3, 4), arrows 5 units left and right and 3 units up and down. The "+3" turns into "h = -3" with a flip animation. Choice A highlighted; red labels on B "signs copied", C "25 is a squared distance", D "plus sign, not minus".
- 2:25 Hyperbola card: "minus sign: opens along the positive term". Two small sketches: x^2/a^2 - y^2/b^2 = 1 opening left and right, y^2/a^2 - x^2/b^2 = 1 opening up and down.
- 3:00 Worked example 2 card. Beside each choice, only its squared terms light up with their signs: "+ +, equal", "+ +", "one square", "+ -". Choice D highlighted. Ace taps choice D, nonverbal.
- 4:05 Card: "On the ACT: 4 choices | Calculator allowed on Math | Desmos built in online; paper testers bring a permitted calculator".
- 4:30 Recap card: "One square: parabola. Plus: ellipse. Minus: hyperbola. Flip the signs for the center. Root the denominators." Practice prompt card.

## Desmos segment
- Type `(x+3)^2` right arrow `/25` right arrow `+(y-4)^2` right arrow `/9` right arrow `=1`: the ellipse from worked example 1 appears, reaching from x = -8 to x = 2 and from y = 1 to y = 7.
- Script notes: confirm while recording that the fraction keystrokes put each whole (x+3)^2 and (y-4)^2 on top. If not, type the equivalent 9(x+3)^2+25(y-4)^2=225 instead.

## Practice prompt
In the xy-plane, what is the distance between the two vertices of the hyperbola x^2/49 - y^2/4 = 1?
Answer: 14. The x term is positive, so the hyperbola opens left and right with center (0, 0). a^2 = 49, so a = 7 and the vertices are (7, 0) and (-7, 0). The distance between them is 7 + 7 = 14. Answering 49 uses the squared distance, and 7 gives only the distance from the center to one vertex.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
