"""Build the course-map CSVs from map_data.py and the question bank.

Usage:
    python3 -I content/course-map/build_map.py --db <path to a loaded sqlite copy>

Reads questions (read-only) from a fully loaded local database, assigns every
question one course-map skill, then writes:
    course-map.csv, prerequisites.csv, skill-crosswalk.csv, subskill-crosswalk.csv,
    question-skill-map.csv

Skill IDs come from map_data.py. Lesson slugs are kept from an existing
course-map.csv so they never change once written.
"""

import argparse
import collections
import csv
import os
import re
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_data  # noqa: E402

COLUMNS = [
    "skill_id", "test", "section", "unit_id", "unit_title", "skill_title", "official_category",
    "official_source", "question_count_act_forms", "has_questions", "lesson_slug", "priority",
]

B, A = "BOTH-MATH-", "ACT-MATH-"
BE, AE = "BOTH-ENG-", "ACT-ENG-"
BR, AR = "BOTH-READ-", "ACT-READ-"

# subskill_code -> ([(regex, skill_id), ...], default skill_id).
# Rules run on the lowercased stem, choices and explanation; first match wins.
RULES = {
    # ---- English: Production of Writing
    "rhet.add_delete": ([(r"counter|objection|opposing", AE + "U01-S05")], AE + "U01-S01"),
    "rhet.support": ([(r"counter|objection|opposing", AE + "U01-S05")], AE + "U01-S02"),
    "rhet.purpose": ([(r"(this|the underlined|which) (word|phrase|sentence|detail|clause)[^?]*(purpose|function|serve|in order to)", AE + "U01-S03")], AE + "U01-S04"),
    "rhet.placement": ([(r"new paragraph|divide|paragraph break|split", AE + "U02-S04"),
                        (r"paragraph \d+ should be placed|order of the paragraphs|paragraphs? (most )?logical order", AE + "U02-S06")], AE + "U02-S01"),
    "rhet.intro_conclusion": ([(r"transition", AE + "U02-S05"),
                               (r"conclu|\bends?\b|ending|close|closing|final sentence", AE + "U02-S03")], AE + "U02-S02"),
    "trans.logic": ([(r"transition (from|between) (the )?(preceding|previous) paragraph|link(s)? the (two )?paragraphs", AE + "U02-S05")], BE + "U01-S01"),
    # ---- English: Knowledge of Language
    "lang.concision": ([(r"redundan|repeat|already (says|states|stated|said|means|implies)|says the same", AE + "U03-S02")], AE + "U03-S01"),
    "lang.precision": ([], AE + "U03-S03"),
    "lang.tone": ([], AE + "U03-S04"),
    # ---- English: Conventions
    "punct.comma": ([
        (r"not essential|nonessential|non-essential|renames|extra (information|example|detail)|appositive|interrupt|set off", BE + "U03-S03"),
        (r"essential|restrictive|identifies which", BE + "U03-S04"),
        (r"introductory|opening (phrase|clause|element)", BE + "U03-S01"),
        (r"series|list", BE + "U03-S02"),
        (r"independent clause|two complete|joins two|comma splice", BE + "U02-S05"),
    ], BE + "U03-S05"),
    "punct.semicolon_colon": ([
        (r"series|list[^.]*semicolon|semicolons? (separate|between) (the )?items", BE + "U03-S02"),
        (r"\bcolon\b(?![^.]*semicolon)", BE + "U02-S04"),
    ], BE + "U02-S03"),
    "punct.dash_paren": ([], BE + "U03-S06"),
    "punct.apostrophe": ([(r"\bits\b|it's|\btheir\b|they're|\bwhose\b|who's|\byour\b|you're", BE + "U06-S03")], BE + "U06-S02"),
    "sent.boundaries": ([
        (r"splice|run-on|run on|run together|runs together|fused", BE + "U02-S02"),
        (r"fragment|main verb|no main clause|not a complete sentence|incomplete", BE + "U02-S01"),
        (r"subordinat|coordinat", BE + "U02-S07"),
    ], BE + "U02-S01"),
    "sent.modifiers": ([(r"adverb|adjective", AE + "U04-S06")], BE + "U06-S01"),
    "sent.parallelism": ([], AE + "U04-S01"),
    "usage.sv_agreement": ([], BE + "U04-S01"),
    "usage.verb_tense": ([
        (r"subjunctive|conditional|\bmood\b|if (i|he|she|it) were", AE + "U04-S02"),
        (r"past participle|irregular|would of|could of|should of", AE + "U04-S03"),
        (r"passive|active voice", AE + "U04-S04"),
        (r"gerund|infinitive|participle|main verb|fragment|-ing form", BE + "U05-S02"),
    ], BE + "U05-S01"),
    "usage.pronoun": ([
        (r"it's|they're|you're|who's|contraction", BE + "U06-S03"),
        (r"\bwhom\b|\bcase\b|object pronoun|subject pronoun|objective|reflexive|myself|himself|herself|themselves", AE + "U04-S09"),
        (r"ambiguous|unclear|vague|could refer", AE + "U04-S10"),
        (r"\bwhich\b[^.]*(person|people)|relative pronoun|who for|which for", AE + "U04-S11"),
        (r"\byou\b[^.]*\bone\b|shift[^.]*person|second person|first person", AE + "U04-S04"),
    ], BE + "U04-S02"),
    "usage.idiom": ([
        (r"confus|\bthan\b[^.]*\bthen\b|\bthen\b[^.]*\bthan\b|affect|effect|accept|except|lose|loose|principal|principle", AE + "U04-S08"),
        (r"comparative|superlative|\bmore\b[^.]*\bmost\b|\bmost\b[^.]*\bmore\b", AE + "U04-S05"),
    ], AE + "U04-S07"),
    # ---- Math
    "ies.mean": ([], B + "U08-S01"),
    "sp.stats": ([
        (r"box plot|histogram|stem-and-leaf|dot plot|bar graph|circle graph|frequency table", B + "U08-S03"),
        (r"scatter|best fit|regression|line of fit", B + "U08-S04"),
        (r"two-way|row|column total", B + "U08-S05"),
        (r"margin of error|sample|survey|random", B + "U08-S06"),
        (r"standard deviation|\brange\b|spread|outlier|interquartile", B + "U08-S02"),
        (r"normal distribution|normally distributed|bell", A + "U05-S05"),
    ], B + "U08-S01"),
    "sp.counting": ([
        (r"table below shows[^?]*probability|probability[^?]*table", B + "U09-S02"),
        (r"venn|\bboth\b|neither", A + "U05-S01"),
        (r"permutation|combination|arrange|choose|committee|order (does not|doesn't) matter|groups? of \d|\bnpr\b|\bncr\b|c\(", A + "U05-S02"),
    ], A + "U05-S01"),
    "sp.probability": ([
        (r"expected value|expected (number|amount|payout|winnings)", A + "U05-S04"),
        (r"given that|conditional|of those who|of the [a-z ]+ who|if [^.?]* (is|was) (chosen|selected)[^.?]* what is the probability", B + "U09-S02"),
        (r"two-way", B + "U09-S02"),
        (r"\band then\b|independent|without replacement|with replacement|\bboth\b|\beither\b|\bnot\b|complement|at least|in a row|twice|two (cards|marbles|coins|dice)", A + "U05-S03"),
    ], B + "U09-S01"),
    # Simple interest and commission are one-step percents; sale-then-tax is successive change.
    "ies.percent": ([
        (r"simple (annual )?interest|commission", B + "U07-S04"),
        (r"increase|decrease|discount|% off|percent off|marks? up|markup|percent change|sales tax", B + "U07-S05"),
    ], B + "U07-S04"),
    # Only true unit conversions go to U07-S03.
    "ies.ratio_rate": ([
        (r"\(note: ?1 |convert|what is this speed in", B + "U07-S03"),
        (r"at this rate|recipe|serves \d+ people", B + "U07-S01"),
        (r"average speed|per item|unit price|\brate\b|per hour|per minute|per day|speed|mph|each hour|work together", B + "U07-S02"),
    ], B + "U07-S01"),
    "ies.area_perimeter": ([
        (r"volume|cubic|surface area", B + "U10-S07"),
        (r"circle|radius|diameter|circumference", B + "U11-S01"),
    ], B + "U10-S06"),
    "ies.arith": ([], A + "U01-S02"),
    "nq.number": ([], A + "U01-S01"),
    "nq.complex": ([], A + "U01-S05"),
    "nq.matrix": ([], A + "U01-S06"),
    "nq.vectors": ([], A + "U01-S07"),
    "nq.radicals_exponents": ([
        (r"scientific notation|× ?10\^|x ?10\^|×10", A + "U01-S04"),
        (r"irrational|rational number", A + "U01-S03"),
        (r"radical|root|√|\^\(1/|\^\(\d/\d\)|fractional exponent|rational exponent|\^\(?\d+/\d", B + "U04-S05"),
    ], B + "U04-S04"),
    "alg.expressions": ([
        (r"absolute value|\|x", B + "U01-S06"),
        (r"√\(|radical equation|extraneous", B + "U06-S05"),
        (r"remainder|synthetic division|divided by \(?x", A + "U02-S07"),
        (r"binomial theorem|coefficient of the", A + "U02-S10"),
        (r"rational expression|undefined|simplif[^.]*fraction|common denominator", B + "U04-S06"),
        (r"factor", B + "U04-S03"),
        (r"solve for|in terms of", B + "U01-S05"),
        (r"\)\s*\(|product|expand|multiply|squared", B + "U04-S02"),
        (r"exponent|\^", B + "U04-S04"),
    ], B + "U04-S01"),
    "alg.linear": ([
        (r"absolute value|\|", B + "U01-S06"),
        (r"parallel|perpendicular", B + "U02-S04"),
        (r"slope[^.?]*(represent|mean|interpret|context)|y-intercept[^.?]*(represent|mean)|(represent|meaning) of the (slope|y-intercept)", B + "U02-S05"),
        (r"what is the slope|slope of the line", B + "U02-S01"),
        (r"equation of (the|a) line|line (that )?passes through|line through", B + "U02-S03"),
        (r"slope", B + "U02-S01"),
        (r"intercept|graph", B + "U02-S02"),
        (r"inequalit|<|>|≤|≥|at least|at most|no more than", B + "U01-S03"),
        (r"no solution|infinitely many", B + "U01-S02"),
        (r"cost|each|per |total|charges|represents|which equation", B + "U01-S04"),
    ], B + "U01-S01"),
    "alg.systems": ([
        (r"inequalit|≤|≥", B + "U03-S04"),
        (r"no solution|infinitely many|no real", B + "U03-S02"),
        (r"x\^2|x²|parabola|quadratic|circle", B + "U03-S05"),
        (r"tickets|cost|total|each|sold|bought|how many|price|\$", B + "U03-S03"),
        (r"matri", A + "U01-S06"),
    ], B + "U03-S01"),
    "alg.quadratic": ([
        (r"discriminant|how many (real |distinct )?(solutions|roots|zeros)|no real|complex (solution|root)", B + "U05-S02"),
        (r"complet\w* the square", B + "U05-S03"),
        (r"vertex|maximum|minimum|axis of symmetry", B + "U05-S04"),
        (r"quadratic formula", B + "U05-S02"),
        (r"inequalit|<|>", A + "U02-S09"),
    ], B + "U05-S01"),
    "fun.evaluate": ([
        (r"f\(g\(|g\(f\(|∘|composit|\(f ?o ?g\)", A + "U02-S02"),
        (r"inverse", A + "U02-S03"),
        (r"domain|range", A + "U02-S01"),
        (r"piecewise|if x ?<|if x ?≥|if x ?>|if x ?≤", A + "U02-S05"),
    ], B + "U06-S01"),
    "fun.graphs": ([
        (r"vertex of the parabola|vertex of the graph", B + "U05-S04"),
        (r"shift|translat|reflect|transformation|stretch|compress|g\(x\) ?= ?f\(", B + "U06-S06"),
        (r"asymptote", A + "U02-S08"),
        (r"domain|range", A + "U02-S01"),
        (r"piecewise", A + "U02-S05"),
        (r"zero|x-intercept|root|degree|factor|polynomial", B + "U06-S04"),
    ], B + "U06-S07"),
    "fun.exp_log": ([
        (r"\blog|\bln\b", A + "U02-S04"),
        (r"value of x satisfies the equation \d+\^", A + "U02-S04"),
        (r"linear[^.]*exponential|exponential[^.]*linear", B + "U06-S03"),
    ], B + "U06-S02"),
    "fun.inverse": ([], A + "U02-S03"),
    "fun.sequences": ([], A + "U02-S06"),
    "fun.trig": ([
        (r"law of (sines|cosines)", A + "U03-S03"),
        (r"amplitude|period|midline|graph", A + "U03-S01"),
        (r"identit|sin\^2|sin²|cos\^2|cos²|sin\(a ?\+|cos\(a ?\+", A + "U03-S02"),
        (r"\bsec\b|\bcsc\b|\bcot\b|secant|cosecant|cotangent|solutions? (of|to) the equation|solve", A + "U03-S04"),
    ], B + "U11-S03"),
    "geo.trig_right": ([(r"law of (sines|cosines)", A + "U03-S03")], B + "U10-S05"),
    "geo.triangles": ([
        (r"polygon|pentagon|hexagon|octagon|interior angles", A + "U04-S03"),
        (r"similar|congruent", B + "U10-S02"),
        (r"30°|60°|45°|30-60-90|45-45-90|special right|isosceles right", B + "U10-S04"),
        (r"law of (sines|cosines)|sin|cos|tan", B + "U10-S05"),
        (r"pythag|hypotenuse", B + "U10-S03"),
        (r"area|perimeter", B + "U10-S06"),
        (r"\bangle", B + "U10-S01"),
    ], B + "U10-S03"),
    "geo.circles": ([
        (r"arc length|sector|length of (the )?arc|arc", B + "U11-S02"),
        (r"inscribed|central angle|chord|tangent|secant", B + "U11-S05"),
        (r"equation|\(x ?[-−+]|x\^2|x²", B + "U11-S04"),
        (r"radian", B + "U11-S03"),
    ], B + "U11-S01"),
    "geo.coordinate": ([
        (r"reflect|rotat|translat|dilat|image of", A + "U04-S02"),
        (r"parallel|perpendicular", B + "U02-S04"),
        (r"what is the slope|slope of", B + "U02-S01"),
        (r"equation of (the|a) line", B + "U02-S03"),
        (r"area|perimeter", B + "U10-S06"),
    ], B + "U10-S09"),
    "geo.conics": ([(r"circle", B + "U11-S04")], A + "U04-S01"),
    "geo.solids": ([(r"scale|doubled|tripled|halved|factor of|times as (long|large|tall)", B + "U10-S08")], B + "U10-S07"),
    # ---- Reading
    "kid.main_idea": ([(r"(main|primary) purpose", BR + "U02-S02")], BR + "U01-S01"),
    "kid.detail": ([], BR + "U01-S02"),
    "kid.inference": ([], BR + "U01-S03"),
    "kid.sequence_cause": ([(r"cause|because|result|led to|lead to|why|reason|effect", AR + "U01-S02")], AR + "U01-S01"),
    "kid.comparison": ([], AR + "U01-S03"),
    "cs.vocab": ([(r"figurative|metaphor|simile|imagery|symboli|connot|most likely (meant|intended)|primarily (conveys|suggests|emphasizes)", AR + "U02-S03")], BR + "U02-S01"),
    "cs.function": ([(r"structure|organized|overall|as a whole|sequence of the passage", BR + "U02-S04")], BR + "U02-S03"),
    "cs.pov_tone": ([(r"tone|attitude|feel[s]? about|regard", AR + "U02-S02")], AR + "U02-S01"),
    "cs.purpose": ([], BR + "U02-S02"),
    "iki.paired": ([], BR + "U03-S01"),
    "iki.graphic": ([], BR + "U03-S02"),
    "iki.claims_evidence": ([
        (r"counter|bias|assum|weak|flaw|opinion|fact", AR + "U03-S03"),
        (r"(main|central|primary) (claim|argument)|argues that|author'?s? (claim|argument)", AR + "U03-S01"),
    ], AR + "U03-S02"),
    # ---- ACT Science (diagnostic only)
    "iod.read": ([], "ACT-SCI-U01-S01"),
    "iod.trend": ([], "ACT-SCI-U01-S02"),
    "iod.interpolate": ([(r"interpolat|between", "ACT-SCI-U01-S04")], "ACT-SCI-U01-S05"),
    "sin.design": ([(r"control", "ACT-SCI-U02-S03"), (r"variable", "ACT-SCI-U02-S02")], "ACT-SCI-U02-S01"),
    "emi.hypothesis": ([], "ACT-SCI-U03-S01"),
    "emi.combine": ([], "ACT-SCI-U01-S03"),
    # ---- SAT diagnostic codes
    "info.central_ideas": ([], BR + "U01-S01"),
    "info.inferences": ([], BR + "U01-S03"),
    "info.textual_evidence": ([(r"quotation|quote", "SAT-RW-U01-S02")], "SAT-RW-U01-S01"),
    "info.quantitative_evidence": ([], BR + "U03-S02"),
    "craft.words_in_context": ([], BR + "U02-S01"),
    "craft.text_structure": ([(r"function|underlined sentence|serves", BR + "U02-S03"), (r"structure", BR + "U02-S04")], BR + "U02-S02"),
    "craft.cross_text": ([], BR + "U03-S01"),
    "expr.transitions": ([], BE + "U01-S01"),
    "expr.rhetorical_synthesis": ([], "SAT-RW-U02-S01"),
    "conv.boundaries": ([
        (r"splice|run-on|two (complete|independent)", BE + "U02-S02"),
        (r"semicolon", BE + "U02-S03"),
        (r"colon", BE + "U02-S04"),
        (r"appositive|nonessential|extra|supplement|dash|parenthe", BE + "U03-S03"),
        (r"no punctuation|unnecessary", BE + "U03-S05"),
    ], BE + "U02-S01"),
    "conv.form_structure": ([
        (r"modif|dangl", BE + "U06-S01"),
        (r"possessive|plural|apostrophe|its|their", BE + "U06-S02"),
        (r"tense", BE + "U05-S01"),
        (r"pronoun", BE + "U04-S02"),
        (r"gerund|infinitive|participle|finite", BE + "U05-S02"),
    ], BE + "U04-S01"),
    "lin.one_var": ([], B + "U01-S01"),
    "lin.two_var": ([(r"slope|intercept|graph", B + "U02-S02")], B + "U01-S04"),
    "lin.functions": ([], B + "U02-S05"),
    "lin.systems": ([(r"no solution|infinitely", B + "U03-S02"), (r"how many|tickets|total|cost", B + "U03-S03")], B + "U03-S01"),
    "lin.inequalities": ([], B + "U01-S03"),
    "adv.equivalent_expressions": ([(r"factor", B + "U04-S03")], B + "U04-S02"),
    "adv.nonlinear_equations": ([(r"discriminant|how many", B + "U05-S02")], B + "U05-S01"),
    "adv.nonlinear_functions": ([(r"exponential|growth|decay|\^t|\^x", B + "U06-S02")], B + "U06-S07"),
    "data.ratios_rates": ([(r"\bpace\b|\brate\b|per hour|per minute|speed", B + "U07-S02")], B + "U07-S01"),
    "data.percentages": ([(r"increase|decrease|change", B + "U07-S05")], B + "U07-S04"),
    "data.one_var_data": ([(r"median|mean|average", B + "U08-S01")], B + "U08-S02"),
    "data.two_var_data": ([], B + "U08-S04"),
    "data.probability": ([(r"given|of those", B + "U09-S02")], B + "U09-S01"),
    "data.evaluating_claims": ([], B + "U08-S07"),
    "geom.area_volume": ([(r"volume|surface", B + "U10-S07")], B + "U10-S06"),
    "geom.lines_angles_triangles": ([(r"similar|congruent", B + "U10-S02")], B + "U10-S01"),
    "geom.circles": ([(r"arc|sector", B + "U11-S02"), (r"equation", B + "U11-S04")], B + "U11-S01"),
}

# Old skill slug -> new skill: used for questions with no subskill code, and for
# old skills that have no questions to vote with. Questions with codes vote instead.
OLD_SKILL_FALLBACK = {
    "act-topic-development": AE + "U01-S01",
    "act-organization": BE + "U01-S01",
    "act-concision": AE + "U03-S01",
    "act-style-tone": AE + "U03-S04",
    "act-sentence-boundaries": BE + "U02-S02",
    "act-possessives": BE + "U03-S03",
    "act-usage": BE + "U04-S01",
    "act-expressions": B + "U04-S01",
    "act-linear-graphs": B + "U02-S01",
    "act-quadratics": B + "U05-S01",
    "act-functions": B + "U06-S01",
    "act-plane-figures": B + "U10-S06",
    "act-coordinate-geometry": B + "U10-S09",
    "act-trig": B + "U10-S05",
    "act-mean": B + "U08-S01",
    "act-probability": B + "U09-S01",
    "act-main-idea": BR + "U01-S01",
    "act-sequence": AR + "U01-S01",
    "act-reading-inferences": BR + "U01-S03",
    "act-word-meaning": BR + "U02-S01",
    "act-author-purpose": BR + "U02-S02",
    "act-arguments": AR + "U03-S02",
    "act-visual-data": BR + "U03-S02",
    "act-paired-passages": BR + "U03-S01",
    "act-read-tables": "ACT-SCI-U01-S01",
    "act-read-trends": "ACT-SCI-U01-S02",
    "act-extrapolate": "ACT-SCI-U01-S05",
    "act-experimental-design": "ACT-SCI-U02-S01",
    "act-controls": "ACT-SCI-U02-S03",
    "act-hypotheses": "ACT-SCI-U03-S01",
    "act-model-predictions": "ACT-SCI-U03-S05",
    "sat-central-ideas": BR + "U01-S01",
    "sat-inferences": BR + "U01-S03",
    "sat-command-of-evidence": "SAT-RW-U01-S01",
    "sat-quant-evidence": BR + "U03-S02",
    "sat-words-in-context": BR + "U02-S01",
    "sat-text-structure-purpose": BR + "U02-S02",
    "sat-cross-text": BR + "U03-S01",
    "sat-transitions": BE + "U01-S01",
    "sat-rhetorical-synthesis": "SAT-RW-U02-S01",
    "sat-boundaries": BE + "U02-S01",
    "sat-form-structure-sense": BE + "U04-S01",
    "sat-linear-equations": B + "U01-S01",
    "sat-linear-two-var": B + "U01-S04",
    "sat-linear-functions": B + "U02-S05",
    "sat-systems": B + "U03-S01",
    "sat-linear-inequalities": B + "U01-S03",
    "sat-equivalent-expressions": B + "U04-S02",
    "sat-quadratics": B + "U05-S01",
    "sat-nonlinear-functions": B + "U06-S07",
    "sat-ratios-rates": B + "U07-S01",
    "sat-percentages": B + "U07-S04",
    "sat-one-var-data": B + "U08-S01",
    "sat-two-var-data": B + "U08-S04",
    "sat-probability": B + "U09-S01",
    "sat-inference": B + "U08-S06",
    "sat-stat-claims": B + "U08-S07",
    "sat-area-volume": B + "U10-S06",
    "sat-lines-angles": B + "U10-S01",
    "sat-right-triangles": B + "U10-S03",
    "sat-trigonometry": B + "U10-S05",
    "sat-circles": B + "U11-S01",
}

# Old skills where the most-voted target is not the right home for the old skill as
# a whole (for retagging answers that carry no subskill code). Reason in the notes.
# old skill -> (target, note) when the most-voted target is not the best fit.
CROSSWALK_OVERRIDE = {
    "act-model-predictions": (
        "ACT-SCI-U03-S05",
        "Name fits predictions from models. Its only question (act-dx1-s-6, emi.combine) combines two "
        "experiments and maps to ACT-SCI-U01-S03 in question-skill-map.csv.",
    ),
}

# Practice/course questions with a blank subskill_code, mapped by hand (PR #15 review).
_SB, _SM = "ACT-SCI-", "BOTH-MATH-"
BANK_MAP = {
    "act-dx-average": _SM + "U08-S01",
    "act-dx-evaluate": _SM + "U04-S01",
    "act-dx-morning": AE + "U03-S02",
    "act-dx-reaction-predict": _SB + "U01-S05",
    "act-dx-reaction-read": _SB + "U01-S01",
    "act-dx-reaction-trend": _SB + "U01-S02",
    "act-dx-recipes-main": BR + "U01-S01",
    "act-dx-recipes-phrase": BR + "U02-S01",
    "act-dx-recipes-sequence": AR + "U01-S01",
    "act-dx-slope": _SM + "U02-S01",
    "act-dx-storm": BE + "U02-S02",
    "act-dx-team": BE + "U06-S02",
    "act-lesson-splice-check": BE + "U02-S02",
    "act-lesson-trends-check": _SB + "U01-S02",
    "act-pq-sb-1": BE + "U02-S02",
    "act-pq-sb-2": BE + "U02-S01",
    "act-pq-sb-3": BE + "U02-S06",
    "act-pq-sb-4": BE + "U02-S05",
    "act-pq-tr-1": _SB + "U01-S02",
    "act-pq-tr-2": _SB + "U01-S04",
    "act-pq-tr-3": _SB + "U01-S05",
    "act-pq-tr-4": _SB + "U01-S02",
    "sat-lesson-boundaries-check": BE + "U03-S03",
    "sat-lesson-linear-check": _SM + "U01-S01",
    "sat-lesson-percentages-check": _SM + "U07-S05",
    "sat-lesson-quadratics-check": _SM + "U05-S01",
    "sat-lesson-systems-check": _SM + "U03-S01",
    "sat-lesson-transitions-check": BE + "U01-S01",
    "sat-lesson-words-check": BR + "U02-S01",
    "sat-pq-bd-1": BE + "U02-S05",
    "sat-pq-bd-2": BE + "U02-S04",
    "sat-pq-bd-3": BE + "U03-S03",
    "sat-pq-bd-4": BE + "U02-S03",
    "sat-pq-lin-1": _SM + "U01-S01",
    "sat-pq-lin-2": _SM + "U01-S01",
    "sat-pq-lin-3": _SM + "U01-S01",
    "sat-pq-lin-4": _SM + "U01-S01",
    "sat-pq-pct-1": _SM + "U07-S05",
    "sat-pq-pct-2": _SM + "U07-S05",
    "sat-pq-pct-3": _SM + "U07-S05",
    "sat-pq-pct-4": _SM + "U07-S04",
    "sat-pq-quad-1": _SM + "U05-S01",
    "sat-pq-quad-2": _SM + "U05-S01",
    "sat-pq-quad-3": _SM + "U05-S01",
    "sat-pq-quad-4": _SM + "U05-S02",
    "sat-pq-sys-1": _SM + "U03-S01",
    "sat-pq-sys-2": _SM + "U03-S01",
    "sat-pq-sys-3": _SM + "U03-S03",
    "sat-pq-sys-4": _SM + "U03-S01",
    "sat-pq-tr-1": BE + "U01-S01",
    "sat-pq-tr-2": BE + "U01-S01",
    "sat-pq-tr-3": BE + "U01-S01",
    "sat-pq-tr-4": BE + "U01-S01",
    "sat-pq-wic-1": BR + "U02-S01",
    "sat-pq-wic-2": BR + "U02-S01",
    "sat-pq-wic-3": BR + "U02-S01",
    "sat-pq-wic-4": BR + "U02-S01",
}
# DEBUG-only example questions (slug prefix "ex-"): listed as source=example, never counted.
EXAMPLE_PREFIX = "ex-"


def skill_rows():
    for unit_id, unit_title, cat, src, skills in map_data.UNITS:
        test, sec, _ = unit_id.split("-")
        for num, title, s_cat, s_src in skills:
            yield {
                "skill_id": f"{unit_id}-S{num}",
                "test": test,
                "section": sec,
                "unit_id": unit_id,
                "unit_title": unit_title,
                "skill_title": title,
                "official_category": s_cat or cat,
                "official_source": s_src or src,
            }


def slugify(text):
    text = text.lower().replace("'", "")
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def classify(code, text, old_slug, slug=""):
    if not code:
        if slug in BANK_MAP:
            return BANK_MAP[slug], "bank-map"
        return OLD_SKILL_FALLBACK[old_slug], "old-skill:" + old_slug
    rules, default = RULES[code]
    for i, (pattern, target) in enumerate(rules):
        if re.search(pattern, text):
            return target, f"{code}#r{i + 1}"
    return default, f"{code}#default"


def load_questions(db_path):
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    rows = con.execute(
        """
        select q.slug, q.subskill_code, q.tags, s.slug,
               coalesce(q.stem, ''), q.prompt, q.choices, q.explanation,
               q.form_section_id is not null, q.diagnostic_module_id is not null
        from learning_question q join learning_skill s on s.id = q.skill_id
        order by q.slug
        """
    ).fetchall()
    old_skills = [r[0] for r in con.execute("select slug from learning_skill order by id")]
    con.close()
    out = []
    for slug, code, tags, old, stem, prompt, choices, expl, is_form, is_dx in rows:
        text = " ".join([stem, prompt or "", choices or "", expl or ""]).lower()
        src = "form" if is_form else ("diagnostic" if is_dx else "bank")
        if slug.startswith(EXAMPLE_PREFIX) and src == "bank":
            src = "example"
        out.append(dict(slug=slug, code=code or "", tags=tags or "[]", old=old, text=text, src=src, stem=(stem or prompt or "").lower()))
    return out, old_skills


def modeling_secondary(q):
    if '"MOD"' not in q["tags"]:
        return ""
    if re.search(r"which (equation|expression|function|inequality|system)|could be used to (find|model)|models? (the|this)", q["stem"]):
        return A + "U06-S02"
    return A + "U06-S03"


def rank(skills, counts, bank_counts):
    """Unique work-order rank, per CONTENT_PLAN section 6. Rules are in sources.md (Conventions)."""
    sec_order = {"ENG": 0, "MATH": 1, "READ": 2, "SCI": 3, "RW": 4}
    act_strategy_order = ["ACT-ENG-U90", "ACT-ENG-U00", "ACT-MATH-U00", "BOTH-MATH-U00", "ACT-READ-U00", "ACT-ENG-U99"]

    def key(s):
        sid, unit = s["skill_id"], s["unit_id"]
        if unit in act_strategy_order:
            return (0, act_strategy_order.index(unit), 0, sid)
        if s["test"] in ("ACT", "BOTH") and s["section"] in ("ENG", "MATH", "READ"):
            band = 2 if sid in map_data.LEGACY_LOW_PRIORITY else 1
            return (band, 0, -counts[sid], sec_order[s["section"]], sid)
        if unit == "ACT-SCI-U00":
            return (3, 0, 0, sid)
        if s["section"] == "SCI":
            return (3, 1, -counts[sid] - bank_counts[sid] / 1000, sid)
        if unit in ("SAT-RW-U90", "SAT-RW-U00", "SAT-MATH-U00", "SAT-RW-U99"):
            return (4, ["SAT-RW-U90", "SAT-RW-U00", "SAT-MATH-U00", "SAT-RW-U99"].index(unit), 0, sid)
        return (5, 0, -bank_counts[sid], sec_order[s["section"]], sid)

    ordered = sorted(skills, key=key)
    # CONTENT_PLAN section 2: a hard prerequisite is pulled to just before its earliest dependent.
    hard = collections.defaultdict(list)
    for sid, pre, strength in map_data.PREREQUISITES:
        if strength == "hard":
            hard[sid].append(pre)
    pos = {s["skill_id"]: i for i, s in enumerate(ordered)}
    out, done = [], set()

    def emit(sid, stack=()):
        if sid in done:
            return
        assert sid not in stack, "hard prerequisite cycle: " + " -> ".join(stack + (sid,))
        for pre in sorted(hard[sid], key=pos.get):
            emit(pre, stack + (sid,))
        done.add(sid)
        out.append(sid)

    for s in ordered:
        emit(s["skill_id"])
    return {sid: i + 1 for i, sid in enumerate(out)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True, help="read-only sqlite copy of a fully loaded database")
    args = ap.parse_args()

    skills = list(skill_rows())
    ids = {s["skill_id"] for s in skills}
    for code, (rules, default) in RULES.items():
        for _, t in rules:
            assert t in ids, (code, t)
        assert default in ids, (code, default)
    for old, t in OLD_SKILL_FALLBACK.items():
        assert t in ids, (old, t)

    questions, old_skills = load_questions(args.db)
    unknown = sorted({q["code"] for q in questions if q["code"] and q["code"] not in RULES})
    if unknown:
        sys.exit(f"no rule for subskill codes: {unknown}")

    form_counts = collections.Counter()
    bank_counts = collections.Counter()
    by_old = collections.defaultdict(collections.Counter)
    by_code = collections.defaultdict(collections.Counter)
    qmap = []
    blank = {q["slug"] for q in questions if not q["code"] and q["src"] != "example"}
    missing = sorted(blank - set(BANK_MAP))
    if missing:
        sys.exit(f"blank-code questions without a BANK_MAP entry: {missing}")
    for q in questions:
        sid, rule = classify(q["code"], q["text"], q["old"], q["slug"])
        q["skill_id"] = sid
        if q["src"] == "example":
            qmap.append([q["slug"], q["src"], q["code"], q["old"], sid, "", rule])
            continue
        bank_counts[sid] += 1
        if q["src"] == "form":
            form_counts[sid] += 1
        by_old[q["old"]][sid] += 1
        if q["code"]:
            by_code[q["code"]][sid] += 1
        qmap.append([q["slug"], q["src"], q["code"], q["old"], sid, modeling_secondary(q), rule])

    # Keep lesson slugs already written.
    path = os.path.join(HERE, "course-map.csv")
    old_slugs = {}
    if os.path.exists(path):
        with open(path, newline="") as f:
            old_slugs = {r["skill_id"]: r["lesson_slug"] for r in csv.DictReader(f)}

    ranks = rank(skills, form_counts, bank_counts)
    used = set()
    for s in skills:
        sid = s["skill_id"]
        slug = old_slugs.get(sid) or f"{s['test'].lower()}-{s['section'].lower()}-{slugify(s['skill_title'])}"
        assert slug not in used, slug
        used.add(slug)
        s["lesson_slug"] = slug
        s["question_count_act_forms"] = form_counts[sid]
        s["has_questions"] = "true" if bank_counts[sid] else "false"
        s["priority"] = ranks[sid]

    test_order = {"ACT": 0, "BOTH": 1, "SAT": 2}
    sec_order = {"ENG": 0, "MATH": 1, "READ": 2, "SCI": 3, "RW": 4}
    skills.sort(key=lambda s: (test_order[s["test"]], sec_order[s["section"]], s["skill_id"]))
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(skills)

    with open(os.path.join(HERE, "prerequisites.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["skill_id", "prerequisite_skill_id", "strength"])
        w.writerows(sorted(map_data.PREREQUISITES))

    def split_note(counter, total):
        parts = [f"{sid} {n}" for sid, n in counter.most_common()]
        return f"{total} questions: " + "; ".join(parts)

    with open(os.path.join(HERE, "skill-crosswalk.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["old_skill_slug", "new_skill_id", "notes"])
        for old in old_skills:
            c = by_old.get(old, collections.Counter())
            total = sum(c.values())
            if total:
                target = c.most_common(1)[0][0]
                if old in CROSSWALK_OVERRIDE:
                    target, note = CROSSWALK_OVERRIDE[old]
                elif len(c) == 1:
                    note = "Its 1 question maps here." if total == 1 else f"All {total} questions map here."
                else:
                    note = ("Umbrella skill split across topics. Target is the topic with the most questions. "
                            "Per-question targets in question-skill-map.csv. " + split_note(c, total))
            else:
                target = OLD_SKILL_FALLBACK[old]
                note = "No questions in the bank. Mapped by name and description."
            w.writerow([old, target, note])

    with open(os.path.join(HERE, "subskill-crosswalk.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["subskill_code", "new_skill_id", "notes"])
        for code in sorted(by_code):
            c = by_code[code]
            total = sum(c.values())
            target = c.most_common(1)[0][0]
            if len(c) == 1:
                note = "subskill_code on form/diagnostic items. " + ("Its 1 question maps here." if total == 1 else f"All {total} questions map here.")
            else:
                note = ("subskill_code on form/diagnostic items; split by keyword rules in build_map.py. "
                        "Target is the most common topic; per-question targets in question-skill-map.csv. " + split_note(c, total))
            w.writerow([code, target, note])

    with open(os.path.join(HERE, "question-skill-map.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["question_slug", "source", "subskill_code", "old_skill_slug", "skill_id", "secondary_skill_ids", "rule"])
        w.writerows(qmap)

    n_ex = sum(1 for q in questions if q["src"] == "example")
    print(f"skills {len(skills)}, questions {len(questions) - n_ex} (+{n_ex} examples), "
          f"form questions {sum(form_counts.values())}")


if __name__ == "__main__":
    main()
