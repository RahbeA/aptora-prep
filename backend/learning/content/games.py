"""Game catalog. Round content lives in the front end (frontend/src/content/games.ts); the server records
scores against these slugs and nothing else.

GAMES = [(slug, name, category, description, skill slug, difficulty 1-3, lucide icon)]
"""

# Display order: the three launch games (LAUNCH_PLAN §1.6) first, the rest as before.
GAMES = [
    ("a-or-b", "A or B", "Quick", "Two sentences, one is written correctly. Get as many as you can in 60 seconds.",
     "sat-boundaries", 1, "split"),
    ("beat-ace", "Beat Ace", "Quick", "Ace shows his work and gets it wrong. Find the answer, then name his mistake.",
     "sat-linear-equations", 2, "swords"),
    ("kart-race", "Kart Race", "Arcade", "Every answer is a lane. Pick the right gate to take the lead.",
     "sat-linear-equations", 2, "flag"),
    ("comma-splice-sprint", "Comma Splice Sprint", "Grammar", "Is it a correct sentence or a comma splice? Decide fast.",
     "sat-boundaries", 2, "quote"),
    ("transition-match", "Transition Match", "Transitions", "Pick the transition that fits the two sentences.",
     "sat-transitions", 2, "arrow-right-left"),
    ("context-clues", "Context Clues", "Vocabulary", "Choose the word that fits the clue in one sentence.",
     "sat-words-in-context", 1, "book-a"),
    ("percent-blitz", "Percent Blitz", "Mental math", "Discounts, markups and percent change without a calculator.",
     "sat-percentages", 2, "percent"),
    ("cancel-out", "Cancel Out", "Equations", "Pick the multiplier that eliminates a variable.",
     "sat-systems", 2, "divide"),
    ("tower-defense", "Tower Defense", "Arcade", "Three mistakes are coming for the base. Right answers power your towers.",
     "sat-linear-equations", 2, "castle"),
    ("boat-race", "Boat Race", "Arcade", "Race Riley to the buoy. Right answers speed your boat up.",
     "sat-linear-equations", 1, "sailboat"),
    ("boss-level", "Boss Level", "Arcade", "Three hearts, six hits. Beat the Sign Snatcher in a unit review.",
     "sat-linear-equations", 3, "swords"),
    ("speed-sprint", "Speed Sprint", "Quick", "Questions get harder every three you clear. See how far you get in 90 seconds.",
     "sat-linear-equations", 2, "zap"),
    ("trap-hunter", "Trap Hunter", "Quick", "Eight pieces of wrong work. Name the mistake in each one.",
     "sat-linear-equations", 2, "search"),
]

# What each game card shows as its skill area. The skill slugs above are legacy (most say "sat-linear-equations"),
# so the label comes from the course-map skills each game covers instead: content/course-map/interactives.csv
# skill_ids, and frontend/src/games/skills.ts for what a round reports. Keep them in step when a game changes.
SKILL_AREAS = {
    "a-or-b": "Grammar and punctuation",  # 31 grammar skills (games/quick.ts GRAMMAR_*, games/grammarBank.ts)
    "beat-ace": "Linear equation traps",  # BOTH-MATH-U01-S01, U04-S01: name Ace's mistake
    "kart-race": "Linear equations",  # BOTH-MATH-U01-S01, U04-S01
    "comma-splice-sprint": "Sentence boundaries",  # BOTH-ENG-U02, U03-S03
    "transition-match": "Transitions",  # BOTH-ENG-U01-S01
    "context-clues": "Words in context",  # BOTH-READ-U02-S01
    "percent-blitz": "Percents and percent change",  # BOTH-MATH-U07-S04, S05
    "cancel-out": "Systems of equations",  # BOTH-MATH-U03-S01
    "tower-defense": "Linear equations",
    "boat-race": "Linear equations",
    "boss-level": "Unit reviews",  # one review per English, Math and Reading unit (games/bossUnits.ts, bossBank.ts)
    "speed-sprint": "Linear equations",
    "trap-hunter": "Linear equation traps",
}

# The daily challenge rotates through this fixed order (the catalog's order before the launch games moved first),
# so reordering GAMES for display never changes which game is today's pick.
DAILY_ROTATION = (
    "comma-splice-sprint",
    "transition-match",
    "context-clues",
    "percent-blitz",
    "cancel-out",
    "tower-defense",
    "kart-race",
    "boat-race",
    "boss-level",
    "a-or-b",
    "beat-ace",
    "speed-sprint",
    "trap-hunter",
)

ROUND_SECONDS = 60  # study time logged for a round when the client doesn't send `seconds`
MAX_ROUND_SECONDS = 240  # the most study time one round can log, unless the game is listed below
# slug -> a longer limit, for games whose rounds really take longer (arcade games run several minutes)
GAME_MAX_SECONDS = {"tower-defense": 900, "boss-level": 600, "kart-race": 420, "boat-race": 300, "speed-sprint": 300,
                    "beat-ace": 600, "trap-hunter": 600}
MAX_POINTS_PER_ANSWER = 400  # 100 × the ×4 streak multiplier

# Ace's Obby: 29 coins on the course plus 5 per flag, and a 60 second run covers the course about four times.
OBBY_MAX_COINS = 150

# Which subject each game practices, to put a student's weaker subject first on the Games page and in the daily
# pick (progress.weak_subject). Boss Level reviews units from every section, so it belongs to neither.
SUBJECTS = {
    "a-or-b": "english", "comma-splice-sprint": "english", "transition-match": "english", "context-clues": "english",
    "beat-ace": "math", "kart-race": "math", "percent-blitz": "math", "cancel-out": "math", "tower-defense": "math",
    "boat-race": "math", "speed-sprint": "math", "trap-hunter": "math",
    "boss-level": None,
}
