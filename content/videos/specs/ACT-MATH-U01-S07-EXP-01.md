---
video_id: ACT-MATH-U01-S07-EXP-01
title: Vectors
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U01
skill_ids: [ACT-MATH-U01-S07]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can add, subtract and scale vectors in component form, write the vector between two points, find a vector's magnitude, and recognize parallel vectors.

## Concepts
- A vector <a, b> moves a units right (left if negative) and b units up (down if negative).
- Add, subtract and scale one component at a time.
- The vector from point A to point B is B - A: end minus start.
- Magnitude (length) is the Pythagorean theorem: |<a, b>| = sqrt(a^2 + b^2).
- Two vectors are parallel when one is a scalar multiple of the other.

## Prerequisites
None.

## Outline
- 0:00 Hook: an arrow from (-3, 2) to (5, -4) on a grid. "How long is this arrow?"
- 0:20 Component form <a, b>, and i and j form.
- 0:50 Add, subtract and scale one component at a time.
- 1:20 Worked example 1 (easy): u + 3v.
- 2:10 The vector from A to B is B - A.
- 2:40 Magnitude is the Pythagorean theorem.
- 3:00 Worked example 2 (test level): the length of the hook arrow, from M to N.
- 4:00 Parallel vectors are scalar multiples.
- 4:30 Recap and practice prompt.

## Script notes
- A vector has a size and a direction. In component form, <4, -1> means 4 right and 1 down. The same vector can be written 4i - j, where i is one unit right and j is one unit up.
- Adding: <a, b> + <c, d> = <a + c, b + d>. Subtracting works the same way. A scalar is just a number; 3<-2, 3> = <-6, 9> multiplies every component.
- Order of operations still holds: in u + 3v, scale v first, then add.
- The vector from A to B: subtract the start from the end, B - A. From (-3, 2) to (5, -4): <5 - (-3), -4 - 2> = <8, -6>. Going the other way, A - B = <-8, 6>, points the opposite direction but has the same length.
- Magnitude: the components are the legs of a right triangle and the vector is the hypotenuse, so |<a, b>| = sqrt(a^2 + b^2). |<8, -6>| = sqrt(64 + 36) = sqrt(100) = 10. Squaring makes the negative harmless.
- Parallel vectors point along the same line (same or opposite direction), so one is a number times the other. <2, -5> and <-6, 15> are parallel because <-6, 15> = -3<2, -5>. Check: each component is multiplied by the same number.
- On the ACT: 4 choices per Math question. Vector choices often include the sum of the components, so remember the length is never just a + b.

## Worked examples
### Worked example 1 (easy)
On screen: Vectors u = <4, -1> and v = <-2, 3>. What is u + 3v?
A. <-2, 8>
B. <6, 6>
C. <-2, 2>
D. <10, -10>
- Scale v first: 3v = <-6, 9>.
- Add one component at a time: <4 + (-6), -1 + 9> = <-2, 8>.
- Answer: A (<-2, 8>).
- B: is 3(u + v) = 3<2, 2>, scaling u too. C: scales only the first component of v, so the second component is -1 + 3 = 2. D: is u - 3v, subtracting instead of adding.

### Worked example 2 (test level)
On screen: Point M is at (-3, 2) and point N is at (5, -4). Find the magnitude of the vector from M to N.
A. 2
B. 2 sqrt(2)
C. 10
D. 14
- End minus start: N - M = <5 - (-3), -4 - 2> = <8, -6>.
- Magnitude: sqrt(8^2 + (-6)^2) = sqrt(64 + 36) = sqrt(100) = 10.
- Answer: C (10).
- A: adds the components, 8 + (-6) = 2. B: adds the points instead of subtracting, <2, -2>, whose length is sqrt(8) = 2 sqrt(2). D: adds the sizes of the components, 8 + 6 = 14; the legs of a triangle add up to more than the hypotenuse.

## Traps to call out
- `magnitude_sum` at 2:40 and 3:00: choices A and D in worked example 2 add the components instead of using the Pythagorean theorem.
- `distribution_error` at 1:20: choice C in worked example 1 multiplies only one component of v by 3.
- `wrong_operation` at 3:00: choice B adds the points instead of subtracting them.

## Visuals
- 0:00 Blueprint grid background, axes from -6 to 6 in both directions. An arrow from (-3, 2) to (5, -4). Ace holds a ruler up to it, nonverbal.
- 0:20 Arrow <4, -1> drawn from the origin with dashed steps "4 right, 1 down"; label "4i - j".
- 0:50 Tip-to-tail picture: u = <4, -1> then 3v = <-6, 9> starting at u's tip; the sum arrow from the origin to (-2, 8).
- 1:20 Worked example 1 card; components stack in two columns (x and y); A highlighted.
- 2:10 The hook arrow again with "end - start" and "<5 - (-3), -4 - 2> = <8, -6>".
- 2:40 A right triangle drawn under the arrow: horizontal leg 8, vertical leg 6, hypotenuse labeled "sqrt(64 + 36) = 10".
- 3:00 Worked example 2 card; C highlighted; red labels on A, B, D.
- 4:00 Two arrows on one grid: <2, -5> and <-6, 15>, lying along the same line in opposite directions, with "-3 x" between them.
- 4:30 Recap card: "One component at a time. A to B = B - A. Length = sqrt(a^2 + b^2). Parallel = scalar multiple." Then the practice prompt card.

## Desmos segment
None.

## Practice prompt
Which of the following vectors is parallel to <-3, 7>?
A. <7, -3>
B. <6, -14>
C. <-3, -7>
D. <3, 7>

Answer: B (<6, -14>). <6, -14> = -2<-3, 7>: both components are multiplied by -2. A swaps the components. C and D change the sign of only one component, so no single number turns <-3, 7> into them.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
