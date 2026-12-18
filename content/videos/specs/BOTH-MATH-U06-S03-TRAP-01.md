---
video_id: BOTH-MATH-U06-S03-TRAP-01
title: Trap: Percent growth compounds
type: TRAP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U06
skill_ids: [BOTH-MATH-U06-S03, BOTH-MATH-U06-S02]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student recognizes that repeated percent growth multiplies by the same factor each period, so the gain each period grows, and does not add the first year's gain over and over.

## Concepts
- Compounded annually: interest is added once a year, and next year's interest is figured on the new, larger balance.
- 4% growth each year multiplies by 1.04 each year: value = start x (1.04)^years.
- Adding 4% of the original each year is simple (linear) growth, a different situation.

## Prerequisites
BOTH-MATH-U06-S02-EXP-01, BOTH-MATH-U06-S03-EXP-01.

## Outline
- 0:00 The question on screen. Viewer pause: "Pick your answer."
- 0:15 Ace picks A, $5,600.
- 0:30 Why it is wrong: year 2 and year 3 earn interest on interest.
- 0:55 The fix: 5,000(1.04)^3, with a year by year table.
- 1:25 Why each other choice is wrong.
- 1:45 Recap rule and practice prompt.

## Script notes
- Hook line: "Ace has done this one a hundred times. Has he, though?"
- Ace's work: 4% of 5,000 is 200; 200 x 3 = 600; 5,000 + 600 = 5,600. That treats the growth as linear.
- Year by year: 5,000 x 1.04 = 5,200. 5,200 x 1.04 = 5,408. 5,408 x 1.04 = 5,624.32.
- The extra $24.32 is interest earned on earlier interest.
- Fix in one sentence: "Percent growth multiplies every period, so raise the factor to the number of periods."

## Worked examples
### The trap item
On screen: Maya deposits $5,000 in an account that earns 4% interest compounded annually. She makes no other deposits or withdrawals. What is the value of the account after 3 years?
A. $5,600.00
B. $5,624.32
C. $5,200.00
D. $5,060.00
- Step 1: factor = 1 + 0.04 = 1.04.
- Step 2: 1.04^3 = 1.124864.
- Step 3: 5,000(1.124864) = 5,624.32.
- Answer: B ($5,624.32).
- A: simple growth, adding $200 three times.
- C: one year of growth only.
- D: adds 3 x 0.04 = 0.12 as if it were 0.012 (1.2%), a decimal slip: 5,000 + 60.

## Traps to call out
- `linear_vs_exponential` at 0:15: Ace adds the first year's $200 three times.

## Visuals
- 0:00 Blueprint grid. Problem card with all four choices; 5 second timer ring.
- 0:15 Ace taps A, and his scratch "200 x 3 = 600" appears in red.
- 0:30 Three bars growing: 5,000, then 5,200, then 5,408, then 5,624.32. Each new layer is slightly thicker than the last; the extra sliver on years 2 and 3 is highlighted "interest on interest".
- 0:55 Table: Year 0: 5,000.00 | Year 1: 5,200.00 | Year 2: 5,408.00 | Year 3: 5,624.32, each arrow "x 1.04". Then "5,000(1.04)^3 = 5,624.32". Choice B lights up.
- 1:25 Red labels: A "added the same $200", C "one year", D "decimal slip". Ace stares at the highlighted sliver, then moves his pick to B.
- 1:45 Recap card: "Percent each period? Multiply each period." Practice card.

## Desmos segment
None

## Practice prompt
The price of a bike is $80. The price increases by 10% each year for 2 years. What is the price, in dollars, after 2 years? (Student-produced response.)
Answer: 96.8 (96.80 is also accepted). 80(1.1)^2 = 80(1.21) = 96.80. Adding $8 twice would give 96, which ignores the growth on the first increase.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
