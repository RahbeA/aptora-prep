---
video_id: BOTH-MATH-U08-S05-EXP-01
title: Two-way tables
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U08
skill_ids: [BOTH-MATH-U08-S05]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can read a two-way table, find a fraction or probability out of everyone or out of one group, fill a missing cell, and compare groups of different sizes using proportions.

## Concepts
- A two-way table sorts one group by two categories at once: rows for one category, columns for the other.
- Each cell counts the members that are in its row category and its column category. Row and column totals add along the edges; the grand total counts everyone.
- Fraction of everyone: the cell (or total) over the grand total.
- Fraction of one group: the cell over that group's row or column total. The words after "of the", "among" or "given that" name the group.
- A probability for a randomly chosen member works the same way as a fraction.
- Every row and column adds up, so a missing cell can be found by subtracting.
- To compare groups of different sizes, compare proportions, not counts.

## Prerequisites
BOTH-MATH-U07-S04-EXP-01.

## Outline
- 0:00 Hook: the kayak table on screen with 36 circled. "Is 36 out of 160, out of 90 or out of 54?"
- 0:20 How a two-way table is built: cells, row totals, column totals, grand total.
- 1:00 Worked example 1 (easy): a fraction of everyone.
- 1:50 Fraction of a group: find the group, use its total.
- 2:30 Worked example 2 (test level): a conditional probability.
- 3:30 Missing cells and comparing groups of different sizes.
- 4:10 On the ACT / On the SAT.
- 4:30 Recap and practice prompt.

## Script notes
- The table: a lake park recorded 160 visitors and whether each one rented a kayak. Weekday visitors: 18 rented, 52 didn't, 70 in all. Weekend visitors: 36 rented, 54 didn't, 90 in all. Totals: 54 rented, 106 didn't, 160 in all.
- A cell is two facts at once. The 36 is visitors who came on a weekend and rented a kayak.
- Out of everyone: the bottom of the fraction is the grand total, 160.
- Out of a group: first say the group out loud. "Of the visitors who rented a kayak" means the group is the 54 renters, so 54 goes on the bottom. The top is the cell inside that group.
- A missing cell: every row and column adds to its total. If the weekday row showed 18 and a blank with a total of 70, the blank is 70 - 18 = 52.
- Comparing groups: the weekend has 36 renters and weekdays have 18, but the weekend group is bigger. The fair comparison is 36 / 90 = 40% against 18 / 70, about 26%.
- On the ACT: 4 choices per Math question. On the SAT: two-way tables often come with probability questions, and some answers are entered as fractions. Desmos is available for the whole Math section.

## Worked examples
### Worked example 1 (easy)
On screen: A lake park recorded whether each of 160 visitors rented a kayak, and whether the visit was on a weekday or a weekend. The table shows the counts.
| | Rented a kayak | Did not rent | Total |
| Weekday | 18 | 52 | 70 |
| Weekend | 36 | 54 | 90 |
| Total | 54 | 106 | 160 |
What fraction of all 160 visitors came on a weekend and rented a kayak?
A. 36/90
B. 36/54
C. 54/160
D. 36/160
- The group is all the visitors, so the bottom is the grand total, 160.
- Weekend and rented: the cell where the Weekend row meets the Rented a kayak column, 36.
- Fraction: 36/160 = 9/40.
- Answer: D (36/160).
- A: divides by the weekend total; that is the fraction of weekend visitors who rented. B: divides by the renters total; that is the fraction of renters who came on a weekend. C: all renters, out of everyone, on any day.

### Worked example 2 (test level)
On screen: Using the same table, a park worker picks one of the kayak renters at random. Find the probability that this renter visited on a weekday.
A. 18/54
B. 18/70
C. 18/160
D. 54/160
- "One of the kayak renters" names the group: the Rented a kayak column, total 54.
- Inside that group, weekday: 18.
- Probability: 18/54 = 1/3.
- Answer: A (18/54).
- B: divides by the weekday total; that is the probability a weekday visitor rented. C: divides by everyone. D: the probability that a randomly picked visitor rented a kayak.

## Traps to call out
- `wrong_condition` at 2:30: choice B in worked example 2 divides by the weekday total instead of the renters total.
- `wrong_table_value` at 1:00: choice C in worked example 1 uses the column total instead of the cell.
- `counts_not_rates` at 3:30: comparing 36 with 18 instead of 40% with about 26%.

## Visuals
- 0:00 Blueprint grid background. The kayak table with 36 circled and three arrows pointing to 160, 90 and 54, each with a question mark. Ace looks at each arrow in turn, nonverbal.
- 0:20 The table built in layers: the four cells, then the row totals (70, 90), the column totals (54, 106) and the grand total (160).
- 1:00 Worked example 1 card with the table and choices A to D. The cell 36 and the grand total 160 glow. D highlighted.
- 1:50 Card: "Say the group. Its total goes on the bottom." The Rented a kayak column outlined.
- 2:30 Worked example 2 card; the Rented a kayak column outlined, 18 and 54 glowing. A highlighted. Red labels on B ("that's the weekday total"), C and D.
- 3:30 Missing-cell demo: the weekday row with 52 blanked out, then "70 - 18 = 52" fills it. Then two bars, "Weekday: 18 / 70, about 26%" and "Weekend: 36 / 90 = 40%".
- 4:10 Two-column card: "On the ACT: 4 choices" | "On the SAT: probability from tables; fractions entered; Desmos for all of Math".
- 4:30 Recap card: "Everyone: grand total. One group: that group's total. Missing cell: subtract. Compare rates, not counts." Practice prompt card.

## Desmos segment
None.

## Practice prompt
Using the same table, what percent of the weekend visitors rented a kayak? (Enter your answer.)
Answer: 40. The group is weekend visitors, total 90. Inside it, 36 rented. 36 / 90 = 0.4 = 40%.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
