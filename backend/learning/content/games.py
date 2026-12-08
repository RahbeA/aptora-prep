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
]

ROUND_SECONDS = 60  # study time logged for a round when the client doesn't send `seconds`
MAX_ROUND_SECONDS = 240  # the most study time one round can log, unless the game is listed below
GAME_MAX_SECONDS = {}  # slug -> a longer limit, for games whose rounds really take longer
MAX_POINTS_PER_ANSWER = 400  # 100 × the ×4 streak multiplier
