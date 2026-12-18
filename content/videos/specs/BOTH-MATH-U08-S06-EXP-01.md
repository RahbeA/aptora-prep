---
video_id: BOTH-MATH-U08-S06-EXP-01
title: Sampling, inference and margin of error
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U08
skill_ids: [BOTH-MATH-U08-S06]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can use a random sample to estimate a population count, turn an estimate and its margin of error into a range of plausible values, and predict how the sample size changes the margin of error.

## Concepts
- A population is the whole group a question is about; a sample is the part that was actually measured.
- A random sample gives every member of the population a chance to be chosen, so its results can stand in for the population.
- Estimating a count: population size x sample proportion.
- A sample percent or mean is an estimate. The margin of error turns it into a range: estimate minus the margin to estimate plus the margin.
- Values inside that range are plausible; a conclusion is safe only if it holds across the whole range.
- Larger random samples give smaller margins of error: four times the sample size cuts the margin of error roughly in half.
- Size can't fix bias. A result applies only to the population the random sample was drawn from.

## Prerequisites
BOTH-MATH-U07-S04-EXP-01.

## Outline
- 0:00 Hook: a town map with 8,000 houses and 250 of them lit up. "We asked these. What about the rest?"
- 0:20 Population, sample, random sample.
- 0:50 Estimating a count from a sample proportion.
- 1:10 Worked example 1 (easy): scale the sample up to the town.
- 2:00 Margin of error: an estimate with a range.
- 2:40 Sample size and the margin of error.
- 3:00 Worked example 2 (test level): four times the sample.
- 3:50 Who does the result describe?
- 4:10 On the ACT / On the SAT.
- 4:30 Recap and practice prompt.

## Script notes
- The population is everyone (or everything) the question is about: here, all 8,000 households in the town. The sample is the 250 that were actually asked.
- A random sample is chosen by chance, so no kind of household is favored. That is what lets the sample's proportion stand in for the town's.
- Scaling up: 60 out of 250 is 0.24, or 24%. If about 24% of all 8,000 households are like that, the estimate is 0.24 x 8,000 = 1,920.
- A different random sample would give a slightly different percent. The margin of error says how far off the estimate could plausibly be. A poll that finds 46% with a margin of error of 3 percentage points means the population value is likely between 43% and 49%.
- Bigger random samples are more precise. The margin of error shrinks with the square root of the sample size, so 4 times as many people cuts it about in half, and 9 times as many cuts it to about a third.
- Bias is different from precision. A huge sample of volunteers still describes only volunteers. The result applies only to the population that was sampled at random.
- On the ACT: 4 choices per Math question. On the SAT: margin of error questions usually ask which conclusion is supported, so read every choice against the range and the population. Desmos is available for the whole Math section.

## Worked examples
### Worked example 1 (easy)
On screen: A town has 8,000 households. A researcher selected 250 of the households at random, and 60 of them have solar panels. Based on this sample, which is the best estimate of the number of households in the town that have solar panels?
A. 60
B. 1,920
C. 4,800
D. 6,080
- Sample proportion: 60 / 250 = 0.24.
- Scale up: 0.24 x 8,000 = 1,920.
- Answer: B (1,920).
- A: the count in the sample, not the town. C: reads 60 as 60% and takes 60% of 8,000. D: 8,000 - 1,920, the estimate of households without solar panels.

### Worked example 2 (test level)
On screen: A researcher surveyed 400 randomly chosen residents of a city, and the result had a margin of error of about 5 percentage points. A second researcher will survey 1,600 randomly chosen residents of the same city, using the same method. Which is the best prediction of the margin of error for the second survey?
A. About 1.25 percentage points
B. About 2.5 percentage points
C. About 5 percentage points
D. About 20 percentage points
- The second sample is 1,600 / 400 = 4 times as large.
- The margin of error shrinks with the square root of the sample size: the square root of 4 is 2.
- So the margin is about 5 / 2 = 2.5 percentage points.
- Answer: B (about 2.5 percentage points).
- A: divides by 4 instead of by the square root of 4. C: assumes the sample size doesn't matter. D: multiplies by 4; bigger samples give smaller margins, not bigger ones.

## Traps to call out
- `ignores_margin` at 2:00: reading 46% as the exact population value instead of 43% to 49%.
- `wrong_population` at 3:50: using a sample of one town's households to describe a whole state.

## Visuals
- 0:00 Blueprint grid background. A town map of small house icons with a label "8,000 households"; 250 of them light up at random spots. Ace holds a clipboard, nonverbal.
- 0:20 Card: "Population: everyone the question is about. Sample: the ones measured. Random: chosen by chance."
- 0:50 A bar for the sample, 250 long with 60 shaded, and a bar for the town, 8,000 long with the same fraction (24%) shaded.
- 1:10 Worked example 1 card with choices A to D; "60 / 250 = 0.24" and "0.24 x 8,000 = 1,920". B highlighted.
- 2:00 A number line from 40% to 52% with a dot at 46% and a bracket from 43% to 49% labeled "46% plus or minus 3".
- 2:40 Two brackets around the same estimate: a wide one labeled "n = 400" and one half as wide labeled "n = 1,600".
- 3:00 Worked example 2 card; "1,600 / 400 = 4", "square root of 4 = 2", "5 / 2 = 2.5". B highlighted.
- 3:50 A map of the town inside a map of the state, with a red "x" over an arrow from the town to the state: "the sample describes the town".
- 4:10 Two-column card: "On the ACT: 4 choices" | "On the SAT: which conclusion is supported?; Desmos for all of Math".
- 4:30 Recap card: "Count: population x sample proportion. Range: estimate plus or minus margin. 4 times the sample: about half the margin. Only the sampled population." Practice prompt card.

## Desmos segment
None.

## Practice prompt
A random sample of voters in a district gives an estimate that 46% favor a new library, with a margin of error of 3 percentage points. What range of values is plausible for the percent of all the district's voters who favor the library? (Enter the lowest and highest values.)
Answer: 43% to 49%. Lowest: 46 - 3 = 43. Highest: 46 + 3 = 49. Since the whole range is below 50%, the sample suggests that less than half of the district's voters favor the library.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
