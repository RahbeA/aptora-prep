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
To put a whole sum on top, wrap it in parentheses before the slash.
A caret starts an exponent; the right arrow brings the cursor back down.
Define a function once as f(x)=..., then type f(a number) on a new line to read its value.
Before you trust a number, compare the typeset line with the printed one.

## Prerequisites
None. BOTH-MATH-U00-STRAT-01 gives the big picture of when to use Desmos.

## Outline
- 0:00 Hook: worked example 1 on screen; Ace types x+14/4 and gets 9.5, which is a choice
- 0:20 Why it happened: the slash only grabbed the 14
- 0:45 Concept: three keys cause most typing slips (slash, caret, right arrow)
- 1:10 Worked example 1 (easy): fix the line with parentheses, read p(6) = 5
- 1:50 Concept: define once, evaluate on a new line; Desmos keeps a negative input's sign
- 2:15 Worked example 2 (test level): k(-2) with an exponent and a negative input
- 3:30 Recap: type it, then look at it; practice prompt

## Script notes
- Typeset line: the neat math Desmos draws as you type. It is the proof of what Desmos understood. If the line on screen does not look like the line in the question, the number at the right is for a different problem.
- Fraction key: typing / turns what came just before it into the numerator and moves the cursor into the denominator. "Just before it" means one term: in x+14/4, only the 14 goes on top. Typing (x+14)/4 puts the whole group on top.
- Leaving a denominator or an exponent: press the right arrow. Anything typed before you press it stays down in the denominator or up in the exponent.
- Function notation: f(x)=... on line 1 defines the rule. Typing f(-2) on line 2 plugs in -2 with its sign, so Desmos never makes the hand mistake of reading -2^4 as -(2^4).
- By hand, a negative input always goes in parentheses: (-2)^4 = 16, but -2^4 = -16.
- On the SAT, Desmos is built into Bluebook for the whole Math section. On the ACT it is built in for online testers; paper testers bring a permitted calculator.

## Worked examples
### Worked example 1 (easy)
On screen:
The function p is defined by p(x) = (x + 14)/4. What is the value of p(6)?
A) 9.5
B) 5
C) 20
D) 15.5

Steps:
1. Line 1: type p(x)=(x+14)/4. The typeset line shows x + 14 all above the fraction bar.
2. Line 2: type p(6). Desmos shows = 5.
3. By hand: (6 + 14)/4 = 20/4 = 5.

Answer: B) 5.

Why the wrong choices are wrong:
- A) 9.5: what the line x+14/4 gives. Only the 14 is divided by 4: 6 + 3.5 = 9.5.
- C) 20: the numerator 6 + 14, never divided by 4.
- D) 15.5: what x/4 then right arrow then +14 gives. Only the x is on top: 6/4 + 14 = 1.5 + 14 = 15.5.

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
- In words (no code), at 0:00 and 1:10: a mistyped fraction gives a confident wrong number. Choice A in worked example 1 is the value of the mistyped line x+14/4, and choice D is the value of x/4+14.

## Visuals
- Blueprint grid background with a Desmos expression list panel on the left half of the screen.
- 0:00 Question card for worked example 1. Ace (official rig) types x+14/4, sees 9.5, finds 9.5 among the choices and nods, nonverbal.
- 0:20 Zoom on the typeset line: a small fraction 14 over 4 sits after "x +". Callout: "The slash grabbed only the 14."
- 0:45 Key card with three keys: "/  starts a fraction", "^  starts an exponent", "right arrow  leaves it".
- 1:10 Side by side typeset lines: x + 14/4 (red, = 9.5) and (x + 14)/4 (green, = 5). Ace erases his 9.5.
- 1:50 Line 1 k(x) = x^4/8 - 3x, line 2 k(-2) = 8. A highlight shows the -2 dropping into the x slot inside parentheses.
- 2:15 By-hand panel: "(-2)^4 = 16" in green next to "-2^4 = -16" in red.
- 3:30 Recap card: "Type it. Look at it. Then trust it." Ace gives one thumbs up (the only celebration). Practice prompt card.

## Desmos segment
1. Line 1: `p(x)=(x+14)/4`. Students see one fraction with x + 14 on top.
2. Line 2: `p(6)`. The value 5 appears at the right of the line.
3. Line 3 (for contrast): `x+14/4` evaluated by typing `6+14/4`. Students see 9.5.
4. Line 4: `k(x)=x^4`, right arrow, `/8`, right arrow, `-3x`. Students see x^4 over 8, then -3x outside the fraction.
5. Line 5: `k(-2)`. The value 8 appears at the right.

## Practice prompt
The function g is defined by g(x) = (2x - 1)/3 + x^2. What is the value of g(-4)?
A) -19
B) 13
C) 7
D) -9/19

Answer: B) 13. Type g(x)=(2x-1)/3, right arrow, +x^2, then g(-4) on a new line. By hand: (2(-4) - 1)/3 = -9/3 = -3, and (-4)^2 = 16, so -3 + 16 = 13. A) -19 squares without parentheses: -3 - 16. C) 7 forgets to divide by 3: -9 + 16. D) -9/19 never leaves the denominator, so x^2 ends up under the fraction bar: -9/(3 + 16).

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
