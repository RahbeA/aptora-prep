---
video_id: BOTH-MATH-U00-S01-DESMOS-01
title: Desmos keystrokes: Typing equations and functions correctly
type: DESMOS
test: BOTH
section: MATH
unit_id: BOTH-MATH-U00
skill_ids: [BOTH-MATH-U00-S01]
target_minutes: 3
priority: 1
visual_style: blueprint-lab
---

## Goal
The student can type fractions, exponents and function notation into Desmos so the calculator shows the expression they meant, and can evaluate a function with one line.

## Concepts
Typing a slash starts a fraction and puts the cursor in the denominator; everything typed next stays there until you press the right arrow.
Typing a caret (^) starts an exponent; everything typed next stays up there until you press the right arrow.
Always look at the typeset expression on screen before trusting the answer.
Define a function once with f(x)=..., then type f(4) on a new line to get its value.
Where Desmos lives: built into Bluebook for the whole SAT Math section; built into the online ACT Math section; paper ACT testers bring an approved handheld.

## Prerequisites
None. This is the first Desmos Playbook technique; every other technique video depends on it.

## Outline
- 0:00 Hook: the question on screen, and a Desmos line that says the answer is about 12.03. "Desmos never makes arithmetic mistakes. So why is this wrong?"
- 0:15 Where the calculator is: SAT (Bluebook, whole Math section, graphing and scientific modes) and ACT (online testers, Math only; paper testers use an approved handheld)
- 0:30 Fractions: what the slash does, and the right arrow to leave the denominator
- 0:55 Exponents: what the caret does, and the right arrow to come back down
- 1:20 Function notation: define f(x), then type f(4)
- 1:45 Worked example solved in Desmos, answer 20
- 2:15 By-hand check, and why each wrong choice happens
- 2:40 Recap: type, then look at what Desmos drew before you read a number; practice prompt

## Script notes
- A fraction template is the stacked box Desmos draws when you type a slash. The number you typed just before the slash becomes the numerator, and the cursor jumps into the denominator. Whatever you type next keeps going into the denominator until you press the right arrow key. So typing 1/2x^2 gives 1 over 2x squared, not one half of x squared.
- An exponent works the same way: after the caret, everything you type is raised up until you press the right arrow. Typing 2^x+1 without the arrow gives 2 to the power x+1.
- Function notation: f(x) means "the output of f when the input is x." In Desmos, type f(x)=... once. Then a new line with f(4) shows "= 20" at the right edge of that line. No graph reading needed.
- The habit to teach: after typing, look at the typeset expression. If it does not look like the expression on the test, fix it before reading any number.
- On the SAT: Desmos is built into Bluebook for the entire Math section, with a graphing mode and a scientific mode, and students may also bring an approved calculator. On the ACT: Desmos is built into the platform for online testers, on the Math section only; paper testers bring their own approved handheld, so the keystrokes here apply to the online test.

## Worked examples
### Worked example 1 (test level)
On screen:
The function f is defined by f(x) = (1/2)x^2 + 3x. What is the value of f(4)?
A) 12
B) 14
C) 20
D) 28

Steps:
1. Type f(x)=1/2, press the right arrow once to leave the denominator, then type x^2, press the right arrow once to come down, then type +3x.
2. Check the typeset line: one half, then x squared, then plus 3x.
3. New line: f(4). Desmos shows = 20.

Answer: C) 20.

Why the wrong choices are wrong:
- A) 12: this is what the mistyped line gives. Typing 1/2x^2 with no arrows makes f(x) = 1/(2x^2) + 3x, and f(4) = 1/32 + 12 = 12.03125, which rounds to 12.
- B) 14: squares nothing: (1/2)(4) + 3(4) = 2 + 12 = 14.
- D) 28: drops the one half: 4^2 + 3(4) = 16 + 12 = 28.

By-hand check: (1/2)(16) + 3(4) = 8 + 12 = 20.

## Traps to call out
- `substitution_error` at 2:15: plugging 4 into a different expression than the one given (here, the mistyped 1/(2x^2) + 3x) and trusting the output.
- `forgot_square` at 2:15: choice B, using 4 where 4 squared was needed.
- `dropped_term` at 2:15: choice D, leaving out the one half.

## Visuals
- 0:00 Split screen: question card on the left; a Desmos expression list on the right showing the mistyped line f(x) = 1/(2x^2) + 3x and f(4) = 12.03125. Ace stands beside it, points at 12.03125 and nods confidently (he falls for it).
- 0:15 Two small cards: "SAT: Desmos in Bluebook, whole Math section, graphing + scientific" and "ACT: Desmos built in online (Math only). Paper: approved handheld."
- 0:30 Keystroke strip, one key per box: 1 / 2 x ^ 2, with the cursor shown sliding into the denominator after the slash. Then the fixed strip: 1 / 2 [right arrow] x ^ 2 [right arrow] + 3 x.
- 0:55 Side by side typeset results: 2^(x+1) (no arrow) vs 2^x + 1 (arrow pressed).
- 1:45 Desmos screen, expression list only (no graph needed): line 1 f(x) = (1/2)x^2 + 3x, line 2 f(4) = 20. Callout box around "= 20".
- 2:15 Table of the three wrong choices with the expression that produces each.
- 2:40 Ace looks at the corrected line, shrugs at his old answer and flips the card to 20.
- Recap card: "Slash: arrow out. Caret: arrow down. Look before you trust."

## Desmos segment
1. Open a blank graph. In line 1 type: `f(x)=1/2` then press the right arrow, then `x^2`, then press the right arrow, then `+3x`.
   Students see the typeset expression f(x) = (1/2)x^2 + 3x and a parabola through the origin.
2. In line 2 type: `f(4)`. Students see "= 20" at the right of the line.
3. Show the mistake on purpose: in line 3 type `g(x)=1/2x^2+3x` with no arrows. Students see g(x) = 1/(2x^2) + 3x. In line 4 type `g(4)`: it shows = 12.03125.
4. Exponent contrast: type `2^x+1` with no arrow (typeset as 2 to the power x+1), then `2^x` right arrow `+1` (typeset as 2^x + 1).
5. Note: Desmos accepts 2x as 2 times x, and accepts parentheses for multiplication, such as 3(x-4).

## Practice prompt
The function g is defined by g(x) = 2^x + 1. What is the value of g(3)?
A) 7
B) 9
C) 16
D) 17

Answer: B) 9. Type g(x)=2^x, right arrow, +1, then g(3): Desmos shows 9. By hand, 2^3 + 1 = 8 + 1 = 9. A) 7 treats 2^x as 2x (2 times 3, plus 1). C) 16 comes from the exponent typed without the arrow: 2^(3+1) = 16. D) 17 is 2^4 + 1, adding 1 to the exponent and the result.

## Accuracy checklist
- [x] Every number and answer checked by two independent solves
- [x] Matches the course map skill definition
- [x] Timing and test facts match the official sources (for STRAT videos)
- [x] No em dashes in on-screen text
