---
video_id: ACT-MATH-U01-S01-EXP-01
title: Number properties: factors, multiples and primes
type: EXP
test: ACT
section: MATH
unit_id: ACT-MATH-U01
skill_ids: [ACT-MATH-U01-S01]
target_minutes: 5
priority: 2
visual_style: blueprint-lab
---

## Goal
The student can write a prime factorization with a factor tree, use it to find a GCF or LCM, and count the positive factors of a number.

## Concepts
- A prime is a whole number greater than 1 with exactly two factors, 1 and itself. 1 is not prime, because it has only one factor.
- A factor tree splits a number into factor pairs until every branch ends in a prime. The primes at the ends are the prime factorization.
- GCF (greatest common factor): take each prime the numbers share, at its smallest power.
- LCM (least common multiple): take every prime that appears, at its largest power.
- Counting factors: add 1 to each exponent in the prime factorization, then multiply.

## Prerequisites
None.

## Outline
- 0:00 Hook: four ways to write 180 as a product. "All four equal 180. Only one is a prime factorization."
- 0:20 Primes, and why 1 is not one.
- 0:50 Factor trees.
- 1:20 Worked example 1 (easy): the prime factorization of 180.
- 2:10 GCF uses the smallest powers, LCM the largest.
- 2:50 Worked example 2 (test level): an LCM from prime factorizations.
- 3:50 Counting factors: add 1 to each exponent.
- 4:30 Recap and practice prompt.

## Script notes
- A factor of a number divides it with no remainder. A multiple of a number is that number times a whole number. 6 is a factor of 18; 18 is a multiple of 6.
- A prime has exactly two factors: 1 and itself. 2, 3, 5, 7, 11 are prime. 2 is the only even prime. 1 has only one factor (1), so it is not prime. If 1 counted, a number could be factored as 1 x 1 x 1 x ... forever, and factorizations would stop being unique.
- A factor tree: write 180, branch it into 18 x 10, branch 18 into 2 x 9 and 9 into 3 x 3, branch 10 into 2 x 5. Stop when every end is prime. Collect the ends: 2 x 2 x 3 x 3 x 5 = 2^2 x 3^2 x 5. Any first split gives the same primes.
- GCF: the biggest number that divides both. In prime form, a shared prime can only be used as many times as the number with fewer copies has, so take the smallest power.
- LCM: the smallest number both divide into. It must contain every prime of each number, as many times as the number with more copies has, so take the largest power.
- Sense check: the GCF is never bigger than the smaller number, and the LCM is never smaller than the larger number.
- Counting factors: every factor of 2^3 x 5 uses 2 zero to three times (4 options) and 5 zero or one time (2 options), so it has 4 x 2 = 8 factors. That is why you add 1 to each exponent: the extra option is using that prime zero times.
- On the ACT: 4 choices per Math question, and factorization choices are often all equal to the number, so check that every factor is prime.

## Worked examples
### Worked example 1 (easy)
On screen: Which of the following is the prime factorization of 180?
A. 2^2 x 3^2 x 5
B. 1 x 2^2 x 3^2 x 5
C. 2^2 x 3 x 15
D. 4 x 9 x 5
- Factor tree: 180 = 18 x 10 = (2 x 9) x (2 x 5) = 2 x 3 x 3 x 2 x 5.
- Group the primes: 2^2 x 3^2 x 5.
- Check: 4 x 9 x 5 = 180.
- Answer: A (2^2 x 3^2 x 5).
- B: includes 1, which is not prime. C: 15 is not prime (15 = 3 x 5). D: 4 and 9 are not prime. Every choice equals 180, so the test is whether each factor is prime.

### Worked example 2 (test level)
On screen: The positive integers a and b have prime factorizations a = 2^3 x 3 x 5^2 and b = 2^2 x 3^3 x 5. Which of the following is the least common multiple of a and b?
A. 2^2 x 3 x 5
B. 2^3 x 3^3 x 5
C. 2^3 x 3^3 x 5^2
D. 2^5 x 3^4 x 5^3
- LCM: every prime at its largest power. 2: larger power is 2^3. 3: larger power is 3^3. 5: larger power is 5^2.
- LCM = 2^3 x 3^3 x 5^2 = 8 x 27 x 25 = 5400.
- Check: a = 600 and b = 540. 5400 / 600 = 9 and 5400 / 540 = 10, both whole numbers.
- Answer: C (2^3 x 3^3 x 5^2).
- A: the GCF (smallest powers), 60. B: uses 5 at its smallest power, giving 1080, which 600 does not divide into. D: adds the exponents, which is a x b = 324,000, a common multiple but not the least.

## Traps to call out
- `gcf_lcm_swap` at 2:50: choice A in worked example 2 is the GCF, built for students who take the smallest powers when the LCM was asked for.
- `factor_count_error` at 3:50: counting the factors of 2^3 x 5 as 3 x 1 = 3 instead of 4 x 2 = 8, forgetting to add 1 to each exponent.

## Visuals
- 0:00 Blueprint grid background. Four cards, each equal to 180: "2^2 x 3^2 x 5", "1 x 2^2 x 3^2 x 5", "2^2 x 3 x 15", "4 x 9 x 5". Ace looks from card to card, nonverbal.
- 0:20 Number strip 1 to 12 with the primes 2, 3, 5, 7, 11 glowing. 1 is greyed out with the label "one factor only".
- 0:50 A factor tree for 180: 180 to 18 and 10; 18 to 2 and 9; 9 to 3 and 3; 10 to 2 and 5. The prime ends are circled.
- 1:20 Worked example 1 card with choices A to D; A highlighted; red labels "1 is not prime", "15 = 3 x 5", "4 and 9 are not prime" on B, C, D.
- 2:10 Two-row table: a = 2^3 x 3 x 5^2 and b = 2^2 x 3^3 x 5, with each prime in its own column. The smaller power in each column glows blue ("GCF"), the larger glows orange ("LCM").
- 2:50 Worked example 2 card; the orange powers drop down to form 2^3 x 3^3 x 5^2 = 5400; C highlighted.
- 3:50 Counting card: "2^3 x 5: (3 + 1)(1 + 1) = 8", with the 8 factors 1, 2, 4, 5, 8, 10, 20, 40 listed below.
- 4:30 Recap card: "Primes: exactly two factors. GCF: smallest powers. LCM: largest powers. Factors: add 1 to each exponent, multiply." Then the practice prompt card.

## Desmos segment
None.

## Practice prompt
How many positive factors does 252 have?
Answer: 18. Prime factorization: 252 = 4 x 63 = 2^2 x 3^2 x 7. Add 1 to each exponent and multiply: (2 + 1)(2 + 1)(1 + 1) = 3 x 3 x 2 = 18. Multiplying the exponents (2 x 2 x 1 = 4) or counting the primes (3) misses the extra option of using a prime zero times.

## Accuracy checklist
- [ ] Every number and answer checked by two independent solves
- [ ] Matches the course map skill definition
- [ ] Timing and test facts match the official sources (for STRAT videos)
- [ ] No em dashes in on-screen text
