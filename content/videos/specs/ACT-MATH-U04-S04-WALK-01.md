---
video_id: ACT-MATH-U04-S04-WALK-01
title: Logical reasoning, proof and constructions: worked problem 1
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U04
skill_ids: [ACT-MATH-U04-S04]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can prove that vertical angles are congruent using two linear pairs and subtraction, giving a reason for every step.

## Concepts
- Two angles form a linear pair when they share a side and their other sides form a straight line; their measures add to 180 degrees.
- If two sums are both 180 degrees and share an angle, subtracting that shared angle leaves the other two angles equal.
- Every step needs a reason. How the figure looks is not a reason.

## Prerequisites
ACT-MATH-U04-S04-EXP-01.

## Outline
- 0:00 The question and figure on screen, read once.
- 0:15 Step 1: angle AEC and angle CEB form a linear pair, so they add to 180 degrees.
- 0:40 Step 2: angle CEB and angle BED form a linear pair, so they add to 180 degrees.
- 1:05 Step 3: subtract angle CEB from both: angle AEC = angle BED.
- 1:30 Why each wrong choice is wrong.
- 2:20 On the ACT.
- 2:40 Recap and practice prompt.

## Script notes
- The figure: line AB runs left to right with A on the left and B on the right. Line CD crosses it at E, slanting from C at the upper left down to D at the lower right, at about 60 degrees to line AB. So C is above line AB on the left side, and D is below it on the right side. Angle AEC is the angle at the upper left between rays EA and EC; angle BED is the angle at the lower right between rays EB and ED. They are vertical angles: they share only the vertex E and point in opposite directions.
- Step 1: rays EA and EB form the straight line AB, so angle AEC and angle CEB form a linear pair: m angle AEC + m angle CEB = 180 degrees. Reason: angles in a linear pair add to 180 degrees.
- Step 2: rays EC and ED form the straight line CD, so angle CEB and angle BED form a linear pair: m angle CEB + m angle BED = 180 degrees. Same reason.
- Step 3: both sums equal 180, so m angle AEC + m angle CEB = m angle CEB + m angle BED. Subtract m angle CEB from both sides: m angle AEC = m angle BED. Reason: subtraction property of equality. Equal measures mean the angles are congruent.
- The angle CEB is the bridge: it appears in both linear pairs, which is why subtracting it works.
- On the ACT: 4 choices. Proof questions usually ask for a missing step or reason, or for the argument that works.

## Worked examples
### The problem
On screen: Lines AB and CD intersect at point E. Which of the following arguments proves that angle AEC is congruent to angle BED?
A. Both angles look like they measure about 60 degrees in the figure, so they are congruent.
B. Angle AEC and angle BED form a linear pair, so their measures add to 180 degrees, which makes them congruent.
C. It is given that angle AEC is congruent to angle BED.
D. Angle AEC and angle CEB form a linear pair, and so do angle CEB and angle BED. Both sums are 180 degrees, so subtracting the measure of angle CEB from each gives m angle AEC = m angle BED.
- Linear pair 1: m angle AEC + m angle CEB = 180 degrees.
- Linear pair 2: m angle CEB + m angle BED = 180 degrees.
- Subtract m angle CEB from both: m angle AEC = m angle BED, so the angles are congruent.
- Answer: D (the two linear pairs, then subtraction).
- A: how a figure looks is not a reason; figures are not always drawn to scale. B: angle AEC and angle BED are vertical angles, not a linear pair (they do not share a side), and two angles that add to 180 degrees need not be equal anyway. C: the congruence is what has to be proved, so it cannot be used as given.

## Traps to call out
- `wrong_angle` at 1:30: choice B pairs angle AEC with angle BED, the wrong angle for a linear pair. (This code is mapped to other skills in traps.csv; its meaning fits exactly.)
- None from traps.csv at 1:30: choice A trusts the picture, and choice C assumes what it is supposed to prove.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices. The figure: a horizontal line through A (left) and B (right); a slanted line through C (upper left) and D (lower right); they cross at E in the middle. Angle AEC is shaded blue at the upper left, angle BED blue at the lower right, and angle CEB (the wide angle above line AB, between EC and EB, about 120 degrees) yellow.
- 0:15 The straight line AB glows; angles AEC and CEB together form a half circle labeled "180".
- 0:40 The straight line CD glows; angles CEB and BED together form a half circle labeled "180".
- 1:05 The two equations stacked, with the yellow "m angle CEB" crossed out on both sides, leaving "m angle AEC = m angle BED". Choice D highlighted. Ace slides the yellow angle out of both equations like a puzzle piece, nonverbal.
- 1:30 Red labels: A "looks are not reasons", B "these are vertical, not a linear pair", C "that's the goal, not a given".
- 2:20 Card: "On the ACT: 4 choices | Every step needs a reason".
- 2:40 Recap: "Two linear pairs share one angle. Subtract it." Practice prompt card.

## Desmos segment
None.

## Practice prompt
Lines AB and CD intersect at point E, as before (not drawn to scale). m angle AEC = (3x + 10) degrees and m angle BED = (5x - 20) degrees. What is m angle AEC?
Answer: 55 degrees. Vertical angles are congruent, so 3x + 10 = 5x - 20. Then 30 = 2x and x = 15. m angle AEC = 3(15) + 10 = 55 degrees. Check: 5(15) - 20 = 55. (Then m angle CEB = 180 - 55 = 125 degrees.)

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
