---
video_id: ACT-MATH-U00-S04-EXP-01
title: Picking numbers
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U00
skill_ids: [ACT-MATH-U00-S04]
target_minutes: 4
priority: 1
visual_style: clean-white
---

## Goal
The student can answer a question whose choices contain variables by choosing simple numbers for the variables, finding the target value, and testing every choice.

## Concepts
- Picking numbers: replace each variable with a simple number you choose.
- It fits when the choices are expressions with variables, or the question says "which must be true".
- Work out the target: the value the question is asking for, using your numbers.
- Test every choice with the same numbers; keep only those that match the target.
- Avoid 0 and 1 (they make many expressions equal), and 100 is handy for percents.
- If two choices match, pick new numbers and test only those two.

## Prerequisites
None. Overview: ACT-MATH-U00-STRAT-01.

## Outline
- 0:00 Hook: worked example 2 on screen. "Up 10%, down 10%. Back where you started?"
- 0:20 What picking numbers is and when it fits.
- 0:50 Worked example 1: an expression question with x and y.
- 1:50 Which numbers to pick and which to avoid.
- 2:10 Worked example 2: percent up then down, with p = 100.
- 3:20 Ace's trap: choosing p, "back to the start".
- 3:40 Recap and practice prompt.

## Script notes
- Picking numbers means replacing the variables with numbers you choose, so an algebra question becomes an arithmetic question.
- Step 1: choose numbers that follow every rule in the question (if x is 3 more than y, then x must be 3 more than y).
- Step 2: find the target, the value the question asks for, with your numbers. Circle it.
- Step 3: put the same numbers into every choice. A choice is right only if it equals the target.
- Test all four choices. If two choices both match, that is a coincidence of your numbers; pick new numbers and test just those two.
- Good numbers are small and different from each other, like 2, 3, 5. Avoid 0 and 1, because x, x^2 and 1/x can all look the same. For percent questions, 100 is the easiest starting amount.
- Plugging in the answers (last lesson) is for number choices; picking numbers is for variable choices.

## Worked examples
### Worked example 1 (easy)
On screen: If x is 3 more than y, what is the value of 2x - 2y?
A. 3
B. 5
C. 6
D. 2y + 6
- Pick y = 2. Then x = 5.
- Target: 2(5) - 2(2) = 10 - 4 = 6.
- Test the choices: A is 3, B is 5, C is 6, D is 2(2) + 6 = 10. Only C matches.
- Algebra check: 2x - 2y = 2(x - y) = 2(3) = 6.
- Answer: C (6).
- A: 3 is x - y, one step short of 2(x - y). B: 5 is the value of x we picked, not the target. D: 2y + 6 is the expression for 2x, not 2x - 2y.

### Worked example 2 (test level)
On screen: The price of a shirt is p dollars. The price is increased by 10%, and then the new price is decreased by 10%. Which of the following expressions gives the final price, in dollars?
A. 0.9p
B. 0.99p
C. p
D. 1.01p
- Pick p = 100.
- Up 10%: 100 + 10 = 110.
- Down 10% of the new price: 10% of 110 is 11, so 110 - 11 = 99. Target: 99.
- Test with p = 100: A 90, B 99, C 100, D 101. Only B matches.
- Algebra check: p x 1.1 x 0.9 = 0.99p.
- Answer: B (0.99p).
- A: 0.9p is a single 10% decrease. C: p assumes the two changes cancel, but the decrease is 10% of a larger amount. D: 1.01p gets the direction of the leftover change backward.

## Traps to call out
- `combined_percents` at 3:20: Ace picks C in worked example 2, assuming up 10% and down 10% cancel out.
- `partial_step` at 0:50: choice A in worked example 1 stops at x - y = 3 instead of doubling it.

## Visuals
- 0:00 Clean white board with worked example 2. A price tag reading "p" bounces up an arrow labeled "+10%" and down an arrow labeled "-10%".
- 0:50 Worked example 1 card. A small sticky note reads "y = 2, x = 5". Target "6" circled. A table: "Choice | value with y = 2 | match?" with A 3 no, B 5 no, C 6 yes, D 10 no.
- 1:50 Callout list: "Good picks: 2, 3, 5, and 100 for percents. Avoid 0 and 1."
- 2:10 Worked example 2 card. Price tag goes 100, then 110, then 99. Target "99" circled. Table: A 90, B 99, C 100, D 101.
- 3:20 Ace points at C and nods, then watches the tag land on 99 instead of 100 and scratches his head.
- 3:40 Recap card: "Pick. Find the target. Test all four." Then the practice prompt card.

## Desmos segment
None.

## Practice prompt
If n is a positive integer, which of the following is always divisible by 2?
A. n + 1
B. 2n + 1
C. n(n + 1)
D. n^2 + n + 1
Answer: C. Pick n = 1: A 2, B 3, C 2, D 3. A and C both work, so pick n = 2: A 3, C 6. Only C works both times. It always works because n and n + 1 are consecutive integers, so one of them is even. A fails when n is even. B is always odd. D is n(n + 1) + 1, always odd.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
