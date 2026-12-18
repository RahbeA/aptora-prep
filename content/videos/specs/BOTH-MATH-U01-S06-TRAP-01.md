---
video_id: BOTH-MATH-U01-S06-TRAP-01
title: Trap: Absolute value is not just parentheses
type: TRAP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U01
skill_ids: [BOTH-MATH-U01-S06, ACT-MATH-U01-S01]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can evaluate expressions with absolute value bars correctly by working out the inside, then making the result nonnegative before doing anything else.

## Concepts
Absolute value bars group like parentheses: work out the inside first.
Then they do one more thing: turn the result into its distance from zero, which is never negative.
Only after each absolute value is a nonnegative number do you combine it with the rest of the expression.
A minus sign outside the bars still applies after the absolute value is taken.

## Prerequisites
BOTH-MATH-U01-S06 (video BOTH-MATH-U01-S06-EXP-01).

## Outline
- 0:00 The question on screen; pause to pick
- 0:12 Ace substitutes, treats the bars as parentheses, gets -13 - (-3) = -10, picks B
- 0:30 Reveal: |-13| is 13 and |-3| is 3, so the value is 13 - 3 = 10
- 0:55 Why A and D are wrong
- 1:15 The fix in one sentence
- 1:40 Recap and practice prompt

## Script notes
- Substitute x = -3: |3(-3) - 4| - |-3|.
- The inside of the first bars: 3(-3) - 4 = -9 - 4 = -13. Parentheses would stop here. Absolute value goes one step further: |-13| = 13, because -13 is 13 units from zero.
- The second bars: |-3| = 3.
- Now combine: 13 - 3 = 10.
- Treating the bars as parentheses gives -13 - (-3) = -13 + 3 = -10: the right size with the wrong sign, which is exactly why it is tempting.
- The minus sign between the two absolute values is outside both sets of bars, so it still subtracts: the answer is 13 minus 3, not 13 plus 3.
- The fix: inside first, then make it positive (or zero), and only then combine.

## Worked examples
### Worked example 1 (test level)
On screen:
If x = -3, what is the value of |3x - 4| - |x| ?
A) -16
B) -10
C) 10
D) 16

Steps:
1. Substitute: |3(-3) - 4| - |-3|.
2. Inside the first bars: -9 - 4 = -13. Take the absolute value: 13.
3. Second bars: |-3| = 3.
4. Combine: 13 - 3 = 10.

Answer: C) 10

Why the wrong choices are wrong:
- A) Takes no absolute values and also drops the second negative: -13 - 3 = -16.
- B) Ace's choice: treats the bars as parentheses, -13 - (-3) = -10.
- D) Takes both absolute values but then adds them: 13 + 3 = 16. The minus sign outside the bars still subtracts.

## Traps to call out
- `absolute_value_error` at 0:12 and 0:30: treating |3x - 4| and |x| as ordinary parentheses.
- `sign_error` at 0:55: choice D turns the subtraction outside the bars into addition.

## Visuals
- 0:00 Question card with choices; pick timer ring.
- 0:12 Ace swaps the bars for parentheses with a quick shape-morph, writes "-13 - (-3) = -10", and picks B.
- 0:30 The bars glow. "-13" walks along a number line from -15 to 15 and lands at a distance label "13." Same for "-3" turning into "3." Then "13 - 3 = 10" with a single small confetti puff. Ace looks at the number line, then at his parentheses, and scratches his head.
- 0:55 One-line reason under A and D.
- 1:15 Rule card: "Bars: inside first, then make it nonnegative, then combine."
- 1:40 Recap card: "Parentheses group. Absolute value groups AND makes it a distance."

## Desmos segment
None

## Practice prompt
If a = 4 and b = -9, what is the value of |a + b| - |b| ?
A) -14
B) 4
C) 14
D) -4

Answer: D) -4. |4 + (-9)| = |-5| = 5 and |-9| = 9, so the value is 5 - 9 = -4. The result can be negative because the subtraction is outside the bars. B treats the bars as parentheses: -5 - (-9) = 4. C adds the absolute values. A takes no absolute values and drops the second negative: -5 - 9.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
