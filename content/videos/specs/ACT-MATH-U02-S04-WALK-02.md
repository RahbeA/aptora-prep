---
video_id: ACT-MATH-U02-S04-WALK-02
title: Logarithms and solving exponential equations: worked problem 2
type: WALK
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S04]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can solve an equation with a sum of two logs by combining them into one log, rewriting it as an exponent, solving the quadratic, and throwing out any answer that takes the log of a negative number or 0.

## Concepts
- Combine logs with the same base: log_b(m) + log_b(n) = log_b(mn).
- Rewrite log_b(y) = x as y = b^x.
- Solve the resulting equation; here it is a quadratic with two roots.
- Check each root in the original logs. A log's inside must be positive, so a root that makes any inside 0 or negative is thrown out.

## Prerequisites
ACT-MATH-U02-S04-EXP-01. BOTH-MATH-U05-S01 (solving quadratics by factoring).

## Outline
- 0:00 The question on screen, read once.
- 0:10 Step 1: combine into one log: log_5(x(x + 20)) = 3.
- 0:30 Step 2: rewrite as an exponent: x(x + 20) = 5^3 = 125.
- 0:50 Step 3: expand, set to 0 and factor: x^2 + 20x - 125 = 0, so (x + 25)(x - 5) = 0.
- 1:15 Step 4: check both roots. -25 makes log_5(-25): thrown out. 5 works.
- 1:40 Why each wrong choice is wrong.
- 2:30 On the ACT.
- 2:45 Recap and practice prompt.

## Script notes
- Both logs have base 5 and are added, so they combine into the log of a product: log_5(x) + log_5(x + 20) = log_5(x(x + 20)).
- A log is an exponent. log_5(stuff) = 3 means stuff = 5^3 = 125.
- Expand: x(x + 20) = x^2 + 20x. Set it equal to 125 and move the 125 over: x^2 + 20x - 125 = 0.
- Factor: two numbers that multiply to -125 and add to 20 are 25 and -5. So (x + 25)(x - 5) = 0, and x = -25 or x = 5.
- The check is not optional. Put x = -25 into the original: log_5(-25). There is no power of 5 that gives a negative number, so this log does not exist. -25 is an extraneous root: it came out of the algebra but does not satisfy the original equation.
- x = 5: log_5(5) + log_5(25) = 1 + 2 = 3. It works.
- On the ACT: 4 answer choices, and a calculator is allowed on Math (Desmos is built in for online testers; paper testers bring a permitted calculator). Graphing both sides shows only one crossing, at x = 5.

## Worked examples
### The problem
On screen: Which set lists every solution of log_5(x) + log_5(x + 20) = 3?
A. {-25, 5}
B. {105/2}
C. {-5, 25}
D. {5}
- Combine: log_5(x(x + 20)) = 3.
- Rewrite as an exponent: x(x + 20) = 125.
- Expand: x^2 + 20x = 125, so x^2 + 20x - 125 = 0.
- Factor: (x + 25)(x - 5) = 0, so x = -25 or x = 5.
- Check x = -25: log_5(-25) is undefined. Throw it out.
- Check x = 5: log_5(5) + log_5(25) = 1 + 2 = 3.
- Answer: D ({5}).
- A: keeps -25, which makes a log's inside negative. B: adds the insides instead of multiplying: log_5(2x + 20) = 3 gives 2x + 20 = 125 and x = 105/2. Check: log_5(52.5) + log_5(72.5) is about 5.12, not 3. C: factors with the signs flipped; x = -5 makes log_5(-5), and x = 25 gives log_5(25) + log_5(45), about 4.37.

## Traps to call out
- `extraneous_root` at 1:15 and 1:40: choice A keeps x = -25 without checking it.
- `log_rule` at 1:40: choice B turns a sum of logs into the log of a sum.
- `sign_error` at 1:40: choice C flips the signs when factoring.

## Visuals
- 0:00 Blueprint grid background. Problem card with all four choices.
- 0:10 The two logs slide together into one: "log_5(x(x + 20)) = 3". Tag: "add logs: multiply insides".
- 0:30 Rewrite arrow: "log_5(stuff) = 3" becomes "stuff = 5^3 = 125".
- 0:50 Expand and factor lines, ending in "x = -25 or x = 5".
- 1:15 Check table with two rows. Row -25: "log_5(-25): undefined" in red, a red X. Row 5: "log_5(5) + log_5(25) = 1 + 2 = 3", a green check. Ace tosses the -25 card into a bin, nonverbal.
- 1:40 Red labels: A "didn't check -25", B "log of a sum: no such rule", C "signs flipped".
- 2:30 Card: "On the ACT: 4 choices. Calculator allowed on Math."
- 2:45 Recap: "Combine. Rewrite as an exponent. Solve. Check every root." Practice prompt card.

## Desmos segment
None.

## Practice prompt
What value of x satisfies log_3(x + 6) - log_3(x - 2) = 2?

Answer: 3. Subtracting logs divides the insides: log_3((x + 6)/(x - 2)) = 2, so (x + 6)/(x - 2) = 3^2 = 9. Multiply: x + 6 = 9x - 18, so 24 = 8x and x = 3. Check: log_3(9) - log_3(1) = 2 - 0 = 2, and both insides are positive.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
