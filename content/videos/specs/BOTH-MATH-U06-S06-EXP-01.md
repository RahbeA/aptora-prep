---
video_id: BOTH-MATH-U06-S06-EXP-01
title: Graph transformations
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U06
skill_ids: [BOTH-MATH-U06-S06]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can describe how adding or subtracting inside or outside a function shifts its graph, and can move a known point to its new location.

## Concepts
- A transformation moves or reshapes a graph. A translation (shift) slides it without changing its shape.
- Outside change, y = f(x) + k: the graph moves up k units (down if k is negative). Every point (a, b) becomes (a, b + k).
- Inside change, y = f(x - h): the graph moves right h units. y = f(x + h) moves it left h units. Every point (a, b) becomes (a + h, b) for f(x - h).
- Inside changes act opposite to how they look, because x - h = a means x = a + h.
- Reflection: y = -f(x) flips the graph over the x-axis; (a, b) becomes (a, -b).

## Prerequisites
BOTH-MATH-U06-S01 (function notation and evaluating functions), hard prerequisite. Video BOTH-MATH-U06-S01-EXP-01.

## Outline
- 0:00 Hook: "y = (x + 5)^2 - 7. Ace says: right 5, down 7." On screen, his arrow points right. Is he right?
- 0:25 What a transformation is. Outside changes move y; inside changes move x.
- 1:00 Worked example 1: a point on y = f(x) moved by + 3 outside.
- 1:45 Why inside shifts look backward: solving x + 5 = 0.
- 2:30 Worked example 2: describe y = (x + 5)^2 - 7 compared with y = x^2.
- 3:30 Reflection over the x-axis in one picture.
- 4:05 On the ACT / On the SAT.
- 4:30 Recap and practice prompt.

## Script notes
- A transformation is a change to a function's rule that moves, flips or stretches its graph.
- Outside the function means after f does its work: f(x) + 3 adds 3 to every output, so every point rises 3.
- Inside the function means before f does its work: f(x + 5) feeds x + 5 into f. The old input 0 is now reached when x + 5 = 0, at x = -5. So the graph moves left 5, even though there is a plus sign.
- A memory line: outside does what it says; inside does the opposite.
- The vertex of y = x^2 is (0, 0). For y = (x + 5)^2 - 7 it is (-5, -7): left 5, down 7.
- Reflection: a minus sign outside, -f(x), flips every output's sign. The graph flips over the x-axis.
- On the ACT: 4 choices (A to D). Online testers have Desmos built in; paper testers use their own permitted calculator.
- On the SAT: multiple choice or student-produced response, with Desmos in Bluebook for the whole Math section.

## Worked examples
### Worked example 1 (easy)
On screen: The point (2, 5) lies on the graph of y = f(x). Which point must lie on the graph of y = f(x) + 3?
A. (2, 8)
B. (5, 5)
C. (-1, 5)
D. (2, 2)
- The + 3 is outside, so it changes outputs only.
- f(2) = 5, so at x = 2 the new graph has y = 5 + 3 = 8.
- Answer: A (2, 8).
- B moves the point right 3, treating an outside change as an inside one. C moves it left 3, the same confusion. D moves it down instead of up.

### Worked example 2 (test level)
On screen: Which of the following describes how the graph of y = (x + 5)^2 - 7 can be obtained from the graph of y = x^2?
A. Shift left 5 units and down 7 units
B. Shift right 5 units and down 7 units
C. Shift left 5 units and up 7 units
D. Shift right 5 units and up 7 units
- Inside: x + 5 is zero when x = -5, so the vertex moves from x = 0 to x = -5: left 5.
- Outside: - 7 lowers every output by 7: down 7.
- New vertex: (-5, -7). Check: at x = -5, y = 0^2 - 7 = -7.
- Answer: A.
- B is Ace's mistake: reading + 5 inside as "right". C flips the vertical shift. D flips both.

## Traps to call out
- `sign_error` at 0:00 and 1:45: reading x + 5 inside the function as a shift to the right.
- `wrong_feature` at 2:30: choice C keeps the correct horizontal shift but reads the vertical shift with the wrong sign, describing a different vertex.

## Visuals
- 0:00 Blueprint grid. "y = (x + 5)^2 - 7". Ace draws a confident arrow to the right from (0, 0).
- 0:25 Split card: "Outside: f(x) + k moves up or down" | "Inside: f(x - h) moves right or left (opposite)".
- 1:00 Graph, x from -2 to 8, y from -2 to 10: a generic curve through (2, 5); the point rises to (2, 8) with an upward arrow labeled "+3".
- 1:45 Callout: "x + 5 = 0 means x = -5". A small number line with an arrow from 0 to -5.
- 2:30 Graph, x from -10 to 3, y from -9 to 8: y = x^2 in gray and y = (x + 5)^2 - 7 in blue, vertices (0, 0) and (-5, -7) labeled, with arrows left 5 and down 7. Ace erases his right arrow and redraws it pointing left.
- 3:30 Graph of y = x^2 and y = -x^2, x from -4 to 4, y from -10 to 10, with (2, 4) and (2, -4) marked and connected by a dashed vertical line.
- 4:05 Two-column card: "On the ACT: 4 choices; Desmos online or your own calculator on paper" | "On the SAT: multiple choice or enter your own answer; Desmos in Bluebook".
- 4:30 Recap card: "Outside: does what it says. Inside: does the opposite. Minus outside: flip." Then the practice prompt card.

## Desmos segment
- Type `y=x^2` and on a new line `y=(x+5)^2-7`. Click the second parabola: its vertex shows as (-5, -7), confirming left 5 and down 7.

## Practice prompt
Suppose f(5) = 7 and g(x) = f(x - 2) + 1. Find g(7). (Enter your answer.)
Answer: 8. g(7) = f(7 - 2) + 1 = f(5) + 1 = 7 + 1 = 8.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
