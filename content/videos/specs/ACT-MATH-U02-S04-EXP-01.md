---
video_id: ACT-MATH-U02-S04-EXP-01
title: Logarithms and solving exponential equations
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U02
skill_ids: [ACT-MATH-U02-S04]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can read a logarithm as an exponent, use the product, quotient and power rules, solve a log equation by rewriting it as an exponent and checking, and solve an exponential equation by matching bases or taking logs.

## Concepts
- A log is an exponent: log_b(y) = x means b^x = y. log with no base written means base 10.
- Product rule: log(a) + log(b) = log(ab). Adding logs multiplies the insides.
- Quotient rule: log(a) - log(b) = log(a/b). Subtracting logs divides the insides.
- Power rule: log(a^n) = n log(a). A power inside comes out front.
- To solve a log equation: combine into one log, rewrite as an exponent, solve, then check that every log's inside is positive.
- To solve an exponential equation: write both sides with the same base and set the exponents equal; if no common base exists, take the log of both sides and bring the exponents down.

## Prerequisites
BOTH-MATH-U04-S04 (exponent rules), video BOTH-MATH-U04-S04-EXP-01. BOTH-MATH-U06-S02 (exponential growth and decay), soft prerequisite.

## Outline
- 0:00 Hook: worked example 1 on screen. Ace adds the insides and picks log(52).
- 0:20 A log is an exponent: log_2(8) = 3 because 2^3 = 8.
- 0:50 The three rules, each tied to an exponent rule.
- 1:30 Worked example 1 (easy): log(50) + log(2).
- 2:15 Rewrite a log equation as an exponent, solve, check the inside.
- 2:40 Exponential equations: match bases, or take logs.
- 3:00 Worked example 2 (test level): 25^(x + 1) = 125^(x - 2).
- 4:15 On the ACT.
- 4:30 Recap and practice prompt.

## Script notes
- A logarithm answers the question "what power?" log_2(8) asks: 2 to what power is 8? The answer is 3, because 2^3 = 8. So log_b(y) = x and b^x = y say the same thing.
- When no base is written, the base is 10: log(100) = 2 because 10^2 = 100.
- The rules come from exponent rules. Multiplying powers adds exponents, so adding logs multiplies the insides: log(a) + log(b) = log(ab). Dividing powers subtracts exponents, so log(a) - log(b) = log(a/b). And log(a^n) = n log(a). The rules only combine logs with the same base.
- There is no rule for log(a + b). It does not split into log(a) + log(b).
- Solving a log equation: get one log on one side, rewrite it as an exponent, and solve. For example, log_5(x) = 2 means x = 5^2 = 25. Then check: you can only take the log of a positive number, so throw out any answer that makes a log's inside 0 or negative.
- Solving an exponential equation: if both sides are powers of the same base, rewrite them that way. Then the exponents must be equal. 25 = 5^2 and 125 = 5^3, so 25^(x + 1) = 5^(2(x + 1)), and every term in the exponent gets multiplied. A power of a power multiplies exponents; it never adds them.
- If no common base works, take the log of both sides. For 5^x = 20: x log(5) = log(20), so x = log(20)/log(5), about 1.86.
- On the ACT: 4 answer choices, and a calculator is allowed on Math (Desmos is built in for online testers; paper testers bring a permitted calculator). Don't count on a formula sheet (check act.org for your test), so know these rules cold.

## Worked examples
### Worked example 1 (easy)
On screen: Which of the following is equal to log(50) + log(2)?
A. log(52)
B. 100
C. log(25)
D. 2
- Same base (10), and the logs are added, so multiply the insides: log(50) + log(2) = log(50 x 2) = log(100).
- log(100) asks: 10 to what power is 100? 10^2 = 100, so log(100) = 2.
- Answer: D (2).
- A: adds the insides, 50 + 2. Adding logs multiplies the insides. B: 100 is the inside, not the log. The question wants the exponent. C: divides 50 by 2, which is the rule for subtracting logs.

### Worked example 2 (test level)
On screen: Solve 25^(x + 1) = 125^(x - 2) for x.
A. 3
B. -4
C. 8
D. There is no solution.
- Write both bases as powers of 5: 25 = 5^2 and 125 = 5^3.
- Left side: (5^2)^(x + 1) = 5^(2x + 2). Right side: (5^3)^(x - 2) = 5^(3x - 6).
- Same base, so the exponents are equal: 2x + 2 = 3x - 6.
- Solve: x = 8.
- Check: 25^9 = 5^18 and 125^6 = 5^18.
- Answer: C (8).
- A: multiplies only the x by the new exponent: 2x + 1 = 3x - 2 gives 3. B: writes 3(x - 2) as 3x + 6, so 2x + 2 = 3x + 6 gives -4. D: adds the exponents instead of multiplying them, writing 5^(x + 3) = 5^(x + 1). Then x + 3 = x + 1 has no solution, but that comes from the bad rewrite; the real equation is solved by 8.

## Traps to call out
- `log_rule` at 0:00 and 1:30: choices A and C in worked example 1 combine the insides with the wrong operation.
- `log_definition` at 1:30: choice B in worked example 1 gives the inside instead of the exponent.
- `distribution_error` at 3:00: choice A in worked example 2 multiplies only part of the exponent.
- `sign_error` at 3:00: choice B in worked example 2.
- `exponent_rule` at 3:00: choice D in worked example 2 adds exponents where they should be multiplied.

## Visuals
- 0:00 Blueprint grid background. Worked example 1 card. Ace writes "log(50 + 2)" and picks A, nonverbal.
- 0:20 Two-way card: "log_2(8) = 3" with arrows to "2^3 = 8". The base 2 in both is the same color, the 3 in both is another color.
- 0:50 Three rule cards, each beside its exponent twin: "log(ab) = log a + log b" next to "10^m x 10^n = 10^(m+n)"; "log(a/b) = log a - log b" next to "10^m / 10^n = 10^(m-n)"; "log(a^n) = n log a". A red stamped card: "log(a + b): no rule".
- 1:30 Worked example 1 steps: "log(50 x 2) = log(100) = 2". Choice D highlighted. Ace crosses out his "50 + 2".
- 2:15 Example line: "log_5(x) = 2 means x = 5^2 = 25", then a sign: "inside must be > 0".
- 2:40 Two paths: "same base? set exponents equal" and "no common base? take logs: 5^x = 20, x = log 20 / log 5, about 1.86".
- 3:00 Worked example 2 card, then "5^(2x + 2) = 5^(3x - 6)" with the exponents boxed and an equals sign between the boxes. Check line: "25^9 = 5^18 = 125^6".
- 4:15 Card: "On the ACT: 4 choices. Calculator allowed on Math: Desmos built in online; paper testers bring a permitted calculator."
- 4:30 Recap card: "Log = exponent. Add logs, multiply insides. Rewrite, solve, check. Match bases or take logs." Practice prompt card.

## Desmos segment
None. (The skill's Desmos video, ACT-MATH-U02-S04-DESMOS-01, solves these by graphing both sides.)

## Practice prompt
If log_4(x) = 3/2, what is the value of x?

Answer: 8. Rewrite as an exponent: x = 4^(3/2). The square root of 4 is 2, and 2^3 = 8. Check: 4^(3/2) = (4^(1/2))^3 = 8. Answering 6 multiplies 4 by 3/2, treating the log like a product.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
