---
video_id: BOTH-MATH-U01-S04-EXP-01
title: Writing linear equations and inequalities from words
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U01
skill_ids: [BOTH-MATH-U01-S04]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can turn a word situation into a linear equation or inequality by naming the variable, finding the starting amount and the rate, and choosing the right symbol for phrases like "at most."

## Concepts
Name the variable first, in words: "m = number of months."
A linear situation has a starting amount (a one-time value) and a rate (an amount per unit).
Total = starting amount + rate times the variable; a decrease uses minus.
Units check: every term in an equation must have the same units.
"Is," "equals," "totals" give an equals sign; "at most," "no more than" give <=; "at least," "no fewer than" give >=.
Test the model with one easy number before trusting it.

## Prerequisites
BOTH-MATH-U01-S01 (video BOTH-MATH-U01-S01-EXP-01).

## Outline
- 0:00 Hook: the gym question on screen; Ace picks A, C = 40m + 25
- 0:20 Step 1: name the variable in words
- 0:40 Step 2: starting amount vs rate; the rate multiplies the variable
- 1:15 Worked example 1 solved; units check and a one-month test
- 1:50 Phrase to symbol table: equals, at most, at least, more than, less than
- 2:40 Worked example 2: the printer budget inequality
- 3:40 Solving it shows c <= 7.08, so 7 cartridges at most (rounding is its own trap video)
- 4:05 Decreasing situations: start minus rate times time
- 4:30 Recap and practice prompt

## Script notes
- A variable is a letter that stands for an unknown number. Write what it counts in words before writing any equation; most setup mistakes come from a vague variable.
- The starting amount (also called the fixed amount or constant) happens once, no matter what the variable is. The rate happens again for each unit, so it multiplies the variable. In "a $40 sign-up fee plus $25 per month," the word "per" marks the rate: 25 goes with m.
- Units check: 25 dollars per month times m months gives dollars, and 40 dollars is dollars, so C = 25m + 40 adds dollars to dollars. In 40m + 25, the 40 would be "dollars per month," which the story never says.
- One-number test: after 1 month the gym costs 40 + 25 = 65 dollars. 25(1) + 40 = 65 matches; 40(1) + 25 = 65 also matches, so test a second number: after 2 months the cost is 40 + 50 = 90. 25(2) + 40 = 90, but 40(2) + 25 = 105. Testing two values catches swapped numbers.
- An inequality uses <, >, <= or >=. "At most" and "no more than" mean the amount can equal the limit or be under it: <=. "At least" and "no fewer than" mean equal or over: >=. "More than" and "less than" are strict: > and <.
- A budget is a ceiling. "Without spending more than $180" means total cost <= 180.
- Solving 95 + 12c <= 180 gives 12c <= 85, so c <= 85/12, about 7.08. Since c counts cartridges, the most she can buy is 7. Mention this only briefly and point to the rounding trap video BOTH-MATH-U01-S04-TRAP-01.

## Worked examples
### Worked example 1 (easy)
On screen:
A gym charges a one-time sign-up fee of $40 plus $25 per month. Which equation gives the total cost C, in dollars, of a membership for m months?
A) C = 40m + 25
B) C = 65m
C) C = 25m + 40
D) C = 25m - 40

Steps:
1. Variable: m = number of months.
2. Starting amount: 40 dollars, once. Rate: 25 dollars per month, so 25m.
3. Total: C = 25m + 40.
4. Test m = 2: 40 + 25 + 25 = 90, and 25(2) + 40 = 90.

Answer: C) C = 25m + 40

Why the wrong choices are wrong:
- A) Swaps the roles: it charges $40 every month. For m = 2 it gives 105, not 90.
- B) Charges the sign-up fee every month. For m = 2 it gives 130.
- D) Subtracts the fee instead of adding it. For m = 2 it gives 10.

### Worked example 2 (test level)
On screen:
Priya has $180 to spend. She buys one printer for $95 and some ink cartridges that cost $12 each. Ignoring tax, which inequality represents the number of cartridges, c, she can buy without spending more than $180?
A) 95 + 12c <= 180
B) 95 + 12c >= 180
C) 12 + 95c <= 180
D) 12c <= 180

Steps:
1. Variable: c = number of cartridges.
2. Total spent: 95 once, plus 12 per cartridge: 95 + 12c.
3. "Without spending more than $180" means the total is at most 180: 95 + 12c <= 180.
4. Test c = 7: 95 + 84 = 179, which is allowed, and 179 <= 180 is true. Test c = 8: 95 + 96 = 191, too much, and 191 <= 180 is false. The inequality sorts both correctly.

Answer: A) 95 + 12c <= 180

Why the wrong choices are wrong:
- B) The sign is reversed: it says she must spend at least $180, so c = 7 (spending $179) would fail.
- C) Swaps the fixed cost and the rate, as if each cartridge cost $95.
- D) Leaves out the printer, so it allows up to 15 cartridges, which would cost $275 with the printer.

## Traps to call out
- `wrong_operation` at 1:15: choice D in example 1 subtracts the fee instead of adding it.
- `wrong_inequality` at 2:40: choice B in example 2 turns a spending limit into "at least."
- `rounded_wrong_way` at 3:40: rounding c <= 7.08 to the nearest whole number would be fine here, but only by luck; the full lesson is in BOTH-MATH-U01-S04-TRAP-01.

## Visuals
- 0:00 Question card for example 1. Ace grabs "40" first because it appears first, writes C = 40m + 25, and picks A.
- 0:20 Sticky-note label: "m = number of months."
- 0:40 The sentence with "$40 sign-up fee" boxed in blue (once) and "$25 per month" boxed in orange (repeats), with an arrow from the orange box to m.
- 1:15 Units strip: "(25 dollars/month)(m months) + 40 dollars = dollars." Two-month test table: months 0, 1, 2 with costs 40, 65, 90. Ace sees 105 from his equation, winces, and switches to C.
- 1:50 Phrase table, two columns:
  | Phrase | Symbol |
  |---|---|
  | is, equals, totals | = |
  | at most, no more than, maximum | <= |
  | at least, no fewer than, minimum | >= |
  | more than | > |
  | less than, fewer than | < |
- 2:40 Example 2 card. "$180" circled with the label "ceiling."
- 3:40 Number line from 0 to 10 with a closed dot at 85/12 (about 7.08) and shading to the left; whole numbers 0 to 7 highlighted.
- 4:05 Draining-tank sketch: start at the top, arrow down labeled "minus rate times time."
- 4:30 Recap card: "Name it. Start + rate times variable. Match the phrase to the symbol. Test two numbers."

## Desmos segment
None

## Practice prompt
A tank holds 500 liters of water. It is drained at a constant rate of 15 liters per minute. Which equation gives the volume V, in liters, left in the tank t minutes after draining starts?
A) V = 15t - 500
B) V = 500 + 15t
C) V = 500t - 15
D) V = 500 - 15t

Answer: D) V = 500 - 15t. The tank starts at 500 and loses 15 each minute, so subtract 15t. Test t = 10: 500 - 150 = 350 liters. A gives -350 at t = 10. B makes the tank fill up. C treats 500 as a rate per minute.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
