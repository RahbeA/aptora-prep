---
video_id: ACT-MATH-U05-S01-EXP-01
title: Counting principle and Venn diagrams
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U05
skill_ids: [ACT-MATH-U05-S01]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can count choices made in steps by multiplying, handle no-repeat and restricted steps, and use a two-circle Venn diagram to count "or", "only", "exactly one" and "neither" groups.

## Concepts
- Counting principle: when a choice is made in steps, multiply the number of options at each step.
- No repeats: each step has one fewer option than the step before.
- Restrictions first: fill the step that has a rule before the free steps.
- A Venn diagram shows two groups as overlapping circles inside a box for the whole group.
- Fill the overlap first, then each circle's "only" part (circle total minus overlap), then the outside.
- Or: n(A or B) = n(A) + n(B) - n(both). Subtract the overlap once.
- Neither: total - n(A or B).

## Prerequisites
None.

## Outline
- 0:00 Hook: 5 hoodies, 3 pairs of jeans, 4 pairs of sneakers on screen. "How many outfits?"
- 0:20 The counting principle: steps multiply.
- 0:50 Worked example 1 (easy): the outfits.
- 1:40 No repeats and restrictions, with a quick code demo.
- 2:20 Venn diagrams: overlap first, then the only parts, then the outside.
- 2:50 Worked example 2 (test level): exactly one of two sports.
- 4:00 On the ACT.
- 4:30 Recap and practice prompt.

## Script notes
- The counting principle: if one step has 5 options and the next has 3, every one of the 5 can pair with every one of the 3, so there are 5 x 3 pairs. Add a third step and multiply again.
- Adding the options (5 + 3 + 4) counts how many items are on the table, not how many outfits you can make.
- No repeats: when the same item can't be used twice, each step has one fewer option. A code of 3 different digits from 1 to 6: 6 x 5 x 4 = 120.
- Restrictions first: if that code must start with 5 or 6, fill the first step first: 2 choices, then 5 digits left, then 4. 2 x 5 x 4 = 40.
- A Venn diagram is two overlapping circles inside a box. Each circle is one group. The middle part (the overlap) holds the people in both groups. The part of a circle outside the overlap is that group "only". The space inside the box but outside both circles is "neither".
- Always write the overlap first. A circle's total includes the overlap, so its only part is its total minus the overlap.
- "Or" means in at least one circle: add the two circle totals and subtract the overlap once, because the overlap was counted in both totals.
- "Exactly one" means the two only parts, and leaves the overlap out completely.
- Check: the four regions (overlap, two only parts, neither) must add to the whole group.
- On the ACT: 4 choices per Math question, and a calculator is allowed on Math (Desmos is built in for online testers; paper testers bring a permitted calculator). These problems are quicker by hand with a diagram.

## Worked examples
### Worked example 1 (easy)
On screen: A student chooses one of 5 hoodies, one of 3 pairs of jeans and one of 4 pairs of sneakers for an outfit. How many different outfits are possible?
A. 12
B. 15
C. 20
D. 60
- The outfit is chosen in 3 steps: hoodie, jeans, sneakers.
- Multiply the options: 5 x 3 x 4 = 60.
- Check: 5 x 3 = 15 hoodie and jeans pairs, and each pair goes with 4 pairs of sneakers: 15 x 4 = 60.
- Answer: D (60).
- A: 12 is 5 + 3 + 4, adding the options instead of multiplying. B: 15 is 5 x 3, leaving out the sneakers step. C: 20 is 5 x 4, leaving out the jeans step.

### Worked example 2 (test level)
On screen: In a group of 70 students, 38 play soccer, 27 swim, and 9 both play soccer and swim. How many of the students do exactly one of the two sports?
A. 47
B. 56
C. 61
D. 65
- Overlap first: 9 students do both.
- Soccer only: 38 - 9 = 29. Swim only: 27 - 9 = 18.
- Exactly one: 29 + 18 = 47.
- Check: at least one sport is 38 + 27 - 9 = 56, so neither is 70 - 56 = 14, and 9 + 29 + 18 + 14 = 70.
- Answer: A (47).
- B: 56 is the students who do at least one sport, which still includes the 9 who do both. C: 61 is 70 - 9; it takes out the overlap but forgets the 14 students who do neither sport. D: 65 is 38 + 27, which counts the 9 students in both twice, when "exactly one" should not count them at all.

## Traps to call out
- `partial_step` at 0:50: choices B and C in worked example 1 leave out one of the three steps.
- `overlap_counted_twice` at 2:50: choice D in worked example 2 adds the circle totals, so the 9 in both are counted twice.
- `wrong_quantity` at 2:50: choice B is the "at least one" count, not "exactly one".
- `wrong_total` at 2:50: choice C treats all 70 students as being inside the circles and forgets the neither group.

## Visuals
- 0:00 Blueprint grid background. Three rows of icons: 5 hoodies, 3 pairs of jeans, 4 pairs of sneakers. Question text: "How many outfits?"
- 0:20 A tree diagram: 5 hoodie branches, each splitting into 3 jeans branches, each splitting into 4 sneaker branches, with a counter reading 5 x 3 x 4.
- 0:50 Worked example 1 card with choices A to D, then "5 x 3 x 4 = 60". Ace counts branches on the tree with a pointer, nonverbal.
- 1:40 Three digit slots labeled "1st", "2nd", "3rd". First "6 x 5 x 4 = 120" fills in. Then the first slot gets a lock icon and the label "5 or 6", and the slots read "2 x 5 x 4 = 40".
- 2:20 A rectangle labeled "Whole group" holding two overlapping circles labeled A and B. The overlap lights up first and is labeled "both", then each crescent is labeled "A only" and "B only", then the space outside the circles is labeled "neither". Rule card: "n(A or B) = n(A) + n(B) - n(both)".
- 2:50 Worked example 2 card. A rectangle labeled "70 students" with two overlapping circles, left circle "Soccer 38", right circle "Swim 27". The overlap gets 9, the soccer-only crescent gets 29, the swim-only crescent gets 18, and the outside gets 14. The two crescents glow for "exactly one: 47". A check line: "9 + 29 + 18 + 14 = 70".
- 4:00 Card: "On the ACT: 4 choices. Calculator allowed on Math: Desmos built in online, your own permitted calculator on paper."
- 4:30 Recap card: "Steps multiply. No repeats: one fewer each step. Venn: overlap first." Ace gives one thumbs up (the single celebration). Then the practice prompt card.

## Desmos segment
None.

## Practice prompt
A 3-letter arrangement uses 3 different letters chosen from A, B, C, D, E, F and G. The first letter must be a vowel. How many arrangements are possible?
Answer: 60. The vowels in the list are A and E, so the first step has 2 choices. Then 6 letters are left for the second step and 5 for the third: 2 x 6 x 5 = 60.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
