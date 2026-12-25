---
video_id: BOTH-MATH-U00-S09-EXP-01
title: Checking answer choices by graphing
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U00
skill_ids: [BOTH-MATH-U00-S09]
target_minutes: 4
priority: 4
visual_style: blueprint-lab
---

## Goal
The student can decide which answer choice is equivalent to an expression by graphing the original and each choice and keeping the one whose graph matches everywhere, knowing that one matching input proves nothing.

## Concepts
Two expressions are equivalent when they give the same output for every input.
Equal outputs everywhere means identical graphs.
Graph the original as y = (original), then each choice as y = (choice) on its own line.
The equivalent choice disappears into the original's graph; a wrong choice separates somewhere, even if it crosses at a point.
Matching at one input, such as x = 0, is not proof of equivalence.
Toggle graphs on and off with the colored circle at the left of each line to test one choice at a time.

## Prerequisites
BOTH-MATH-U00-S01 (typing in Desmos, video BOTH-MATH-U00-S01-EXP-01). Distributing and combining like terms.

## Outline
- 0:00 Hook: worked example 2 on screen; Ace plugs in x = 0, sees three choices give the same number as the original, and freezes
- 0:20 What equivalent means: same output for every x, so the same graph
- 0:45 Worked example 1 (easy): a linear expression, four lines, one match
- 1:40 Why one plug-in is not proof: two different graphs can cross
- 2:00 Worked example 2 (test level): a rational expression and two choices that match only at x = 0
- 3:20 Recap and practice prompt

## Script notes
- An expression is a math phrase with no equals sign, like 2(x + 3) - (x - 4). Two expressions are equivalent when every input gives them the same output.
- If the outputs match for every x, then y = (first) and y = (second) draw the same graph. So graph the original and each choice; the right choice lands exactly on top of the original.
- A wrong choice can still agree with the original at one input. On the graph, that is a single crossing point. Plugging in that one value would make the wrong choice look right. The graph shows the whole picture at once.
- Toggling: each line in Desmos has a colored circle on its left. Click it to hide or show that graph, so you can show one choice at a time against the original.
- A rational expression (a fraction with x in the denominator) can have a missing point where the denominator is 0. The simplified choice matches everywhere else, which is why the question says "for x not equal to" that value.
- By hand, expand and simplify to confirm. The graph is the check; the algebra is the proof.

## Worked examples
### Worked example 1 (easy)
On screen:
Which expression is equivalent to 2(x + 3) - (x - 4)?
A) x + 2
B) x + 10
C) 3x + 2
D) x + 7

Steps:
1. Line 1: y=2(x+3)-(x-4).
2. Lines 2 to 5: y=x+2, y=x+10, y=3x+2, y=x+7. Hide all four, then show them one at a time.
3. Only y = x + 10 lands exactly on line 1. The others are separate lines.
4. By hand: 2x + 6 - x + 4 = x + 10.

Answer: B) x + 10.

Why the wrong choices are wrong:
- A) x + 2: subtracts x but keeps -4, so the minus sign never reaches the 4: 2x + 6 - x - 4.
- C) 3x + 2: adds x instead of subtracting it: 2x + 6 + x - 4.
- D) x + 7: multiplies only the x by 2: 2x + 3 - x + 4.

### Worked example 2 (test level)
On screen:
For x not equal to -3, which expression is equivalent to (x^2 - 9)/(x + 3) + 2x?
A) 3x + 3
B) x^2 + 3x - 3
C) 3x - 3
D) x - 3

Steps:
1. Plug in x = 0: the original gives -9/3 + 0 = -3. Choices B, C and D all give -3 as well. One plug-in can't decide.
2. Line 1: y=(x^2-9)/(x+3)+2x. Desmos draws a straight line (with a missing point at x = -3 that is too small to see).
3. Show each choice. C lands exactly on line 1. B is a parabola that meets the line only at x = 0, where it just touches it. D is a less steep line that crosses the original at (0, -3) and then separates. A is a line parallel to the original, 6 units above it.
4. By hand: x^2 - 9 = (x + 3)(x - 3), so the fraction is x - 3, and x - 3 + 2x = 3x - 3.

Answer: C) 3x - 3.

Why the wrong choices are wrong:
- A) 3x + 3: factors x^2 - 9 as (x + 3)(x + 3), so the fraction becomes x + 3.
- B) x^2 + 3x - 3: it matches the original at x = 0 only; at x = 1 the original gives 0 and B gives 1.
- D) x - 3: simplifies the fraction and then drops the 2x. It also matches the original at x = 0, and only there.

## Traps to call out
- `partial_check` at 0:00 and 2:00: choices B and D in worked example 2 match the original at x = 0 and nowhere else.
- `sign_error` at 0:45: choice A in worked example 1 keeps -4 after subtracting (x - 4). (This code is mapped to other skills in traps.csv; its meaning fits exactly.)
- `distribution_error` at 0:45: choice D in worked example 1 multiplies only the x by 2. (This code is mapped to other skills in traps.csv; its meaning fits exactly.)

## Visuals
- Blueprint grid background; Desmos screens shown full frame.
- 0:00 Question card for worked example 2. Ace writes "x = 0" on a notepad, gets -3 for the original and -3 for each of B, C and D, and freezes with his pencil hovering over all three.
- 0:20 Two identical graphs sliding into each other. Callout: "Same output for every x = same graph."
- 0:45 Worked example 1. Window x from -10 to 10, y from -10 to 15. The original in black; choices toggled on one at a time in color. When x + 10 turns on, it vanishes into the black line; a green check appears.
- 1:40 Two different graphs crossing at one point, the crossing circled. Callout: "They agree here. Only here."
- 2:00 Worked example 2. Window x from -6 to 6, y from -15 to 15. B's parabola touches the line at (0, -3) and curves away; D's line crosses at (0, -3) and fans away; C disappears into the original. Ace watches B and D peel away, crosses them out on his notepad, and circles C.
- 3:20 Recap card: "Original on line 1. One choice per line. Keep the one that disappears." Ace gives one small nod (the only celebration). Then the practice prompt card.

## Desmos segment
1. Line 1: type `y=(x^2` right arrow `-9)/(x+3)` right arrow `+2x`. The parentheses keep all of x^2 - 9 on top; the right arrow leaves the denominator before +2x. Students see a straight line.
2. Lines 2 to 5: type `y=3x+3`, `y=x^2` right arrow `+3x-3`, `y=3x-3`, `y=x-3`.
3. Click the colored circles on lines 2 to 5 to hide them all, then show one at a time. Only line 4 disappears into line 1.
4. With line 3 showing, zoom in near (0, -3): the parabola touches the line there and then curves away on both sides.

## Practice prompt
Which expression is equivalent to (x + 4)^2 - 8x?
A) x^2 - 8x + 16
B) x^2 - 4x + 16
C) x^2 + 8x + 16
D) x^2 + 16

Answer: D) x^2 + 16. Graph y = (x + 4)^2 - 8x and each choice; only D lands on it. By hand: (x + 4)^2 = x^2 + 8x + 16, and x^2 + 8x + 16 - 8x = x^2 + 16. A) squares each term separately, (x + 4)^2 as x^2 + 16, then subtracts 8x. B) uses 4x as the middle term instead of 8x. C) is (x + 4)^2 without the -8x. All four choices agree with the original at x = 0 (each gives 16), so plugging in 0 alone can't decide.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
