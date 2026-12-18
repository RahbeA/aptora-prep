---
video_id: BOTH-MATH-U02-S06-WALK-01
title: Graphing linear inequalities: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U02
skill_ids: [BOTH-MATH-U02-S06]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can write a two-variable inequality from a word problem, read its graph, and find the greatest whole-number value of one variable when the other is fixed.

## Concepts
- "At most" means less than or equal to (<=).
- Total time = (time per cake)(cakes) + (time per pie)(pies).
- The solution region of 2c + 1.5p <= 30 is on and below a solid boundary line.
- Fixing one variable turns the two-variable inequality into a one-variable inequality.
- Counts of cakes and pies must be whole numbers, so round down to stay within the limit.

## Prerequisites
BOTH-MATH-U02-S06-EXP-01. Helpful: BOTH-MATH-U01-S04 (writing inequalities from words).

## Outline
- 0:00 The problem on screen (no title card); Ace divides 30 by 1.5
- 0:15 Translate: "at most 30 hours" into 2c + 1.5p <= 30
- 0:45 The graph: solid line, region below
- 1:10 Fix c = 9 and solve for p
- 1:40 Check 8 and 9 pies
- 2:00 Why each wrong choice is tempting
- 2:35 Recap and practice prompt

## Script notes
- Name the variables: c is the number of cakes, p is the number of pies.
- Each cake takes 2 hours, so cakes take 2c hours. Each pie takes 1.5 hours, so pies take 1.5p hours. Total time is 2c + 1.5p.
- "At most 30 hours" means the total can be 30 or less: 2c + 1.5p <= 30.
- The graph: the boundary 2c + 1.5p = 30 meets the c-axis at (15, 0) and the p-axis at (0, 20). The line is solid (30 hours exactly is allowed). The test point (0, 0) gives 0 <= 30, true, so the region toward the origin, below the line, is shaded. Only whole-number points with c and p at least 0 make sense.
- Fix c = 9: 2(9) + 1.5p <= 30, so 18 + 1.5p <= 30, so 1.5p <= 12, so p <= 8.
- The question asks for the greatest number of pies, so p = 8. Check: 18 + 12 = 30 hours, exactly the limit. 9 pies would need 18 + 13.5 = 31.5 hours, too many.
- Ace's 20 is the most pies with no cakes at all; he forgot the 9 cakes already use 18 hours.
- On the ACT and the SAT, budget and time problems like this often ask for the greatest or least whole number that works.

## Worked examples
### The problem
On screen: A baker has at most 30 hours each week for baking. Each cake takes 2 hours to bake, and each pie takes 1.5 hours. This week the baker will bake 9 cakes. What is the greatest number of pies the baker can also bake this week?
A) 6
B) 8
C) 12
D) 20

- Step 1: 2c + 1.5p <= 30, with c cakes and p pies.
- Step 2: c = 9: 18 + 1.5p <= 30.
- Step 3: subtract 18: 1.5p <= 12. Divide by 1.5: p <= 8.
- Step 4: check: 2(9) + 1.5(8) = 18 + 12 = 30 <= 30. With 9 pies: 18 + 13.5 = 31.5 > 30.
- Answer: B) 8.

Why the wrong choices are wrong:
- A) 6: divides the 12 leftover hours by 2, the cake time, instead of 1.5.
- C) 12: stops at the 12 leftover hours and never divides by 1.5.
- D) 20: 30 / 1.5 ignores the 18 hours the 9 cakes use.

## Traps to call out
- `partial_check` at 0:00 and 2:00: Ace uses only the pie time and gets 20 (choice D), leaving out the cakes.
- `partial_step` at 1:10 and 2:00: stopping at 12 hours gives choice C.
- `wrong_inequality` at 0:15: "at most" is <=, not >=; with >= the question would have no greatest value.

## Visuals
- 0:00 Blueprint card with the problem and choices; small cake and pie icons with clocks "2 h" and "1.5 h". Ace writes "30 / 1.5 = 20" and taps D.
- 0:15 Phrase card: "at most 30" turns into "<= 30". Labels under each term: "cake hours", "pie hours".
- 0:45 Graph, c from 0 to 16 (horizontal), p from 0 to 22 (vertical): solid line from (0, 20) to (15, 0), region below shaded in light blue (first quadrant only). Test point (0, 0) with "0 <= 30: true".
- 1:10 Vertical line c = 9 drawn in white; it crosses the boundary at (9, 8). Algebra lines appear beside the graph.
- 1:40 Points (9, 8) in green on the line and (9, 9) in red just above it, with "30" and "31.5" tags. Ace's point (0, 20) glows at the top of the p-axis with the label "no cakes". Ace looks at the 9 cakes he left out and sets them on the counter.
- 2:00 Wrong-choice panel: A "used cake time", C "stopped early", D "forgot the cakes".
- 2:35 Recap card: "Translate the words, fix the known variable, solve, then round down to a whole number that fits." Practice prompt card.

## Desmos segment
None.

## Practice prompt
A student will spend at most $24 on granola bars that cost $1.50 each and juices that cost $2 each. Which combination of g granola bars and j juices is within the budget?
A) 8 granola bars and 7 juices
B) 10 granola bars and 5 juices
C) 6 granola bars and 8 juices
D) 12 granola bars and 3 juices

Answer: D. The inequality is 1.5g + 2j <= 24. A costs 12 + 14 = 26. B costs 15 + 10 = 25. C costs 9 + 16 = 25. D costs 18 + 6 = 24, which is exactly the limit, and "at most" includes it.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
