---
video_id: ACT-MATH-U04-S01-WALK-02
title: Conic sections: worked problem 2
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U04
skill_ids: [ACT-MATH-U04-S01]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can identify a hyperbola from its squared terms, decide which way it opens, find its vertices from the center, and check a vertex in the original equation.

## Concepts
- Opposite signs on the squared terms mean a hyperbola.
- A hyperbola opens along the variable whose squared term is positive.
- The vertices sit a units from the center in the opening direction, where a^2 is the denominator of the positive term in standard form.
- Substituting a vertex into the original equation confirms the answer.

## Prerequisites
ACT-MATH-U04-S01-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: which conic? The squared terms have opposite signs: a hyperbola.
- 0:35 Step 2: divide by 144 for standard form; the x term is positive, so it opens left and right.
- 1:00 Step 3: center (2, -5), a = 3, vertices (5, -5) and (-1, -5).
- 1:25 Step 4: check (5, -5) in the original equation.
- 1:45 Why each wrong choice is wrong.
- 2:30 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- 16(x - 2)^2 - 9(y + 5)^2 = 144 has an x squared term and a y squared term with opposite signs, so it is a hyperbola, not an ellipse.
- Divide every term by 144: 16/144 = 1/9 and 9/144 = 1/16, so (x - 2)^2/9 - (y + 5)^2/16 = 1.
- The positive term is the x term, so the hyperbola opens left and right. Its vertices are on the horizontal line through the center.
- Center: flip the signs: (2, -5). The x denominator is 9, so a = sqrt(9) = 3. Vertices: (2 + 3, -5) = (5, -5) and (2 - 3, -5) = (-1, -5).
- The 16 under the y term does not give vertices. Its root, 4, sets how steeply the curves spread, but the hyperbola never passes through (2, -1) or (2, -9).
- Check: put (5, -5) into the original: 16(3)^2 - 9(0)^2 = 144. It works.
- On the ACT: 4 choices. Online testers can graph the equation in the built-in Desmos and see which way it opens.

## Worked examples
### The problem
On screen: In the xy-plane, what are the vertices of the graph of 16(x - 2)^2 - 9(y + 5)^2 = 144?
A. (11, -5) and (-7, -5)
B. (5, -5) and (-1, -5)
C. (2, -1) and (2, -9)
D. (1, 5) and (-5, 5)
- Which conic: the squared terms have opposite signs, so it is a hyperbola.
- Standard form: (x - 2)^2/9 - (y + 5)^2/16 = 1. The x term is positive, so it opens left and right.
- Center (2, -5), a = sqrt(9) = 3. Vertices (5, -5) and (-1, -5).
- Check: 16(5 - 2)^2 - 9(-5 + 5)^2 = 16(9) - 0 = 144. The other vertex: 16(-1 - 2)^2 - 0 = 144.
- Answer: B ((5, -5) and (-1, -5)).
- A: moves 9 units from the center, the squared value, instead of its root 3. C: moves up and down by 4, using the y term; this hyperbola opens left and right, and (2, -1) gives 0 - 9(16) = -144, not 144. D: flips the center to (-2, 5) by copying the signs from the parentheses.

## Traps to call out
- `forgot_root` at 1:45: choice A uses 9 as the distance.
- `wrong_feature` at 1:45: choice C gives the points 4 above and below the center (the ends of the other axis) instead of the vertices.
- `sign_error` at 1:45: choice D copies the signs instead of flipping them.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices.
- 0:15 The squared terms light up: "+16(x - 2)^2" in green and "-9(y + 5)^2" in red, with the label "opposite signs: hyperbola".
- 0:35 Divide-by-144 line, then the standard form with the positive x term boxed and the label "opens left and right".
- 1:00 Grid from x = -6 to 10 and y = -14 to 4. Center dot at (2, -5). The two branches are drawn opening left and right, with vertex dots at (-1, -5) and (5, -5) and arrows of length 3 from the center.
- 1:25 Check line for (5, -5) with a green check. Choice B highlighted. Ace points at both vertex dots, nonverbal.
- 1:45 The points of choice C are drawn at (2, -1) and (2, -9), far from either branch, with a red X. Red labels: A "9 is a^2", C "not on the curve", D "signs copied".
- 2:30 Card: "On the ACT: 4 choices | Desmos built in online".
- 2:45 Recap: "Opposite signs: hyperbola. Opens along the positive term. Vertices: a from the center." Practice prompt card.

## Desmos segment
- Type `16(x-2)^2` right arrow `-9(y+5)^2` right arrow `=144`: a hyperbola opening left and right.
- Type `(5,-5)` and `(-1,-5)`: both points sit on the turning points of the two branches. Type `(2,-1)`: the point sits between the branches, on neither curve.

## Practice prompt
In the xy-plane, which way does the graph of y^2/25 - (x - 1)^2/4 = 1 open, and what are its vertices?
Answer: It opens up and down, with vertices (1, 5) and (1, -5). The y term is positive, so it opens up and down. The center is (1, 0), and a = sqrt(25) = 5, so the vertices are 5 above and below the center. Check (1, 5): 25/25 - 0 = 1.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
