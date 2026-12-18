---
video_id: ACT-MATH-U02-S01-WALK-01
title: Domain and range: worked problem 1
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S01]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find both the domain and the range of a square root function by listing what could break it, solving that condition, and finding the smallest and largest outputs.

## Concepts
- List what could break the function first: here, a square root, so the inside must be >= 0.
- Solve the condition for x. An x^2 inequality like x^2 <= 16 has two boundaries, -4 and 4.
- Find the smallest and largest outputs by asking when the inside is smallest and largest.
- Write the domain and the range as inequalities, and keep x-values and y-values apart.

## Prerequisites
ACT-MATH-U02-S01-EXP-01.

## Outline
- 0:00 The question on screen, read once.
- 0:15 Step 1: list what could break it. One square root, no fraction.
- 0:30 Step 2: solve 16 - x^2 >= 0 to get -4 <= x <= 4.
- 1:00 Step 3: smallest and largest outputs. The inside runs from 0 (at x = 4 or -4) up to 16 (at x = 0), so the output runs from 0 to 4.
- 1:35 Step 4: write both as inequalities and match the choice.
- 1:50 Why each wrong choice is wrong.
- 2:30 On the ACT.
- 2:40 Recap and practice prompt.

## Script notes
- Start every domain problem by listing what could break it. This function has a square root and no fraction, so the only rule is: the inside must be at least 0.
- 16 - x^2 >= 0 means x^2 <= 16. Both 4 and -4 square to 16, and any x between them squares to less than 16. So -4 <= x <= 4. Stopping at "x <= 4" lets in x = -5, but 16 - 25 = -9 is negative.
- For the range, think about the inside. On the domain, 16 - x^2 is smallest at the ends (x = 4 or x = -4), where it equals 0, and largest at x = 0, where it equals 16.
- The square root turns those into outputs: sqrt(0) = 0 and sqrt(16) = 4. So the outputs run from 0 to 4. The graph is the top half of a circle of radius 4, which matches: it never goes below the x-axis or above height 4.
- Keep the two answers apart: domain is about x, range is about y.
- On the ACT: 4 answer choices, and a calculator is allowed on Math (Desmos is built in for online testers; paper testers bring a permitted calculator). Graphing y = sqrt(16 - x^2) shows the half circle and confirms both answers.

## Worked examples
### The problem
On screen: Which of the following gives the domain and the range of f(x) = sqrt(16 - x^2)?
A. domain x <= 4; range y >= 0
B. domain -4 <= x <= 4; range 0 <= y <= 16
C. domain 0 <= x <= 4; range -4 <= y <= 4
D. domain -4 <= x <= 4; range 0 <= y <= 4
- What could break it: the square root. Condition: 16 - x^2 >= 0.
- Solve: x^2 <= 16, so -4 <= x <= 4.
- Smallest output: at x = 4 or x = -4, f = sqrt(0) = 0.
- Largest output: at x = 0, f = sqrt(16) = 4.
- Every value between 0 and 4 comes out somewhere in between, so the range is 0 <= y <= 4.
- Check one point: f(2) = sqrt(16 - 4) = sqrt(12), about 3.46, which is between 0 and 4.
- Answer: D (domain -4 <= x <= 4; range 0 <= y <= 4).
- A: keeps only x <= 4 and misses the -4 boundary, so it lets in x = -5, where the inside is -9. It also misses the top of the range. B: stops at the inside's largest value, 16, without taking the square root. C: swaps the roles, putting the range's numbers in the domain and the domain's numbers in the range.

## Traps to call out
- `missed_root` at 1:50: choice A finds only the boundary 4 and misses -4.
- `forgot_root` at 1:50: choice B gives 16, the inside, instead of sqrt(16) = 4.
- `domain_range_swap` at 1:50: choice C mixes up the x-values and the y-values.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices.
- 0:15 Checklist card: "fraction? no. square root? yes: inside >= 0."
- 0:30 Number line from -6 to 6 with closed dots at -4 and 4 and the segment between them shaded. Test points: x = -5 gives "16 - 25 = -9" in red; x = 0 gives "16" in green.
- 1:00 Graph of y = sqrt(16 - x^2), x from -6 to 6, y from -1 to 6: the top half of a circle. Dots at (-4, 0), (0, 4), (4, 0). A horizontal bracket under the curve labeled "domain -4 to 4" and a vertical bracket labeled "range 0 to 4".
- 1:35 Choice D highlighted. Ace stamps a check mark on it, nonverbal.
- 1:50 Red labels: A "missed -4", B "forgot the root: sqrt(16) = 4", C "x and y swapped".
- 2:30 Card: "On the ACT: 4 choices. Calculator allowed on Math."
- 2:40 Recap: "List what breaks it. Solve for x. Smallest and largest outputs. Write both." Practice prompt card.

## Desmos segment
None.

## Practice prompt
What is the range of g(x) = 9 - sqrt(x - 4)?
A. y >= 9
B. y <= 9
C. y >= 4
D. y <= 5
Answer: B (y <= 9). The domain is x >= 4. The root is 0 at x = 4 and grows from there, so g starts at 9 - 0 = 9 and only goes down: y <= 9. A forgets that subtracting the root makes the outputs smaller. C gives the domain's boundary, an x-value. D subtracts 4 from 9, treating the number inside the root as an output.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
