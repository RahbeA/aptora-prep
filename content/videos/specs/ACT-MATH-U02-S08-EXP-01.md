---
video_id: ACT-MATH-U02-S08-EXP-01
title: Rational functions and asymptotes
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S08]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can factor a rational function, tell its holes from its vertical asymptotes, and find its horizontal asymptote by comparing the degrees of the top and bottom.

## Concepts
- A rational function is a fraction with a polynomial on top and a polynomial on the bottom.
- Factor the top and the bottom first, then cancel any factor they share.
- A canceled factor makes a hole: the graph skips one point there.
- A factor left on the bottom after canceling makes a vertical asymptote: the graph shoots up or down beside that x.
- Horizontal asymptote, by comparing degrees: top degree smaller gives y = 0; same degree gives y = (top leading coefficient) / (bottom leading coefficient); top degree bigger gives no horizontal asymptote.
- The domain leaves out every x that makes the original bottom 0, holes included.

## Prerequisites
BOTH-MATH-U04-S03 (factoring quadratics). Video: BOTH-MATH-U04-S03-EXP-01.

## Outline
- 0:00 Hook: a graph with a gap and a graph that shoots off to infinity, side by side. "Both have a zero on the bottom. Why do they look so different?"
- 0:20 What a rational function is, and where it breaks.
- 0:50 Vertical asymptotes and the horizontal asymptote rule.
- 1:40 Worked example 1 (easy): read both asymptotes off a simple function.
- 2:30 Factor first: holes versus vertical asymptotes.
- 3:00 Worked example 2 (test level): a function with a hole and an asymptote.
- 4:10 On the ACT.
- 4:30 Recap and practice prompt.

## Script notes
- A rational function is one polynomial divided by another, such as (4x - 1) / (2x + 6). It is undefined wherever the bottom is 0.
- A vertical asymptote is a vertical line x = a that the graph runs alongside, heading up or down without end. It happens where the bottom is 0 but the top is not.
- A horizontal asymptote is a horizontal line y = b that the graph levels off toward far to the left and far to the right. Find it by comparing the highest powers. If the bottom's power is bigger, the fraction shrinks toward 0, so y = 0. If they are the same, the leading terms win, so y is the ratio of the leading coefficients. If the top's power is bigger, there is no horizontal asymptote.
- Factor before you decide. If the same factor appears on the top and the bottom, it cancels. The function still is not defined there, but nothing blows up: the graph is the simplified function with one point missing. That missing point is a hole. Find its y-value by plugging the x into the simplified function.
- Only factors left on the bottom after canceling make vertical asymptotes.
- The x where the top is 0 (and the bottom is not) is an x-intercept, not an asymptote.
- On the ACT: 4 choices per Math question, and a calculator is allowed on Math. Online testers can graph the function in the built-in Desmos to see the asymptotes, but a hole is easy to miss on a graph, so factor to find it.

## Worked examples
### Worked example 1 (easy)
On screen: Which of the following gives the vertical asymptote and the horizontal asymptote of the graph of f(x) = (4x - 1) / (2x + 6)?
A. x = 3 and y = 2
B. x = -3 and y = 0
C. x = 1/4 and y = 2
D. x = -3 and y = 2
- Bottom: 2x + 6 = 2(x + 3), which is 0 at x = -3. The top, 4x - 1, has no factor of x + 3, so nothing cancels.
- Vertical asymptote: x = -3.
- Degrees: 1 on top, 1 on the bottom, the same. Horizontal asymptote: y = 4 / 2 = 2.
- Check far out: f(1000) = 3999 / 2006, about 1.99, close to 2.
- Answer: D (x = -3 and y = 2).
- A: x = 3 flips the sign when solving 2x + 6 = 0. B: y = 0 is the rule for a smaller top degree, but the degrees are equal. C: x = 1/4 is where the top is 0, the x-intercept.

### Worked example 2 (test level)
On screen: Which of the following describes the graph of f(x) = (x^2 - 7x - 8) / (x^2 - 9x + 8)?
A. A hole at x = 8 and a vertical asymptote at x = 1
B. Vertical asymptotes at x = 8 and x = 1
C. A hole at x = 1 and a vertical asymptote at x = 8
D. A vertical asymptote at x = -1 and a hole at x = 8
- Factor the top: -8 and 1 multiply to -8 and add to -7, so the top is (x - 8)(x + 1).
- Factor the bottom: -8 and -1 multiply to 8 and add to -9, so the bottom is (x - 8)(x - 1).
- Cancel x - 8: f(x) = (x + 1) / (x - 1), for x not equal to 8.
- Canceled factor x - 8: a hole at x = 8. Its y-value: (8 + 1) / (8 - 1) = 9/7, so the hole is at (8, 9/7).
- Left on the bottom: x - 1, so a vertical asymptote at x = 1.
- Answer: A (a hole at x = 8 and a vertical asymptote at x = 1).
- B: sets the original bottom equal to 0 and stops, without factoring the top. C: swaps which factor canceled. D: x = -1 makes the top 0, so it is the x-intercept, not an asymptote.

## Traps to call out
- `hole_vs_asymptote` at 2:30 and 3:00: choice B in worked example 2 calls the canceled factor x - 8 an asymptote.
- `horizontal_asymptote_rule` at 1:40: choice B in worked example 1 uses y = 0 when the degrees are equal.
- `wrong_feature` at 1:40 and 3:00: choice C in worked example 1 and choice D in worked example 2 give the x-intercept instead of an asymptote.
- `sign_error` at 1:40: choice A in worked example 1 solves 2x + 6 = 0 as x = 3.

## Visuals
- 0:00 Blueprint grid background. Left panel: a line drawn with one open circle on it. Right panel: a curve with two branches split by a dashed vertical line. Ace looks from one to the other and shrugs.
- 0:20 Text card: "rational function = polynomial / polynomial" and "undefined where the bottom is 0".
- 0:50 Graph of f(x) = (4x - 1) / (2x + 6), window x from -12 to 8, y from -8 to 12. Dashed vertical line x = -3 and dashed horizontal line y = 2, labeled. Degree rule card: "top smaller: y = 0 | same: ratio of leading coefficients | top bigger: none".
- 1:40 Worked example 1 card. "2x + 6 = 0, x = -3" and "4 / 2 = 2". D highlighted. Red labels on A, B, C.
- 2:30 Factor card: "(x - 8)(x + 1) / ((x - 8)(x - 1))" with the matching x - 8 factors crossed out in orange. Labels: "canceled: hole" and "left on the bottom: asymptote".
- 3:00 Worked example 2 card. Graph of the simplified function (x + 1) / (x - 1), window x from -6 to 12, y from -6 to 8, with a dashed line at x = 1, a dashed line at y = 1, and an open circle at (8, 9/7). A highlighted. Ace taps the open circle, then the dashed line, and nods.
- 4:10 Card: "On the ACT: 4 choices; calculator allowed on Math".
- 4:30 Recap card: "Factor first. Canceled: hole. Left on the bottom: vertical asymptote. Compare degrees for the horizontal one." Then the practice prompt card.

## Desmos segment
- Optional check for online ACT testers. Type `y=(4x-1)/(2x+6)`: the graph splits at x = -3 and levels off near y = 2.
- Type `y=(x^2-7x-8)/(x^2-9x+8)`: the graph splits at x = 1, but at x = 8 it looks unbroken. The hole is a single missing point, so the graph does not show it clearly; factoring finds it.

## Practice prompt
What is the horizontal asymptote of the graph of g(x) = (5x^2 + 1) / (x^3 - 2x)?
A. y = 5
B. y = 0
C. y = -1/2
D. There is no horizontal asymptote.
Answer: B (y = 0). The top has degree 2 and the bottom has degree 3. The bottom grows faster, so g(x) shrinks toward 0 far to the left and right. A uses the top's leading coefficient alone, as if the degrees matched. C divides the 1 on top by the -2 on the bottom, numbers that do not decide the asymptote. D is the rule for a top degree bigger than the bottom's.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
