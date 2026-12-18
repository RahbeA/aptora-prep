---
video_id: BOTH-MATH-U01-S03-TRAP-01
title: Trap: Flip the sign when you divide by a negative
type: TRAP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U01
skill_ids: [BOTH-MATH-U01-S03]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student reverses the inequality sign every time both sides are multiplied or divided by a negative number, including a negative fraction.

## Concepts
Multiplying or dividing both sides of an inequality by a negative number reverses the sign.
Multiplying by a negative fraction counts too: it is still multiplying by a negative.
Adding or subtracting, even negative numbers, never flips the sign.
Test one number from your answer in the original inequality to catch a missed flip.

## Prerequisites
BOTH-MATH-U01-S03-EXP-01.

## Outline
- 0:00 The question on screen; viewer gets a few seconds to pick
- 0:12 Ace solves, multiplies by -3/2, keeps the sign, and picks A
- 0:25 Reveal: test x = 0 from Ace's answer; it fails
- 0:45 Why the sign flips: multiplying by a negative mirrors the number line
- 1:05 The correct solve, x < -9, and the other choices
- 1:35 Fix in one sentence, and practice prompt

## Script notes
- Subtracting 4 from both sides gives -(2x)/3 > 6. Subtracting never flips the sign, even though 4 is being taken away.
- To get x alone, multiply both sides by -3/2, the reciprocal of -2/3. That is multiplying by a negative, so > becomes <: x < 6(-3/2) = -9.
- Why: on a number line, multiplying by a negative mirrors every point across 0. Whatever was on the right ends up on the left, so the order reverses.
- Quick check habit: pick an easy number from your answer and plug it into the original. Ace's answer x > -9 includes 0. With x = 0, the left side is 4, and 4 > 10 is false. So his answer is wrong.
- The correct answer x < -9 passes: x = -12 gives 4 - (-24)/3 = 4 + 8 = 12, and 12 > 10. The endpoint -9 gives exactly 10, and 10 > 10 is false, so -9 is not included.
- The fix in one sentence: whenever you multiply or divide both sides by a negative, flip the sign in that same step.

## Worked examples
### Worked example 1 (test level)
On screen:
4 - (2x)/3 > 10
Which of the following describes all solutions to the inequality above?
A) x > -9
B) x < -9
C) x > -4
D) x < 9

Steps:
1. Subtract 4 from both sides: -(2x)/3 > 6.
2. Multiply both sides by -3/2 and reverse the sign: x < 6 times (-3/2) = -9.
3. So x < -9.
4. Check x = -12: 4 - (-24)/3 = 4 + 8 = 12, and 12 > 10 is true. Check x = 0: 4 > 10 is false.

Answer: B) x < -9.

Why the wrong choices are wrong:
- A) x > -9: correct number, but the sign was not flipped when multiplying by -3/2.
- C) x > -4: multiplies 6 by -2/3 instead of by -3/2, and also forgets to flip.
- D) x < 9: flips the sign but loses the negative on the 9.

## Traps to call out
- `inequality_flip` at 0:12 and 0:45: Ace multiplies by -3/2 and keeps the > sign (choice A).
- `wrong_operation` at 1:05: multiplying by -2/3 instead of its reciprocal -3/2 (choice C).
- `sign_error` at 1:05: dropping the negative on the 9 (choice D).

## Visuals
- 0:00 Question card with choices A to D and a 5 second countdown ring.
- 0:12 Ace writes "times -3/2" on both sides, copies the > sign straight down, and taps A.
- 0:25 Test panel: "Try x = 0 (it is in Ace's answer)": 4 - 0 = 4, "4 > 10?" with a red X. Ace looks at the X and taps his chin.
- 0:45 Number line from -12 to 12 with dots at 2 and 6. A "times -1" mirror animation sends them to -2 and -6; the label "2 < 6" turns into "-2 > -6".
- 1:05 Correct solve in three lines, the sign drawn in orange with a curved flip arrow. Number line from -15 to 5: open circle at -9, arrow left. Check panel for x = -12 with a green check.
- 1:35 Fix card: "Times or divide by a negative: flip, same step."

## Desmos segment
None.

## Practice prompt
Which of the following is the solution to the inequality -3(x - 2) >= 15?
A) x <= -7
B) x >= -3
C) x >= 3
D) x <= -3

Answer: D) x <= -3. Distribute: -3x + 6 >= 15. Subtract 6: -3x >= 9. Divide by -3 and flip: x <= -3. Check x = -4: -3(-6) = 18, and 18 >= 15 is true. B forgets to flip. A distributes -3 times -2 as -6: -3x - 6 >= 15 gives x <= -7. C forgets the flip and the negative.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
