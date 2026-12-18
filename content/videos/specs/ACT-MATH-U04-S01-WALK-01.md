---
video_id: ACT-MATH-U04-S01-WALK-01
title: Conic sections: worked problem 1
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
The student can put an ellipse equation into standard form, read its center with the signs flipped, and find the length of an axis from the square root of a denominator.

## Concepts
- Standard form of an ellipse has 1 on the right side: divide every term by the constant to get there.
- The center comes from the parentheses, with the signs flipped.
- Each denominator is a squared distance: its square root is how far the ellipse reaches from its center.
- A whole axis runs from edge to edge, so its length is twice that root.

## Prerequisites
ACT-MATH-U04-S01-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: divide by 36 to reach standard form.
- 0:40 Step 2: read the center, flipping the signs: (-2, 1).
- 1:00 Step 3: square roots of the denominators: 2 across, 3 up and down.
- 1:20 Step 4: the longer axis is vertical, 2 x 3 = 6 long.
- 1:40 Check two edge points in the original equation.
- 1:55 Why each wrong choice is wrong.
- 2:35 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- Standard form for an ellipse is (x - h)^2/a^2 + (y - k)^2/b^2 = 1. The 1 on the right matters: only then are the denominators the squared distances.
- 9(x + 2)^2 + 4(y - 1)^2 = 36 is not in that form yet. Divide every term by 36: 9/36 = 1/4 and 4/36 = 1/9, so the equation becomes (x + 2)^2/4 + (y - 1)^2/9 = 1. Notice the 9 and the 4 trade places: the coefficient 9 ends up putting a 4 under the x term.
- Center: (x + 2) is x - (-2) and (y - 1) gives 1, so the center is (-2, 1).
- Under x: 4, so the ellipse reaches sqrt(4) = 2 left and right. Under y: 9, so it reaches sqrt(9) = 3 up and down.
- The longer axis goes the way of the bigger reach: up and down, 3 + 3 = 6 long. The shorter axis is 2 + 2 = 4 long.
- On the ACT: 4 choices. Desmos (built in for online testers) can graph the equation as given, so you can check the edges on the grid; paper testers do it by hand as shown.

## Worked examples
### The problem
On screen: In the xy-plane, the graph of 9(x + 2)^2 + 4(y - 1)^2 = 36 is an ellipse. What are the center of the ellipse and the length of its longer axis?
A. Center (2, -1); longer axis 6
B. Center (-2, 1); longer axis 3
C. Center (-2, 1); longer axis 6
D. Center (-2, 1); longer axis 18
- Standard form: divide by 36. (x + 2)^2/4 + (y - 1)^2/9 = 1.
- Center: flip the signs inside the parentheses: (-2, 1).
- Roots: sqrt(4) = 2 left and right, sqrt(9) = 3 up and down.
- Longer axis: vertical, 2 x 3 = 6.
- Check: the top point (-2, 4) gives 9(0)^2 + 4(3)^2 = 36. The right point (0, 1) gives 9(2)^2 + 4(0)^2 = 36. Both are on the ellipse.
- Answer: C (center (-2, 1); longer axis 6).
- A: (2, -1) copies the signs from the parentheses instead of flipping them. B: 3 is only the reach from the center up to the top, half of the axis. D: 18 doubles 9, the squared distance, without taking its square root first.

## Traps to call out
- `sign_error` at 1:55: choice A keeps the signs from (x + 2) and (y - 1).
- `forgot_double` at 1:55: choice B stops at the distance from the center to one end. (This code is mapped to other skills in traps.csv; its meaning, forgetting to double, fits exactly.)
- `forgot_root` at 1:55: choice D works with the squared value 9 instead of its root 3.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices.
- 0:15 The equation with "divide every term by 36" and arrows to all three terms; it turns into (x + 2)^2/4 + (y - 1)^2/9 = 1.
- 0:40 "+2" flips to "h = -2" and "-1" flips to "k = 1". A center dot appears at (-2, 1) on a grid from x = -6 to 2 and y = -3 to 5.
- 1:00 The ellipse is drawn: arrows 2 units left and right labeled "sqrt(4) = 2", arrows 3 units up and down labeled "sqrt(9) = 3". Edge points labeled (-4, 1), (0, 1), (-2, 4) and (-2, -2).
- 1:20 The vertical axis lights up from (-2, -2) to (-2, 4) with the label "6". Choice C highlighted. Ace measures the axis with a ruler, nonverbal.
- 1:40 Check lines for (-2, 4) and (0, 1) with green checks.
- 1:55 Red labels: A "signs not flipped", B "only half the axis", D "doubled before the root".
- 2:35 Card: "On the ACT: 4 choices | Desmos built in online".
- 2:45 Recap: "Divide to get 1. Flip the signs. Root, then double." Practice prompt card.

## Desmos segment
- Type `9(x+2)^2` right arrow `+4(y-1)^2` right arrow `=36`: the ellipse appears, reaching from y = -2 to y = 4 along x = -2, so the vertical axis is 6 long.

## Practice prompt
In the xy-plane, the graph of 16x^2 + y^2 = 64 is an ellipse. What is the length of its shorter axis?
Answer: 4. Divide by 64: x^2/4 + y^2/64 = 1. The ellipse reaches sqrt(4) = 2 left and right and sqrt(64) = 8 up and down. The shorter axis is horizontal, 2 x 2 = 4 long. (The longer axis is 16.)

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
