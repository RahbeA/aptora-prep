---
video_id: BOTH-MATH-U00-STRAT-01
title: The Desmos playbook: when and how to use it
type: STRAT
test: BOTH
section: MATH
unit_id: BOTH-MATH-U00
skill_ids: [BOTH-MATH-U00-S01, BOTH-MATH-U00-S02, BOTH-MATH-U00-S03, BOTH-MATH-U00-S04, BOTH-MATH-U00-S05, BOTH-MATH-U00-S06, BOTH-MATH-U00-S07, BOTH-MATH-U00-S08, BOTH-MATH-U00-S09, BOTH-MATH-U00-S10, BOTH-MATH-U00-S11]
target_minutes: 12
priority: 1
visual_style: clean-white
---

## Goal
The student knows where Desmos is available on each test, can name the eleven playbook techniques and the question types each one handles, and can decide in a few seconds whether to graph a question or solve it by hand.

## Concepts
Where Desmos lives: built into Bluebook for the whole SAT Math section (graphing and scientific modes); built into the online ACT for the Math section only; paper ACT testers bring an approved handheld.
Typing correctly comes first: fractions and exponents need the right arrow to exit, and you always look at what Desmos typeset.
Graph both sides to solve one-variable equations; read the x-coordinate of every crossing.
Systems: type both equations as printed and click the crossing.
Click a graph for gray dots at zeros, intercepts, maximums, minimums and intersections; click a dot for its coordinates.
Tables plus the tilde (~) give regressions: y_1 ~ m x_1 + b, y_1 ~ a x_1^2 + b x_1 + c, y_1 ~ a b^{x_1}.
A new letter becomes a slider, for "what value of k" and solution-count questions.
Inequalities shade; dashed boundaries are not included, solid ones are.
Circles graph in any form; overlay the standard form to confirm center and radius.
Equivalent expressions have identical graphs; graph the original and the choices.
Typing f(a), or a table with a column f(x_1), gives exact values.
By hand wins for short linear equations, "value of an expression" structure questions, and answers with letters in them.

## Prerequisites
None. This video introduces the unit; the technique videos BOTH-MATH-U00-S01-DESMOS-01 to BOTH-MATH-U00-S11-DESMOS-01 go deeper.

## Outline
- 0:00 Hook: Demonstration item 1 on screen (a cubic equals a line, how many real solutions). Ace starts factoring and stalls; the answer appears in Desmos in a few keystrokes
- 0:40 Where Desmos is on each test: SAT in Bluebook for the whole Math section; ACT online, Math only; ACT paper, approved handheld (no CAS calculators)
- 1:40 Technique 1, typing: the slash and caret need the right arrow; look before you trust
- 2:30 Technique 2, graph both sides; technique 3, systems by intersections
- 3:30 Technique 4, zeros, vertex, max and min; which coordinate the question wants
- 4:15 Technique 5, regressions from tables with ~
- 5:00 Technique 6, sliders for k
- 5:40 Technique 7, inequalities and shading; technique 8, circles
- 6:30 Technique 9, checking answer choices by graphing; technique 10, reading points and tables
- 7:20 Demonstration item 1 solved in full: 3 crossings, plus a sign-change check
- 8:20 Technique 11 and demonstration item 2: by hand is faster (2x - y from 4x - 2y = 10)
- 9:10 Demonstration item 3: which expression is equivalent, checked by overlay
- 10:10 The decision rule: graph or write, as a three-question flowchart
- 11:00 Pacing: on the ACT, 45 questions in 50 minutes is about 67 seconds each; a graph that is not working after a few tries means switch methods or flag it
- 11:30 Recap and practice prompt

## Script notes
- Desmos is a free graphing calculator. On the digital SAT it is built into Bluebook, the testing app, for the entire Math section, with a graphing mode and a scientific mode; students may also bring an approved calculator. On the ACT, Desmos is built into the online test platform for the Math section only. Paper ACT testers bring their own permitted calculator; calculators with computer algebra system (CAS) features, such as the TI-89 or TI-Nspire CAS, are not allowed, and calculators are used on the Math section only.
- Because the SAT gives Desmos to everyone for the whole Math section, these techniques pay off most there. On the ACT they pay off for online testers; paper testers use the same ideas with a handheld's graph, table and intersect features.
- Points of interest: when you click a graph, Desmos shows gray dots at intercepts, maximums, minimums and intersections with other graphs. Clicking a dot shows its coordinates as decimals.
- A regression is the best-fitting equation of a form you choose; the tilde (~) tells Desmos to fit instead of graph.
- A slider is a letter whose value you can drag; Desmos offers an "add slider" button whenever you type a letter it does not know yet.
- Equivalent expressions are equal for every x, so their graphs are identical. One matching plug-in is not proof.
- The decision rule. Ask three questions. (1) Does it finish in about two lines of algebra? Write it. (2) Is the answer a number that a graph, a table or a typed value would show? Graph it. (3) Are there letters, or exact radicals or fractions, in the choices? Lean toward algebra, or graph each choice.
- Pacing on the ACT: 50 minutes for 45 questions is about 67 seconds per question. Do not state SAT module timing in this video.

## Worked examples
### Demonstration item 1 (Desmos wins)
On screen:
How many real solutions does the equation x^3 - 4x = x + 1 have?
A) 0
B) 1
C) 2
D) 3

Desmos: graph y = x^3 - 4x and y = x + 1. Click either graph: three gray intersection dots, one between x = -3 and x = -2, one between x = -2 and x = 0, one between x = 0 and x = 3.
Answer: D) 3.
Check: rewrite as g(x) = x^3 - 5x - 1 = 0. g(-3) = -13, g(-2) = 1, g(0) = -1, g(3) = 11. The sign changes three times, so there are at least three real solutions, and a cubic has at most three.
Wrong choices: A) assumes no crossing because none are at whole numbers. B) and C) come from a window too small to show every crossing (zoom out before counting).

### Demonstration item 2 (by hand wins)
On screen:
If 4x - 2y = 10, what is the value of 2x - y?
A) 2.5
B) 5
C) 10
D) 20

By hand: 2x - y is half of 4x - 2y, so 2x - y = 10/2 = 5.
Answer: B) 5.
Why not Desmos: the equation is a whole line of solutions, so there is no single point to click.
Wrong choices: A) halves twice. C) copies the 10 without dividing. D) doubles instead of halving.

### Demonstration item 3 (check the choices by graphing)
On screen:
Which of the following is equivalent to (x + 5)(x - 1) - 2x?
A) x^2 + 2x - 5
B) x^2 + 4x - 7
C) x^2 + 2x + 5
D) x^2 - 2x - 5

Desmos: graph y = (x + 5)(x - 1) - 2x, then each choice. Only A lies exactly on the original.
By hand: (x + 5)(x - 1) = x^2 + 4x - 5; subtract 2x: x^2 + 2x - 5.
Answer: A) x^2 + 2x - 5.
Wrong choices: B) subtracts 2 from the constant instead of 2x from the x term. C) flips the sign of -5. D) subtracts 6x instead of 2x (or flips the sign of 4x first).

## Traps to call out
- `wrong_quantity` at 3:30: reading the x-coordinate when the question asks for a y-value (or the reverse).
- `partial_check` at 6:30: one matching plug-in in an equivalence question is not proof.
- `extraneous_root` at 2:30: graphing both sides shows only real solutions that work; algebra after squaring can add ones that do not.
- `sign_error` at 9:10: choice C of demonstration item 3.

## Visuals
- 0:00 Demonstration item 1 card. Ace writes x^3 - 5x - 1 = 0, tries a few whole numbers, scratches his head. Cut to a Desmos panel: y = x^3 - 4x and y = x + 1, window x from -4 to 4, y from -8 to 8, three gray dots.
- 0:40 Two cards side by side: "SAT: Desmos in Bluebook, whole Math section, graphing + scientific modes, approved handheld allowed too" and "ACT: online, Desmos built in, Math only. Paper: your own approved calculator, no CAS."
- 1:40 to 6:30 One tile per technique (eleven tiles fill a 4 by 3 grid as they are introduced). Each tile shows the line typed and a thumbnail of what appears:
  - S01: f(x)=1/2 [right arrow] x^2 with the cursor highlighted.
  - S02: y = left side and y = right side, crossing dot, "read x".
  - S03: two lines typed in standard form, crossing dot.
  - S04: parabola with gray dots at zeros, y-intercept and vertex.
  - S05: table x_1, y_1 and the line y_1 ~ m x_1 + b with m, b and r^2 shown.
  - S06: kx + 6y = 5 with a slider for k.
  - S07: y > 2x - 3 with a dashed boundary and shading.
  - S08: circle with an exact overlay in a second color.
  - S09: original and four choices; one choice hides under the original.
  - S10: f(5) = 17 on an expression line and a table with header f(x_1).
  - S11: a pencil icon, "two lines? write it".
- 7:20 Sign-change table for g(x) = x^3 - 5x - 1 at x = -3, -2, 0, 3 with values -13, 1, -1, 11 and plus/minus markers.
- 8:20 Desmos panel showing 4x - 2y = 10 as a full line; pencil side shows 10/2 = 5. Ace looks at the line, shrugs, and picks up a pencil.
- 9:10 Overlay: original thick; choice A disappears under it; B, C, D separate.
- 10:10 Flowchart with three diamonds (two lines of algebra? / a number a graph shows? / letters or exact forms in choices?) leading to "Write it" or "Graph it".
- 11:00 Pacing card: "ACT Math: 50 min / 45 questions = about 67 s each." The only celebration: Ace gives one fist pump when the flowchart completes.
- 11:30 Recap card listing the eleven techniques in one line each.

## Desmos segment
1. Demonstration item 1: type `y=x^3` right arrow `-4x`, then `y=x+1`. Click either graph: three gray intersection dots (decimal coordinates; the count is what matters).
2. Demonstration item 3: type `y=(x+5)(x-1)-2x`, then `y=x^2` right arrow `+2x-5`, `y=x^2` right arrow `+4x-7`, `y=x^2` right arrow `+2x+5`, `y=x^2` right arrow `-2x-5`. Toggle each choice with its colored circle; only the first choice disappears into the original.
3. Demonstration item 2 (comparison only): type `4x-2y=10`. One line appears with endless solution points, so there is nothing single to click.
4. Tour tiles use the exact lines from the eleven technique videos (see BOTH-MATH-U00-S01-DESMOS-01 through BOTH-MATH-U00-S11-DESMOS-01).

## Practice prompt
How many real solutions does the equation 2^x = x + 2 have?
A) 0
B) 1
C) 2
D) 3

Answer: C) 2. Graph y = 2^x and y = x + 2: they cross at (2, 4) and once more at a negative x (about x = -1.69). By hand: x = 2 works (4 = 4). At x = -1, 2^x = 0.5 is less than x + 2 = 1, and at x = -2, 2^x = 0.25 is greater than x + 2 = 0, so there is another crossing between -2 and -1. An exponential curve that bends upward can meet a line at most twice, so there are exactly 2. A) and B) miss the negative crossing (B finds only x = 2). D) is impossible for a line and an upward-bending curve.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
