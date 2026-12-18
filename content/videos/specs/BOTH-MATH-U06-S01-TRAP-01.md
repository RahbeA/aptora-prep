---
video_id: BOTH-MATH-U06-S01-TRAP-01
title: Trap: Plugging in a negative
type: TRAP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U06
skill_ids: [BOTH-MATH-U06-S01, BOTH-MATH-U03-S01]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student substitutes a negative input with parentheses every time, so that squaring and multiplying keep the right sign, whether evaluating a function or substituting into an equation in a system.

## Concepts
- Substitute means replace a variable with a value. A negative value goes in parentheses: x becomes (-3), not -3.
- (-3)^2 = 9, because the whole number -3 is squared. -3^2 = -9, because only 3 is squared and the negative sign is applied after.
- A minus sign in front of a term times a negative input gives a positive product: -5(-3) = +15.
- The same habit protects substitution in a system of equations (BOTH-MATH-U03-S01).

## Prerequisites
BOTH-MATH-U06-S01-EXP-01. Course prerequisite: BOTH-MATH-U01-S01.

## Outline
- 0:00 The question on screen. Ace picks fast. Viewer pause: "Pick your answer."
- 0:15 Reveal Ace's choice B and his work: 2(-3^2) = -18.
- 0:30 Why it is wrong: the square applies to 3 only without parentheses.
- 0:50 The fix: parentheses first, then square, then multiply. Full solve to 36.
- 1:20 Why each other choice is wrong.
- 1:40 The same habit in a system: substituting y = -2 into 3x - 4y.
- 1:50 Recap rule and practice prompt.

## Script notes
- Hook line: "Ace is fast. Ace is also about to lose a point."
- Explain: an exponent attaches only to the thing directly in front of it. Write (-3) so the exponent grabs the negative sign too.
- Steps: f(-3) = 2(-3)^2 - 5(-3) + 3 = 2(9) + 15 + 3 = 18 + 15 + 3 = 36.
- Second danger: -5x with x = -3 is -5 times -3, which is +15. Students who keep the minus get 18 - 15 + 3 = 6.
- System tie-in (10 seconds): if y = -2, then 3x - 4y becomes 3x - 4(-2) = 3x + 8. Same parentheses habit.
- Fix in one sentence: "Every negative input goes in parentheses before you touch an exponent or a sign."

## Worked examples
### The trap item
On screen: If f(x) = 2x^2 - 5x + 3, what is the value of f(-3)?
A. -36
B. 0
C. 6
D. 36
- Step 1: Replace each x with (-3): f(-3) = 2(-3)^2 - 5(-3) + 3.
- Step 2: Square first: (-3)^2 = 9, so 2(9) = 18.
- Step 3: -5(-3) = +15.
- Step 4: 18 + 15 + 3 = 36.
- Answer: D (36).
- A: -36 is the correct total with the sign flipped, from treating every term as negative: -(18 + 15 + 3).
- B: 0 is Ace's trap. Writing 2(-3^2) = 2(-9) = -18 gives -18 + 15 + 3 = 0.
- C: 6 squares correctly but keeps the minus on the middle term: 18 - 15 + 3 = 6.

## Traps to call out
- `substitution_error` at 0:15: Ace computes -3^2 as -9 and lands on 0.
- `sign_error` at 1:20: choice C keeps -15 instead of +15.

## Visuals
- 0:00 Blueprint grid. Problem card with all four choices. A small timer ring counts 5 seconds for the viewer pause.
- 0:15 Ace taps B confidently. His scratch work appears in red: "2(-3^2) = 2(-9) = -18", "-18 + 15 + 3 = 0".
- 0:30 Side by side callout: "-3^2 = -9" (red) vs "(-3)^2 = 9" (green). An arrow shows the exponent reaching only the 3 on the left.
- 0:50 Green work line by line: "2(9) - 5(-3) + 3", "= 18 + 15 + 3", "= 36". Choice D lights up. Ace's eyes widen, he crosses out his red work.
- 1:20 One-line red labels: A "flipped every sign", B "no parentheses", C "kept the minus".
- 1:40 Small card: "y = -2: 3x - 4(-2) = 3x + 8".
- 1:50 Recap card: "Negative in? Parentheses first." Then the practice prompt card. Ace gives one thumbs up.

## Desmos segment
None

## Practice prompt
If g(x) = x^2 + 4x, what is the value of g(-5)?
A. -45
B. -5
C. 5
D. 45
Answer: C (5). g(-5) = (-5)^2 + 4(-5) = 25 - 20 = 5. A comes from -5^2 = -25, so -25 - 20 = -45. B comes from -25 + 20. D comes from 25 + 20, dropping the negative on 4(-5).

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
