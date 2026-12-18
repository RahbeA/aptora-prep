---
video_id: BOTH-MATH-U08-S06-TRAP-01
title: Trap: Ignoring the margin of error
type: TRAP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U08
skill_ids: [BOTH-MATH-U08-S06]
target_minutes: 2
priority: 2
visual_style: blueprint-lab
---

## Goal
The student builds the range of plausible values from an estimate and its margin of error before judging any conclusion, and accepts a claim as certain only if the whole range supports it.

## Concepts
A sample percent is an estimate, not the population's exact value.
The margin of error gives the plausible range: estimate minus margin to estimate plus margin.
A claim is supported only if it holds for every value in the range.
If the range crosses a cutoff (such as 50%), the sample can't settle which side of the cutoff the population is on.

## Prerequisites
BOTH-MATH-U08-S06-EXP-01.

## Outline
- 0:00 The question on screen; viewer gets a few seconds to pick
- 0:12 Ace sees 49%, says "under half", and picks B
- 0:25 Reveal: the range runs from 45% to 53%, and half of that range is over 50%
- 0:45 Why: the estimate was treated as exact
- 1:00 The fix, worked in full: build the range, then test each choice
- 1:30 Fix in one sentence, and practice prompt

## Script notes
- The sample found 49%, but a different random sample of the same city would likely give a slightly different number. The margin of error, 4 percentage points, says how far off the 49% could plausibly be.
- Range: 49 - 4 = 45% up to 49 + 4 = 53%.
- 50% is inside that range. So it is plausible that less than half support the measure, and also plausible that more than half do. The sample can't say which.
- Ace's choice, "less than half", treats 49% as exact. "Exactly 49%" makes the same mistake out loud.
- The sample was drawn from the city's registered voters, so the range describes them, not the state.
- The fix in one sentence: build the range first, and accept a claim only if the whole range agrees with it.

## Worked examples
### Worked example 1 (test level)
On screen:
A researcher surveyed 600 randomly chosen registered voters in a city. Of those surveyed, 49% said they support a proposed measure. The margin of error is 4 percentage points. Which conclusion is best supported?
A) The results are consistent with anywhere from 45% to 53% of the city's registered voters supporting the measure.
B) Less than half of the city's registered voters support the measure.
C) Exactly 49% of the city's registered voters support the measure.
D) Between 45% and 53% of the registered voters in the whole state support the measure.

Steps:
1. Build the range: 49% - 4% = 45% to 49% + 4% = 53%.
2. Who does it describe? Registered voters in this city, the population sampled at random.
3. Test each choice against the range and the population. Only A uses the whole range and stays in the city.

Answer: A) The results are consistent with anywhere from 45% to 53% of the city's registered voters supporting the measure.

Why the wrong choices are wrong:
- B) Less than half: treats 49% as exact. Values from 50% to 53% are also plausible.
- C) Exactly 49%: ignores the margin of error completely.
- D) The whole state: the sample came from one city, so it doesn't describe the state.

## Traps to call out
- `ignores_margin` at 0:12 and 0:45: Ace reads 49% as an exact value and picks B; choice C makes the same mistake.
- `wrong_population` at 1:00: choice D extends the city sample to the state.

## Visuals
- 0:00 Blueprint grid background. Question card with choices A to D and a 5 second countdown ring.
- 0:12 Ace points at "49%", draws a line under 50 on a whiteboard, and taps B.
- 0:25 A number line from 40% to 56% with a dot at 49% and a bracket from 45% to 53%. A vertical red line at 50% cuts through the bracket; the part from 50% to 53% glows. Ace's smile drops.
- 0:45 Text card: "49% is the estimate. 45% to 53% is what's plausible."
- 1:00 Each choice checked against the bracket and a city outline; A gets a green check. Choice A highlighted.
- 1:30 Fix card: "Build the range. Accept a claim only if the whole range agrees."

## Desmos segment
None.

## Practice prompt
In a random sample of likely voters in a county, 47% favor Candidate X and 44% favor Candidate Y. Each estimate has a margin of error of 3 percentage points. Which statement is best supported?
A) Candidate X definitely has more support than Candidate Y among the county's likely voters.
B) Candidate X's support among the county's likely voters is at least 47%.
C) The plausible ranges overlap, so the sample doesn't clearly show which candidate has more support.
D) Candidate X leads Candidate Y by exactly 3 percentage points.

Answer: C) The plausible ranges overlap. Candidate X: 44% to 50%. Candidate Y: 41% to 47%. Values from 44% to 47% are plausible for both, so Y could actually be ahead. A treats the estimates as exact. B uses only the top half of X's range. D treats the 3-point gap in the sample as exact.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
