---
video_id: BOTH-MATH-U06-S06-DESMOS-01
title: Graph transformations, the Desmos way
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U06
skill_ids: [BOTH-MATH-U06-S06, BOTH-MATH-U00-S06]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student uses Desmos, including sliders, to see which way each change in a rule moves a graph and to test answer choices for a described transformation.

## Concepts
- Sliders turn a constant into a number you can drag, so you can watch a shift happen.
- y = sqrt(x - h) + k moves the starting point of y = sqrt(x) from (0, 0) to (h, k).
- Typing each answer choice and checking one key point (here the starting point) is faster than sliding pictures in your head.

## Prerequisites
BOTH-MATH-U00-S06-DESMOS-01 (sliders), BOTH-MATH-U06-S06-EXP-01 (Graph transformations).

## Outline
- 0:00 The question on screen. Ace picks A: "left means minus."
- 0:20 Type f(x) = sqrt(x). Its starting point is (0, 0).
- 0:40 Type y = f(x - h) + k and add sliders for h and k.
- 1:05 Drag h: positive h moves right. Drag k: positive k moves up. So left 4 needs h = -4, which is f(x + 4).
- 1:35 Type each choice; only B starts at (-4, -2).
- 2:15 Hand check of the starting point.
- 2:35 Recap and practice prompt.

## Script notes
- f(x) = sqrt(x) starts at (0, 0) and rises to the right. Its starting point is the easiest point to track.
- A slider is a number you can drag. When you type a letter like h that has no value, Desmos offers an "add slider" button.
- In y = f(x - h) + k, dragging h to 3 moves the graph right 3. Dragging h to -4 moves it left 4, and f(x - (-4)) is f(x + 4).
- So "left 4 and down 2" is sqrt(x + 4) - 2. The starting point is where x + 4 = 0, at x = -4, with y = -2.
- On the SAT, Desmos is in Bluebook for the whole Math section. On the ACT, online testers have it built in; paper testers use the starting point check by hand.

## Worked examples
### Worked example 1 (test level)
On screen: To get the graph of y = g(x), the graph of y = sqrt(x) is moved left 4 units and down 2 units. Which equation defines g?
A. g(x) = sqrt(x - 4) - 2
B. g(x) = sqrt(x + 4) - 2
C. g(x) = sqrt(x + 2) - 4
D. g(x) = sqrt(x + 4) + 2
- Left 4 and down 2 move the starting point from (0, 0) to (-4, -2).
- In Desmos, type each choice. Starting points: A at (4, -2), B at (-4, -2), C at (-2, -4), D at (-4, 2).
- Only B starts at (-4, -2).
- Answer: B.
- A shifts right instead of left (Ace's "left means minus"). C swaps the horizontal and vertical amounts. D shifts up instead of down.

## Traps to call out
- `sign_error` at 0:00 and 1:05: choice A reads "left" as a minus inside.
- `wrong_feature` at 1:35: choice C puts the vertical shift inside and the horizontal shift outside.

## Visuals
- 0:00 Blueprint grid. Question card with all four choices. Ace writes "left = minus" and circles A.
- 0:20 Desmos panel, window x from -8 to 8, y from -5 to 5. y = sqrt(x) in gray with (0, 0) marked.
- 0:40 y = f(x - h) + k in blue with sliders h and k under it, both starting at 1.
- 1:05 Animation: h dragged from 3 to -4; the curve slides from right to left. Callout: "h = -4 means f(x + 4): left 4". Then k dragged to -2. Ace's eyebrows go up.
- 1:35 Four choices graphed in four colors, starting points labeled. Only the B curve's starting point lands on a green dot at (-4, -2). Ace crosses out A and taps B.
- 2:15 Card: "sqrt(x + 4) - 2: starts where x + 4 = 0, at (-4, -2)".
- 2:35 Recap card: "Track one key point. Inside: opposite. Outside: as written." Then the practice prompt card.

## Desmos segment
1. Line 1 type: `f(x)=sqrt(x)`. A half curve appears, starting at (0, 0).
2. Line 2 type: `y=f(x-h)+k`. Click "add slider" for both h and k. Two sliders appear.
3. Drag h to 3: the blue curve starts at (3, k). Drag h to -4: it starts at (-4, k). Drag k to -2: it starts at (-4, -2).
4. Hide line 2. Type the choices on new lines: `y=sqrt(x-4)-2`, `y=sqrt(x+4)-2`, `y=sqrt(x+2)-4`, `y=sqrt(x+4)+2`.
5. Click the left end of each curve to see its starting point. Only `y=sqrt(x+4)-2` starts at (-4, -2).

## Practice prompt
To get the graph of y = g(x), the graph of y = |x| is moved right 5 units and up 1 unit. What is the value of g(0)? (Enter your answer.)
Answer: 6. g(x) = |x - 5| + 1, so g(0) = |0 - 5| + 1 = 5 + 1 = 6.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
