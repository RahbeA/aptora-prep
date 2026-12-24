---
video_id: BOTH-MATH-U00-S01-EXP-01
title: Typing equations and functions correctly
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U00
skill_ids: [BOTH-MATH-U00-S01]
target_minutes: 4
priority: 4
visual_style: blueprint-lab
---

## Goal
The student can type fractions, exponents and functions into Desmos so the typeset line matches the test, and can evaluate a function at a negative input without a sign slip.

## Concepts
Desmos computes exactly what you type, not what you meant.
A slash starts a fraction and puts the cursor in the denominator; the right arrow leaves it.
Everything typed after the slash stays in the denominator until you press the right arrow.
A caret starts an exponent; the right arrow brings the cursor back down.
Define a function once as f(x)=..., then type f(a number) on a new line to read its value.
Before you trust a number, compare the typeset line with the printed one.

## Prerequisites
None. BOTH-MATH-U00-STRAT-01 gives the big picture of when to use Desmos.

## Outline
- 0:00 Hook: worked example 1 on screen; Ace types 30/x+1-x with no arrow and gets 30, which is a choice
- 0:20 Why it happened: the -x went into the denominator
- 0:45 Concept: three keys cause most typing slips (slash, caret, right arrow)
- 1:10 Worked example 1 (easy): fix the line with the right arrow, read r(4) = 2
- 1:50 Concept: define once, evaluate on a new line; Desmos keeps a negative input's sign
- 2:15 Worked example 2 (test level): k(-2) with an exponent and a negative input
- 3:30 Recap: type it, then look at it; practice prompt

## Script notes
- Typeset line: the neat math Desmos draws as you type. It is the proof of what Desmos understood. If the line on screen does not look like the line in the question, the number at the right is for a different problem.
- Fraction key: typing / turns what came just before it into the numerator and moves the cursor into the denominator. Everything you type next goes into the denominator. In 30/x+1-x typed with no arrow, the denominator is x + 1 - x, which is just 1, so the whole line is the number 30.
- Leaving a denominator or an exponent: press the right arrow. Anything typed before you press it stays down in the denominator or up in the exponent.
- Function notation: f(x)=... on line 1 defines the rule. Typing f(-2) on line 2 plugs in -2 with its sign, so Desmos never makes the hand mistake of reading -2^4 as -(2^4).
- By hand, a negative input always goes in parentheses: (-2)^4 = 16, but -2^4 = -16.
- On the SAT, Desmos is built into Bluebook for the whole Math section. On the ACT it is built in for online testers; paper testers bring a permitted calculator.

## Worked examples
### Worked example 1 (easy)
On screen:
The function r is defined by r(x) = 30/(x + 1) - x. What is the value of r(4)?
A) 30
B) 2
C) 6
D) 4.5

Steps:
1. Line 1: type r(x)=30/, then x+1, then press the right arrow to leave the denominator, then type -x.
2. Check the typeset line: x + 1 alone under the fraction bar, and -x outside it.
3. Line 2: type r(4). Desmos shows = 2.
4. By hand: 30/(4 + 1) - 4 = 6 - 4 = 2.

Answer: B) 2.

Why the wrong choices are wrong:
- A) 30: what the line gives with no right arrow. The -x lands in the denominator, so the bottom is x + 1 - x = 1 and the value is 30 for every x.
- C) 6: 30/(4 + 1), forgetting the -x term.
- D) 4.5: what 30/x, right arrow, +1-x gives. Only the x is in the denominator: 30/4 + 1 - 4 = 7.5 - 3 = 4.5.

### Worked example 2 (test level)
On screen:
The function k is defined by k(x) = (x^4)/8 - 3x. What is the value of k(-2)?
A) 8
B) 4
C) -4
D) -8

Steps:
1. Line 1: type k(x)=x^4, press the right arrow to come down from the exponent, then type /8, press the right arrow to leave the denominator, then type -3x.
2. Check the typeset line: x to the fourth over 8, then minus 3x, with the -3x outside the fraction.
3. Line 2: type k(-2). Desmos shows = 8.
4. By hand, with parentheses: (-2)^4 = 16, so 16/8 = 2. Then -3(-2) = 6. Total 2 + 6 = 8.

Answer: A) 8.

Why the wrong choices are wrong:
- B) 4: by hand without parentheses, -2^4 becomes -16, so -16/8 = -2, and -2 + 6 = 4.
- C) -4: gets 2 for the first term but treats -3(-2) as -6: 2 - 6 = -4.
- D) -8: makes both slips: -2 - 6 = -8.

## Traps to call out
- `substitution_error` at 2:15: choice B in worked example 2 substitutes -2 without parentheses, so -2^4 becomes -16; choice D adds a second sign slip on -3(-2). (This code is mapped to other skills in traps.csv; its meaning fits exactly.)
- In words (no code), at 0:00 and 1:10: a mistyped fraction gives a confident wrong number. Choice A in worked example 1 is the value of the line typed with no right arrow, and choice D is the value of 30/x + 1 - x.

## Visuals
- Blueprint grid background with a Desmos expression list panel on the left half of the screen.
- 0:00 Question card for worked example 1. Ace (official rig) types 30/x+1-x with no arrow, sees 30, finds 30 among the choices and nods, nonverbal.
- 0:20 Zoom on the typeset line: 30 over a long denominator x + 1 - x. Callout: "The -x fell into the denominator."
- 0:45 Key card with three keys: "/  starts a fraction", "^  starts an exponent", "right arrow  leaves it".
- 1:10 Side by side typeset lines: 30/(x + 1 - x) (red, = 30) and 30/(x + 1) - x (green, r(4) = 2). Ace erases his 30.
- 1:50 Line 1 k(x) = x^4/8 - 3x, line 2 k(-2) = 8. A highlight shows the -2 dropping into the x slot inside parentheses.
- 2:15 By-hand panel: "(-2)^4 = 16" in green next to "-2^4 = -16" in red.
- 3:30 Recap card: "Type it. Look at it. Then trust it." Ace gives one thumbs up (the only celebration). Practice prompt card.

## Desmos segment
1. Line 1: `r(x)=30/x+1`, right arrow, `-x`. Students see x + 1 under the fraction bar and -x outside it.
2. Line 2: `r(4)`. The value 2 appears at the right of the line.
3. Line 3 (for contrast): `30/4+1-4` with no arrow. Students see the whole 4 + 1 - 4 in the denominator and the value 30.
4. Line 4: `k(x)=x^4`, right arrow, `/8`, right arrow, `-3x`. Students see x^4 over 8, then -3x outside the fraction.
5. Line 5: `k(-2)`. The value 8 appears at the right.

## Practice prompt
The function q is defined by q(x) = 2^x + 5x. What is the value of q(4)?
A) 28
B) 36
C) 16,777,216
D) 21

Answer: B) 36. Type q(x)=2^x, press the right arrow to come down from the exponent, then +5x. On a new line, q(4) shows 36. By hand: 2^4 = 16 and 5(4) = 20, so 16 + 20 = 36. A) 28 reads 2^x as 2 times x: 8 + 20. C) 16,777,216 never leaves the exponent, so Desmos computes 2^(x + 5x) = 2^24. D) 21 drops the x after the 5: 16 + 5.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
