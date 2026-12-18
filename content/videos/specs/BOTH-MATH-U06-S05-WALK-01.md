---
video_id: BOTH-MATH-U06-S05-WALK-01
title: Rational and radical equations: worked problem 1
type: WALK
test: BOTH
section: MATH
unit_id: BOTH-MATH-U06
skill_ids: [BOTH-MATH-U06-S05]
target_minutes: 3
priority: 2
visual_style: blueprint-lab
---

## Goal
The student solves a rational equation that turns into a quadratic and rejects the solution that makes a denominator 0.

## Concepts
- A rational equation has the variable in a denominator. Before solving, note the values that make any denominator 0; those can never be solutions.
- Multiply every term on both sides by the common denominator to clear fractions.
- An answer that makes a denominator 0 is extraneous: the algebra found it, but the original equation is undefined there.

## Prerequisites
BOTH-MATH-U06-S05-EXP-01 (Rational and radical equations).

## Outline
- 0:00 The problem on screen. "x cannot be 6. Remember that."
- 0:20 Step 1: multiply every term by (x - 6), including the lone x.
- 0:55 Step 2: collect into a quadratic and factor.
- 1:35 Step 3: check both answers. 6 is forbidden; 5 works.
- 2:15 Why each wrong choice is tempting.
- 2:40 Recap and practice prompt.

## Script notes
- The common denominator here is (x - 6). Every term gets multiplied by it, including the x on the right that has no fraction. Forgetting that is a common slip.
- Before any algebra, write the restriction: x cannot be 6, because 6 - 6 = 0 and dividing by 0 is undefined.
- After factoring, the candidates are 5 and 6. Since 6 was ruled out at the start, only 5 can be a solution, and the check confirms it.
- Solution set means the list of every value that makes the equation true, written in braces.

## Worked examples
### Worked example 1 (test level)
On screen: Which choice lists every value of x that satisfies 5x/(x - 6) = 30/(x - 6) + x?
A. {-5}
B. {6}
C. {5, 6}
D. {5}
- Restriction: x cannot be 6.
- Multiply every term by (x - 6): 5x = 30 + x(x - 6).
- Expand: 5x = 30 + x^2 - 6x.
- Move everything to one side: x^2 - 11x + 30 = 0.
- Factor: (x - 5)(x - 6) = 0, so x = 5 or x = 6.
- Reject x = 6 (denominator 0).
- Check x = 5: left side 25/(-1) = -25; right side 30/(-1) + 5 = -30 + 5 = -25. True.
- Answer: D ({5}).
- A: a sign slip in factoring gives -5; check: -25/(-11) = 25/11, but 30/(-11) - 5 = -85/11. False. B keeps only the forbidden value. C keeps both candidates without checking.

## Traps to call out
- `extraneous_root` at 1:35: keeping x = 6, which makes the denominators 0.
- `dropped_term` at 0:20: multiplying only the fractions by (x - 6) and leaving the lone x alone.

## Visuals
- 0:00 Blueprint grid. Problem card with all four choices. A red tag under each denominator: "x cannot be 6". Ace circles the tag.
- 0:20 Each of the three terms gets a small "times (x - 6)" bubble; the lone x's bubble flashes.
- 0:55 Algebra steps stacking down the board, then the factored form with 5 and 6 in boxes.
- 1:35 The box with 6 gets stamped "undefined". A check card for 5: "-25 = -25". Ace nods and keeps only 5.
- 2:15 Choice strip with a one-line reason under each wrong choice.
- 2:40 Recap card: "Write the restriction first. Clear every term. Check." Then the practice prompt card.

## Desmos segment
- Type `y=5x/(x-6)` and on a new line `y=30/(x-6)+x`.
- The graphs meet at one point, (5, -25). Near x = 6 both curves shoot off with a vertical gap and never meet, showing 6 is not a solution.

## Practice prompt
The equation 7/(x - 1) = x + 5 has two solutions. What is the product of the solutions? (Enter your answer.)
Answer: -12. x cannot be 1. Multiply by (x - 1): 7 = (x + 5)(x - 1) = x^2 + 4x - 5, so x^2 + 4x - 12 = 0 and (x + 6)(x - 2) = 0. Check x = 2: 7/1 = 7 and 2 + 5 = 7, true. Check x = -6: 7/(-7) = -1 and -6 + 5 = -1, true. Product: 2(-6) = -12.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
