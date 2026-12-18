---
video_id: ACT-MATH-U02-S05-EXP-01
title: Piecewise functions
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S05]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can evaluate a piecewise function by testing the input against each condition first, handle boundary values (< versus <=), and solve f(x) = c by keeping only solutions that fit their piece.

## Concepts
- A piecewise function uses a different rule on each part of the domain. Each piece has its own rule and its own interval.
- To evaluate, test the input against the conditions first, then use that one rule only.
- At a boundary, the symbol decides: x < 1 leaves 1 out, x <= 1 lets 1 in. Exactly one piece owns each input.
- On a graph, each piece is drawn only over its interval; a filled dot means the endpoint is included, an open dot means it is not.
- To solve f(x) = c, solve each piece's equation, then keep only the solutions that meet that piece's condition.

## Prerequisites
BOTH-MATH-U06-S01 (function notation), video BOTH-MATH-U06-S01-EXP-01. BOTH-MATH-U01-S03 (inequalities), soft prerequisite.

## Outline
- 0:00 Hook: worked example 1 on screen. Ace plugs 1 into the second rule.
- 0:20 What a piecewise function is: rules with conditions, like a price list.
- 0:50 Test the input first; the boundary symbol decides which piece owns it.
- 1:20 Worked example 1 (easy): k(1) at the boundary.
- 2:10 The graph: each piece on its own interval, filled and open dots.
- 2:40 Solving f(x) = c: solve every piece, then keep only fits.
- 3:00 Worked example 2 (test level): all solutions of m(x) = 5.
- 4:15 On the ACT.
- 4:30 Recap and practice prompt.

## Script notes
- A piecewise function is written with a brace and several lines. Each line has a rule and a condition, the "if" part. The condition tells you which inputs that rule handles.
- Real-life version: a phone or shipping price that charges one way up to a point and another way after it.
- To evaluate f at a number, don't start computing. First read every condition and find the one the input meets. Then use that rule and ignore the others.
- Boundaries: "x <= 1" includes 1; "x > 1" does not. So in worked example 1, k(1) uses the first rule only. Every input belongs to exactly one piece, so a boundary value is never undefined unless no condition includes it.
- Graphs: each rule is drawn only over its own interval. At a boundary, a filled dot shows the included endpoint and an open dot shows the excluded one.
- Solving f(x) = c: set each rule equal to c and solve. Then test each answer against that rule's condition. A solution that falls outside its piece's interval is not a solution.
- On the ACT: 4 answer choices, and a calculator is allowed on Math (Desmos is built in for online testers; paper testers bring a permitted calculator). The Desmos video for this skill shows how to type a piecewise function with braces.

## Worked examples
### Worked example 1 (easy)
On screen: Let k(x) = 2x + 9 when x <= 1, and k(x) = x^2 + 3 when x > 1. Find k(1).
A. 4
B. 11
C. 15
D. k(1) is undefined.
- Test the input: 1 <= 1 is true. 1 > 1 is false.
- Use the first rule only: k(1) = 2(1) + 9 = 11.
- Answer: B (11).
- A: uses the second rule, 1^2 + 3 = 4, but 1 is not greater than 1. C: adds both rules, 11 + 4, but only one piece applies to each input. D: 1 is included by the "<=" in the first piece, so k(1) exists.

### Worked example 2 (test level)
On screen: Let m(x) = x^2 - 4 when x < 1, and m(x) = 3x + 2 when x >= 1. Which choice lists all values of x for which m(x) = 5?
A. 3 and 1
B. -3, 1 and 3
C. 1 only
D. -3 and 1
- First piece: x^2 - 4 = 5, so x^2 = 9 and x = 3 or x = -3. Its condition is x < 1: keep -3, throw out 3.
- Second piece: 3x + 2 = 5, so 3x = 3 and x = 1. Its condition is x >= 1: 1 fits. Keep it.
- Check: m(-3) = 9 - 4 = 5 and m(1) = 3 + 2 = 5. But m(3) uses the second rule: 9 + 2 = 11, not 5.
- Answer: D (-3 and 1).
- A: keeps 3, which fails x < 1, and drops -3, which fits. B: keeps every algebra answer without checking conditions. C: misses the solution -3 from the first piece.

## Traps to call out
- `wrong_piece` at 0:00 and 1:20: choice A in worked example 1 uses the rule whose condition excludes 1.
- `domain_error` at 1:20: choice D in worked example 1 calls an included boundary undefined.
- `extraneous_root` at 3:00: choice B in worked example 2 keeps x = 3, which doesn't check.
- `missed_root` at 3:00: choice C in worked example 2 finds only one of the two solutions.

## Visuals
- 0:00 Blueprint grid background. Worked example 1 card. Ace writes "1^2 + 3 = 4" and picks A, nonverbal.
- 0:20 A price-list sign: "up to 3 hours: $8 / over 3 hours: $8 + $2 per extra hour", morphing into the brace notation with "rule" and "condition" labels.
- 0:50 A number line with a boundary at 1: the left side shaded blue with a filled dot at 1, labeled "x <= 1: 2x + 9"; the right side shaded green with an open dot at 1, labeled "x > 1: x^2 + 3". The input 1 drops onto the line and lands in the blue zone.
- 1:20 Worked example 1 steps, choice B highlighted. Ace's "4" gets a red tag: "1 > 1 is false".
- 2:10 Graph, x from -4 to 4, y from -4 to 16: y = 2x + 9 drawn for x <= 1 with a filled dot at (1, 11); y = x^2 + 3 drawn for x > 1 with an open dot at (1, 4).
- 2:40 Text card: "Solve each piece. Keep only answers inside that piece's interval."
- 3:00 Worked example 2 card. Two columns: "x < 1: x = 3 or -3, keep -3" and "x >= 1: x = 1, keep". The 3 is struck out with "3 < 1? no".
- 4:15 Card: "On the ACT: 4 choices. Calculator allowed on Math: Desmos built in online; paper testers bring a permitted calculator."
- 4:30 Recap card: "Condition first, then rule. Watch < versus <=. Keep only answers that fit their piece." Practice prompt card.

## Desmos segment
None. (The skill's Desmos video, ACT-MATH-U02-S05-DESMOS-01, shows how to type and evaluate a piecewise function.)

## Practice prompt
Let p(x) = -x for x < 0, p(x) = x^2 for 0 <= x <= 2, and p(x) = 6 - x for x > 2. Find p(-5) + p(2) + p(4).

Answer: 11. p(-5): -5 < 0, so p(-5) = 5. p(2): 2 is in 0 <= x <= 2, so p(2) = 4. p(4): 4 > 2, so p(4) = 2. Total 5 + 4 + 2 = 11. A common slip is writing p(-5) = -5, which forgets that -(-5) = 5 and gives a total of 1.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
