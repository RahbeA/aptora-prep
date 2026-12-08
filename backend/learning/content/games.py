"""Game catalog. Round content lives in the front end (frontend/src/content/games.ts); the server records
scores against these slugs and nothing else.

GAMES = [(slug, name, category, description, skill slug, difficulty 1-3, lucide icon)]
"""

GAMES = [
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
    ("kart-race", "Kart Race", "Arcade", "Every answer is a lane. Pick the right gate to take the lead.",
     "sat-linear-equations", 2, "flag"),
    ("boat-race", "Boat Race", "Arcade", "Race Riley to the buoy. Right answers speed your boat up.",
     "sat-linear-equations", 1, "sailboat"),
    ("boss-level", "Boss Level", "Arcade", "Three hearts, six hits. Beat the Sign Snatcher and take your minus signs back.",
     "sat-linear-equations", 3, "swords"),
    ("a-or-b", "A or B", "Quick", "Two answers, one is right. Get as many as you can in 60 seconds.",
     "sat-linear-equations", 1, "split"),
    ("beat-ace", "Beat Ace", "Quick", "Ace shows his work and gets it wrong. Find the answer, then name his mistake.",
     "sat-linear-equations", 2, "swords"),
    ("speed-sprint", "Speed Sprint", "Quick", "Questions get harder every three you clear. See how far you get in 90 seconds.",
     "sat-linear-equations", 2, "zap"),
    ("trap-hunter", "Trap Hunter", "Quick", "Eight pieces of wrong work. Name the mistake in each one.",
     "sat-linear-equations", 2, "search"),
]

ROUND_SECONDS = 60  # study time logged for a round when the client doesn't send `seconds`
MAX_ROUND_SECONDS = 240  # the most study time one round can log, unless the game is listed below
# slug -> a longer limit, for games whose rounds really take longer (arcade games run several minutes)
GAME_MAX_SECONDS = {"tower-defense": 900, "boss-level": 600, "kart-race": 420, "boat-race": 300, "speed-sprint": 300,
                    "beat-ace": 600, "trap-hunter": 600}
MAX_POINTS_PER_ANSWER = 400  # 100 × the ×4 streak multiplier

# Ace's Obby: 29 coins on the course plus 5 per flag, and a 60 second run covers the course about four times.
OBBY_MAX_COINS = 150

# Practice bank questions a quick game may use: short, plain multiple choice in the game's skill, never from a
# diagnostic or a full-length form. Game answers are in the browser, so only practice questions qualify.
BANK_MAX_PROMPT = 90
BANK_LIMIT = 40
