---
video_id: BOTH-MATH-U10-S05-TRAP-01
title: Trap: The wrong trig ratio
type: TRAP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U10
skill_ids: [BOTH-MATH-U10-S05]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student labels opposite, adjacent and hypotenuse from the angle the question names, every time, before writing a trig ratio.

## Concepts
Opposite and adjacent depend on which angle you stand at. They swap when the angle changes.
The hypotenuse never changes: it is always across from the right angle.
Check the ratio against SOH CAH TOA before choosing.

## Prerequisites
BOTH-MATH-U10-S05-EXP-01.

## Outline
- 0:00 The question on screen; viewer gets a few seconds to pick
- 0:12 Ace labels the sides from angle D by mistake and picks B
- 0:25 Reveal: 9/41 is sin D, not sin E
- 0:45 Why: standing at E, the opposite side is DF, not EF
- 1:00 The fix, worked in full: stand at E, label, SOH
- 1:30 Fix in one sentence, and practice prompt

## Script notes
- In triangle DEF, angle F is the right angle, so DE (41) is the hypotenuse.
- Ace looks at the short side EF = 9 and uses it as the opposite side. But EF touches angle E, so from E it is the adjacent side. EF is opposite angle D. Ace found sin D.
- Stand at E: the side across the triangle, not touching E, is DF = 40. That is the opposite side. sin E = opposite / hypotenuse = 40/41.
- The hypotenuse stays 41 no matter which acute angle you pick. Only opposite and adjacent swap.
- Size check: E is the larger acute angle here (it is across from the longer leg), so sin E should be close to 1. 40/41 is about 0.98; 9/41 is about 0.22.
- The fix in one sentence: put your finger on the named angle, label opposite, adjacent and hypotenuse from there, then use SOH CAH TOA.

## Worked examples
### Worked example 1 (test level)
On screen:
In right triangle DEF, angle F is the right angle. DE = 41, EF = 9 and DF = 40. What is sin E?
A. 9/40
B. 9/41
C. 40/9
D. 40/41

Steps:
1. The right angle is at F, so the hypotenuse is DE = 41.
2. From angle E: EF = 9 touches E, so it is adjacent. DF = 40 does not touch E, so it is opposite.
3. sin E = opposite / hypotenuse = 40/41.
4. Check: 9^2 + 40^2 = 81 + 1600 = 1681 = 41^2, so the sides fit a right triangle.

Answer: D (40/41).

Why the wrong choices are wrong:
- A. 9/40: adjacent over opposite, which is 1 / tan E (and equals tan D).
- B. 9/41: labels the sides from angle D; this is sin D (and cos E).
- C. 40/9: opposite over adjacent, which is tan E, not sin E.

## Traps to call out
- `wrong_ratio` at 0:12 and 0:45: Ace uses EF as the opposite side of E (choice B); choices A and C use a tangent-type ratio.
- `wrong_angle` at 0:25: choice B is the sine of the other acute angle, D.

## Visuals
- 0:00 Question card with choices A to D and a 5 second countdown ring. Triangle DEF with F at the bottom right (right angle mark), E at the bottom left, D at the top right. EF along the bottom labeled 9, DF up the right side labeled 40, DE slanted labeled 41. Draw it to scale: a short bottom side and a tall right side, so the triangle is tall and narrow.
- 0:12 Ace stands at corner D by mistake, labels EF "opposite" and taps B confidently.
- 0:25 A label "sin D = 9/41" slides under choice B. Red flash. Ace's smile drops.
- 0:45 Ace walks to corner E. The labels rearrange: EF turns teal "adjacent", DF turns orange "opposite", DE stays purple "hypotenuse".
- 1:00 Correct line: "sin E = opp / hyp = 40/41". D highlighted, green check.
- 1:30 Fix card: "Stand at the named angle. Label. Then SOH CAH TOA."

## Desmos segment
None.

## Practice prompt
In right triangle XYZ, angle Y is the right angle. XY = 12, YZ = 35 and XZ = 37. What is cos X?

Answer: 12/37. From angle X, the adjacent side is XY = 12 (it touches X and is not the hypotenuse), and the hypotenuse is XZ = 37. cos X = 12/37. Using YZ = 35 gives 35/37, which is cos Z, the ratio from the wrong angle.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
