---
video_id: BOTH-MATH-U06-S04-EXP-01
title: Polynomial and simple rational functions: zeros and graphs
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U06
skill_ids: [BOTH-MATH-U06-S04]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can find the zeros of a factored polynomial, connect them to x-intercepts, tell when the graph touches instead of crosses, and find the zero and vertical asymptote of a simple rational function.

## Concepts
- A zero of f is an input x where f(x) = 0. On the graph, each real zero is an x-intercept.
- Zero product property: if (x - 9)(x + 1) = 0, then x - 9 = 0 or x + 1 = 0. So x = 9 or x = -1.
- A factor (x - c) gives the zero x = c. The sign flips: (x + 1) gives -1.
- Multiplicity: a factor that appears twice, like (x - 1)^2, gives a zero where the graph touches the x-axis and turns back. A factor that appears once gives a crossing.
- Rational function: a fraction of polynomials, like r(x) = (x + 4)/(x - 1). Its zeros come from the numerator; a vertical asymptote comes from a value that makes the denominator 0 (and not the numerator). The graph never reaches the asymptote.

## Prerequisites
Course prerequisite: BOTH-MATH-U05-S01 (solving quadratics by factoring).

## Outline
- 0:00 Hook: a cubic graph with three intercepts and the question "where do these come from?" Ace guesses with a dart.
- 0:20 Zeros, x-intercepts and the zero product property.
- 1:00 Worked example 1 (easy): zeros of (x - 7)(x + 4).
- 1:40 Multiplicity: cross vs touch.
- 2:30 Rational functions: numerator zero, denominator asymptote.
- 3:00 Worked example 2 (test level): zero and asymptote of (x + 4)/(x - 1).
- 4:20 On the ACT / On the SAT.
- 4:35 Recap and practice prompt.

## Script notes
- Ask "what input makes this factor zero?" for each factor. Say it out loud for (x + 4): "negative 4 makes it zero."
- Cross vs touch: in y = (x + 2)(x - 1)^2, near x = 1 the squared factor never goes negative, so the graph bounces off the axis at x = 1 and crosses at x = -2.
- For r(x) = (x + 4)/(x - 1): the fraction is 0 when the top is 0 and the bottom is not, so x = -4. When x = 1 the bottom is 0, division by zero, so r is undefined there and the graph shoots up or down near x = 1.
- On the ACT: 4 choices, and graph choices are common. On the SAT: zeros may be asked as a student-produced response; Desmos is available for the whole Math section.

## Worked examples
### Worked example 1 (easy)
On screen: What are the zeros of the function f(x) = (x - 7)(x + 4)?
A. -7 and 4
B. 7 and -4
C. 7 and 4
D. -7 and -4
- Set f(x) = 0: (x - 7)(x + 4) = 0.
- x - 7 = 0 gives x = 7. x + 4 = 0 gives x = -4.
- Answer: B (7 and -4).
- A: both signs flipped, reading the numbers in the factors directly. C: flips only the -4. D: flips only the 7.

### Worked example 2 (test level)
On screen: The function r is defined by r(x) = (x + 4)/(x - 1). Which of the following gives the zero of r and the vertical asymptote of the graph of r?
A. Zero: x = 1; vertical asymptote: x = -4
B. Zero: x = 4; vertical asymptote: x = -1
C. Zero: x = -4; vertical asymptote: x = -1
D. Zero: x = -4; vertical asymptote: x = 1
- Zero: numerator x + 4 = 0, so x = -4. Check the denominator there: -4 - 1 = -5, not 0, so r(-4) = 0.
- Asymptote: denominator x - 1 = 0, so x = 1. The numerator there is 5, not 0, so x = 1 is a vertical asymptote.
- Answer: D.
- A: swaps the roles of numerator and denominator. B: flips both signs. C: correct zero, sign flipped on the asymptote.

## Traps to call out
- `sign_error` at 1:00: choice A in worked example 1 reads the numbers in the factors without flipping the sign.
- `wrong_feature` at 3:00: choice A in worked example 2 swaps the zero and the asymptote.

## Visuals
- 0:00 Blueprint grid. Graph of y = (x + 2)(x - 1)^2, x from -4 to 3, y from -6 to 8, intercepts unlabeled. Ace throws a dart that lands near x = 0.
- 0:20 Callout: "zero = input where f(x) = 0 = x-intercept".
- 1:00 WE1 card. Each factor gets a bubble: "(x - 7): 7", "(x + 4): -4".
- 1:40 The hook graph again with intercepts labeled (-2, 0) "crosses" and (1, 0) "touches". The (x - 1)^2 factor glows.
- 2:30 Graph of y = (x + 4)/(x - 1), x from -10 to 10, y from -10 to 10, with a dashed vertical line x = 1 and the point (-4, 0). Also a dashed horizontal line y = 1 labeled "the graph levels off here (not needed today)".
- 3:00 WE2 card; numerator circled in green "zero", denominator circled in orange "asymptote". Choice D highlights.
- 4:00 Red labels on A, B, C. Ace pulls his dart out and places it on (-4, 0).
- 4:35 Recap: "Factor zero: flip the sign. Twice: touch. Top zero: x-intercept. Bottom zero: asymptote." Practice card.

## Desmos segment
- Type `r(x)=(x+4)/(x-1)`. The graph appears with a break at x = 1.
- Tap the x-intercept: (-4, 0).

## Practice prompt
The graph of h(x) = x(x - 5)^2 meets the x-axis at two points. At which value of x does the graph touch the x-axis without crossing it?
A. 5
B. -5
C. 0
D. 10
Answer: A (5). The factor (x - 5) appears twice, so the graph touches and turns at x = 5. The factor x appears once, so the graph crosses at x = 0 (choice C). B flips the sign of 5. D is not a zero: h(10) = 10(5)^2 = 250.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
