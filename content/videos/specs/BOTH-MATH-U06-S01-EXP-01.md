---
video_id: BOTH-MATH-U06-S01-EXP-01
title: Function notation and evaluating functions
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U06
skill_ids: [BOTH-MATH-U06-S01]
target_minutes: 5
priority: 1
visual_style: blueprint-lab
---

## Goal
The student can read function notation and evaluate a function at any input, including negative inputs, without substitution errors.

## Concepts
- A function is a rule that turns each input into exactly one output.
- f(x) is read "f of x": the output of the function f when the input is x. It does not mean f times x.
- To evaluate f(4), replace every x in the rule with 4, then simplify.
- Put the input in parentheses every time you substitute, especially a negative input.
- Order of operations still applies: exponents before multiplication, multiplication before addition and subtraction.
- f(a) = b means the input a gives the output b; on a graph, that is the point (a, b).

## Prerequisites
BOTH-MATH-U01-S01 (solving linear equations in one variable), soft prerequisite.

## Outline
- 0:00 Hook: the trap question. On screen: "f(x) = x^2 - 3x. Ace's card: f(-2) = 2. Is he right?" (No, it is 10.)
- 0:30 What a function is: input, rule, output. Reading f(x) aloud.
- 1:10 Evaluating: swap every x for the input, in parentheses.
- 1:40 Worked example 1: f(x) = 4x - 9, find f(4).
- 2:30 Worked example 2: g(x) = x^2 - 4x + 1, find g(-3).
- 3:40 Back to the hook: why parentheses fix it. f(a) = b as a point on a graph.
- 4:10 On the ACT / On the SAT.
- 4:30 Recap and practice prompt.

## Script notes
- A function is a rule that takes an input and gives exactly one output. We name functions with letters like f, g or h.
- f(x) is read "f of x". The parentheses hold the input. f(x) is the output for input x; it is not f multiplied by x.
- To evaluate means to find the output for a given input. To find f(4), go to the rule and replace every x with (4). Then simplify using order of operations.
- Parentheses are the habit that prevents the most common mistake. For f(x) = x^2 - 3x, f(-2) = (-2)^2 - 3(-2) = 4 + 6 = 10. Without parentheses, students type or write -2^2, which means -(2^2) = -4, and get -4 + 6 = 2.
- Every x gets replaced, not just the first one.
- f(a) = b says "input a, output b". On the graph of y = f(x), that is the point (a, b). So f(4) = 7 means the graph passes through (4, 7).
- On the ACT: multiple choice with 4 choices (A to D). Online testers can use the built-in Desmos; paper testers use their own permitted calculator.
- On the SAT: the same skill may be multiple choice or a student-produced response, where you enter the number yourself with no choices to check against. Desmos is available for the whole Math section in Bluebook.

## Worked examples
### Worked example 1 (easy)
On screen: If f(x) = 4x - 9, what is the value of f(4)?
A. 7
B. 16
C. 25
D. 35
- Replace x with (4): f(4) = 4(4) - 9.
- Multiply: 16 - 9.
- Subtract: 7.
- Answer: A (7).
- B: 16 is 4(4), one step short (the - 9 was dropped). C: 25 is 16 + 9, a sign slip. D: 35 reads 4x as the digits "4" and "4" side by side, 44 - 9, instead of 4 times 4.

### Worked example 2 (test level)
On screen: The function g is defined by g(x) = x^2 - 4x + 1. What is the value of g(-3)?
A. -20
B. -2
C. 4
D. 22
- Replace every x with (-3): g(-3) = (-3)^2 - 4(-3) + 1.
- Exponent first: (-3)^2 = 9.
- Multiply: -4(-3) = 12.
- Add: 9 + 12 + 1 = 22.
- Answer: D (22).
- A: -20 comes from -9 - 12 + 1, with both signs wrong. B: -2 is 9 - 12 + 1, treating -4(-3) as -12. C: 4 is -9 + 12 + 1, writing -3^2 as -9 because the parentheses were left off.

## Traps to call out
- `substitution_error` at 0:00 and again at 3:40: Ace computes f(-2) for f(x) = x^2 - 3x as -4 + 6 = 2 because he squared without parentheses.
- `sign_error` at 2:30: choice B in worked example 2 loses the negative when multiplying -4 by -3.

## Visuals
- 0:00 Blueprint grid background. Text: "f(x) = x^2 - 3x" and "f(-2) = ?". Ace writes 2 on the board and crosses his arms, satisfied.
- 0:30 A function machine diagram: an input chute labeled "x", a box labeled "rule: 4x - 9", an output chute labeled "f(x)". The number 4 drops in; 7 comes out.
- 1:10 Callout: "Replace every x with ( input )". The rule x^2 - 3x with each x turning into an empty pair of parentheses.
- 1:40 Worked example 1 card with each step appearing under it.
- 2:30 Worked example 2 card. Each x in x^2 - 4x + 1 is highlighted, then replaced by (-3) in a different color.
- 3:40 Side by side: "-2^2 = -4" in red and "(-2)^2 = 4" in green. Ace looks at the red one, then the green one, and erases his 2. Then a small graph of y = 4x - 9 (x from -1 to 6, y from -14 to 16) with the point (4, 7) marked and labeled "f(4) = 7".
- 4:10 Two-column card: "On the ACT: 4 choices, Desmos online or your own calculator on paper" | "On the SAT: multiple choice or enter your own answer; Desmos in Bluebook for all of Math".
- 4:30 Recap card: "f(x) = output for input x. Swap every x for (input). Parentheses on negatives." Then the practice prompt card.

## Desmos segment
- Type `g(x)=x^2-4x+1`. Desmos graphs the parabola.
- On a new line type `g(-3)`. Desmos shows = 22 on that line.
- Point out that Desmos handles the parentheses for you when you type g(-3), but on paper or in your head you must write them.

## Practice prompt
If p(x) = 5 - 2x, what is the value of p(-6)?
A. -18
B. -7
C. 7
D. 17
Answer: D (17). p(-6) = 5 - 2(-6) = 5 + 12 = 17. A works left to right without order of operations: (5 - 2)(-6) = -18. B treats -2(-6) as -12: 5 - 12 = -7. C reverses the subtraction: 12 - 5 = 7.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
