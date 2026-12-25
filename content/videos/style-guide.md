# Video style guide

This is the look of every Aptora lesson video. Rahbe set it on Dec 24, 2026 from five finished videos he made (the ACT section overviews for Math, English, Reading, Science and Writing). The numbers below were measured from those files. Where the reference videos do not show something, this guide says so.

A spec's `visual_style` field no longer picks the look. Every video uses this one style, and the accent colour comes from the section (see "Accent colour").

## 1. Format

| Setting | Value |
|---|---|
| Size | 1920 x 1080, 30 frames a second |
| Video | H.264 |
| Audio | AAC, mono, 48 kHz |
| File size | about 3.2 MB a minute (the reference files are 430 kbps in total) |
| File name | the video ID, for example `ACT-MATH-U00-S01-EXP-01.mp4` |
| Thumbnail | 1280 x 720 PNG, same name with `_thumbnail` |

## 2. Colours

| Use | Colour |
|---|---|
| Background, the whole frame, flat | `#0B111F` |
| Cards, callouts, answer options | `#141C2E` |
| Main text | white |
| Small labels and quiet chips | slate grey, about `#94A3B8` |
| Ace | the official rig, brand blue `#3478F6`. Never recoloured |

### Accent colour

One accent per video, set by the section. It is used for the bar beside the scene title, the top edge of stat cards, big numbers, the left edge of callouts, small uppercase labels, chips that matter, chart bars and the highlighted part of a formula.

| Section | Accent |
|---|---|
| Math | gold `#FBBF24` |
| English | sky blue `#38BDF8` |
| Reading | green `#34D399` |
| Science | violet `#A78BFA` |
| Writing | pink `#F472B6` |
| SAT Reading and Writing | not in the reference videos. Use sky blue until Rahbe confirms |

Grey (`#94A3B8` on a slate fill) marks the minor part of a split, for example the 20% block in a three way bar.

## 3. Type

Inter throughout, from the Aptora studio fonts.

| Element | Weight | Size at 1080p |
|---|---|---|
| Hook lines | Inter Display Bold | about 64 px |
| Scene title | Inter Bold | about 44 px |
| Big numbers on stat cards and clocks | Inter Display Bold | about 80 px |
| Callout body | Inter Medium | about 34 px |
| Card labels, chips | Inter Medium | 24 to 28 px |
| Small uppercase labels | Inter Bold, wide letter spacing, accent colour | about 22 px |
| Formulas | math italic for letters, for example `Composite = (E + M + R) / 3` set as a fraction | about 40 px |

Nothing on screen is smaller than 22 px. No em dashes in on-screen text.

## 4. Layout

- **Scene title:** top left of the content block. A short accent bar (8 px wide), then the title in white. Short noun phrases: "By the numbers", "How it's built", "What it tests", "How it's scored", "Your pace plan", "Two rules of thumb", "Pause check".
- **Content:** left and centre, between x = 100 and x = 1420. Left aligned.
- **Ace:** bottom right, about 340 px wide, centred near x = 1690, y = 710, with a soft shadow under him. He leaves the frame when a chart or table needs the full width.
- **Bottom band:** keep y = 890 to 1080 empty apart from Ace. Captions from the player sit there.
- **Quiet frame:** most of the frame stays background. One idea on screen at a time.

## 5. Building blocks

- **Hook card.** Two big lines, left of centre. Line one white, line two in the accent. Example: "45 questions." then "50 minutes." This is the opening shot. There is no title card.
- **Stat cards.** A row of up to five. Each about 248 x 190, rounded corners, accent top edge, a big accent number and a grey label under it ("Questions", "Minutes", "Seconds each").
- **Callout.** A wide card with an accent left edge, a small uppercase accent label ("TREAT EVERY QUESTION AS REAL", "RULE 1") and one white sentence.
- **Chips.** Small pills. Grey outline for side notes ("+ 4 field-test questions (unscored)"). Accent fill with dark text, or accent outline, for the point to remember ("Q25 → at least 20:00 left").
- **Category cards.** A grid of small callouts: an uppercase accent name and one grey line of examples.
- **Charts.** Accent bars on the plain background, thin grey axes, small grey axis labels, a white dashed line for a trend. Segmented blocks for passages ("P1" to "P6"), with widths in proportion.
- **Clock.** Big white digits ("42:22") with a small grey "time left" under them, beside a question number line.
- **Formula.** Centred in the content block, with the letter being discussed in the accent colour.
- **Pause check.** A question, four options A to D as slim cards, and a countdown ring in the accent colour with the seconds in the middle. The answer is revealed in the lesson, not in the video.
- **Up next.** A small uppercase accent "UP NEXT", then one white line, centred. Ace waves.

## 6. Motion

- Elements appear one at a time, as the narration reaches them. A row of stat cards starts with the ones mentioned so far and grows.
- What is already on screen stays put. The new element, or the part being discussed, takes the accent.
- A scene clears when the topic changes, and the scene title changes with it.
- Ace reacts, he does not perform: happy at the hook and at "Up next", neutral while listening, pointing at the one element that matters most, at most one celebration per video. He stays nonverbal.

## 7. Captions are optional

The reference videos have captions drawn into the picture (white text in a dark rounded box at the bottom). Lesson videos do not.

- **Nothing is burned in.** No caption text in the picture.
- **Every video ships with a caption file** (`<video_id>.vtt`) made from the narration script, uploaded to the host as the English text track. The student turns captions on or off in the player.
- **Two lines at most** per caption, about 42 characters a line.
- The narration tool writes this file next to the audio, timed to each spoken segment.

## 8. Thumbnail

Same background. On the left, an accent bar and two lines of white Inter Bold with the section word in the accent colour ("ACT **Math** / Explained"). On the right, Ace waving, large, with a faint blue glow behind him.

## 9. What the reference does not show

All five reference videos are section overviews. They show no worked problem, no Desmos screen, no reading passage and no science figure. Use the same colours, type and building blocks for those: the problem or passage sits in a card, steps build one at a time, and the line being discussed takes the accent. Make one sample of each of these for Rahbe to approve before making them in bulk:

- a worked math problem with steps
- a Desmos segment
- an English question with an underlined part
- a reading passage with a highlighted line
- a science graph or table
