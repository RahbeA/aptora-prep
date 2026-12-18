---
video_id: BOTH-MATH-U08-S03-EXP-01
title: Data displays
type: EXP
test: BOTH
section: MATH
unit_id: BOTH-MATH-U08
skill_ids: [BOTH-MATH-U08-S03]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can read tables, bar charts, dot plots, histograms and box plots, compute a mean or median from frequencies, and reject any claim that needs information the display does not show.

## Concepts
- A frequency table, dot plot or bar chart shows each value (or category) and how many times it occurs.
- From frequencies, n = the sum of the frequencies. The mean is the sum of (value x frequency) divided by n.
- The median is found by counting through the values in order to the middle position, never by taking the middle of the frequency column.
- A histogram groups values into intervals and shows how many fall in each. It shows counts per interval, not exact values.
- A box plot shows five numbers: minimum, Q1, median, Q3 and maximum. About a quarter of the data is in each of the four pieces.
- A box plot shows no mean and no count of values; a histogram shows no exact values. A claim that needs those can't be concluded.

## Prerequisites
BOTH-MATH-U08-S01-EXP-01. BOTH-MATH-U08-S02-EXP-01.

## Outline
- 0:00 Hook: a dot plot and a box plot side by side. "One of these lets you find the mean. Which one?"
- 0:20 Frequency tables, dot plots and bar charts: each dot is one data value.
- 1:00 Worked example 1 (easy): the mean from a dot plot.
- 1:50 Histograms: counts in intervals.
- 2:20 Box plots: the five-number summary and the four quarters.
- 2:50 Worked example 2 (test level): what two box plots can and can't tell you.
- 4:00 On the ACT / On the SAT.
- 4:30 Recap and practice prompt.

## Script notes
- In a dot plot, every dot is one person or thing. Three dots above "0 visits" means three students each made 0 visits.
- The mean from a dot plot: multiply each value by its number of dots, add those products, then divide by the total number of dots. Dividing by the number of columns is a different, wrong number.
- A frequency table works the same way: the frequency column is how many, not a data value.
- A histogram's bars cover intervals, such as 60 to 69. You can count how many values are in an interval or which interval holds the median, but you can't list the exact values.
- A box plot marks five numbers. Between the minimum and Q1 are about 25% of the values, between Q1 and the median about 25%, and so on. The box itself, from Q1 to Q3, holds the middle half. IQR = Q3 - Q1; range = maximum - minimum.
- Box plots of two groups say nothing about how many are in each group, and nothing about the means.
- On the ACT: 4 choices per Math question. On the SAT: displays often come with "which statement must be true" or "which can be concluded" questions, and some answers are entered. Desmos is available for the whole Math section.

## Worked examples
### Worked example 1 (easy)
On screen: A dot plot shows how many times each of 20 students visited the school library last week. Above 0 there are 3 dots, above 1 there are 8 dots, above 2 there are 5 dots, above 3 there are 3 dots, and above 4 there is 1 dot. Based on the dot plot, what is the mean number of library visits for these 20 students?
A. 1.55
B. 2
C. 4
D. 6.2
- n: 3 + 8 + 5 + 3 + 1 = 20 students.
- Sum of value x frequency: 0 x 3 + 1 x 8 + 2 x 5 + 3 x 3 + 4 x 1 = 0 + 8 + 10 + 9 + 4 = 31.
- Mean: 31 / 20 = 1.55.
- Answer: A (1.55).
- B: 2 is the mean of the column labels 0, 1, 2, 3, 4, ignoring how many dots each has. C: 4 is the mean of the frequencies, 20 / 5. D: 6.2 divides the correct sum, 31, by the 5 columns instead of the 20 students.

### Worked example 2 (test level)
On screen: Box plots summarize the test scores of two classes. Class P: minimum 55, Q1 68, median 76, Q3 84, maximum 97. Class Q: minimum 60, Q1 70, median 74, Q3 79, maximum 90. Which statement must be true?
A. Class P has more students than Class Q.
B. The mean score of Class P is greater than the mean score of Class Q.
C. The interquartile range of Class P's scores is greater than the interquartile range of Class Q's scores.
D. Every student in Class P scored higher than every student in Class Q.
- IQR of Class P: 84 - 68 = 16.
- IQR of Class Q: 79 - 70 = 9.
- 16 > 9, so C must be true.
- Answer: C (Class P's IQR is greater).
- A: a box plot doesn't show how many values it summarizes. B: a box plot shows the median, not the mean; Class P's higher median doesn't fix its mean. D: Class P's minimum, 55, is below Class Q's minimum, 60, so some Class P student scored lower than some Class Q student.

## Traps to call out
- `ignored_frequency` at 1:00: choices B, C and D in worked example 1 compute with the wrong column or the wrong count.
- `claim_beyond_display` at 2:50: choices A, B and D in worked example 2 claim a count, a mean, or a rule for every value that box plots don't show.

## Visuals
- 0:00 Blueprint grid background. Left: the library-visits dot plot from worked example 1 on an axis labeled 0 to 4. Right: Class P's box plot on an axis from 50 to 100. Ace taps the dot plot, nonverbal.
- 0:20 The dot plot with one dot lit up and a small student icon beside it: "1 dot = 1 student".
- 1:00 Worked example 1 card with the dot plot (3, 8, 5, 3 and 1 dots above 0, 1, 2, 3, 4) and choices A to D. Under each column, "value x dots": 0, 8, 10, 9, 4, summing to 31. "31 / 20 = 1.55". A highlighted.
- 1:50 A histogram of 30 daily high temperatures (the practice prompt data, without the question): bars over 50 to 59 (height 4), 60 to 69 (height 9), 70 to 79 (height 12) and 80 to 89 (height 5). Caption: "counts in intervals, no exact values".
- 2:20 Class P's box plot with its five numbers labeled and "25%" written in each of the four pieces.
- 2:50 Worked example 2 card with both box plots stacked on one axis from 50 to 100, using the five numbers above. Brackets on each box: "IQR 16" and "IQR 9". C highlighted. Red labels: A "no counts", B "no means", D "55 < 60".
- 4:00 Two-column card: "On the ACT: 4 choices" | "On the SAT: 'must be true' questions; Desmos for all of Math".
- 4:30 Recap card: "Dots and tables: weight by frequency. Histograms: intervals. Box plots: five numbers, four quarters. Don't claim what isn't shown." Practice prompt card.

## Desmos segment
None.

## Practice prompt
A histogram shows the daily high temperatures, in degrees Fahrenheit, for 30 days. Its bars are: 50 to 59 degrees, 4 days; 60 to 69 degrees, 9 days; 70 to 79 degrees, 12 days; 80 to 89 degrees, 5 days. On how many of the days was the high temperature at least 70 degrees? (Enter your answer.)
Answer: 17. "At least 70" covers the last two bars: 12 + 5 = 17. Check: 4 + 9 + 12 + 5 = 30 days in all.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
