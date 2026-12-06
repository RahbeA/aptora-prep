"""Map ACT library taxonomy codes to catalog Skill slugs.

Unmapped codes fail the import. If a taxonomy reporting category lines up with an
existing Domain, a mapped Skill under a different Domain also fails.

NQ and IES have no matching catalog Domain, so those codes are not domain-checked.
"""

# Taxonomy reporting category -> catalog Domain slug, only where they line up.
CATEGORY_DOMAIN = {
    "POW": "act-production-of-writing",
    "KLA": "act-knowledge-language",
    "CSE": "act-conventions",
    "ALG": "act-algebra",
    "FUN": "act-algebra",  # catalog domain is "Algebra and functions"
    "GEO": "act-geometry",
    "SP": "act-statistics",
    "KID": "act-key-ideas",
    "CS": "act-craft-structure",
    "IKI": "act-integration",
    "IOD": "act-interpretation-of-data",
    "SIN": "act-investigation",
    "EMI": "act-models",
}

# fun.trig is Functions (FUN) in the library but the catalog trig skill lives under Geometry.
# Exempt only this code so FUN still domain-checks every other Functions mapping.
DOMAIN_CHECK_EXEMPT = {"fun.trig"}

# taxonomy code -> (catalog skill slug, reporting category)
SKILL_MAP = {
    # English — Production of Writing
    "rhet.add_delete": ("act-topic-development", "POW"),
    "rhet.placement": ("act-organization", "POW"),
    "rhet.purpose": ("act-topic-development", "POW"),  # purpose-of-a-part sits with topic development; could be organization
    "rhet.intro_conclusion": ("act-organization", "POW"),
    "rhet.support": ("act-topic-development", "POW"),
    "trans.logic": ("act-organization", "POW"),
    # English — Knowledge of Language
    "lang.precision": ("act-style-tone", "KLA"),
    "lang.tone": ("act-style-tone", "KLA"),
    "lang.concision": ("act-concision", "KLA"),
    # English — Conventions of Standard English
    "punct.comma": ("act-possessives", "CSE"),  # catalog skill is "Punctuation and possessives"
    "punct.semicolon_colon": ("act-possessives", "CSE"),
    "punct.dash_paren": ("act-possessives", "CSE"),
    "punct.apostrophe": ("act-possessives", "CSE"),
    "sent.boundaries": ("act-sentence-boundaries", "CSE"),
    "sent.modifiers": ("act-usage", "CSE"),
    "sent.parallelism": ("act-usage", "CSE"),
    "usage.sv_agreement": ("act-usage", "CSE"),
    "usage.verb_tense": ("act-usage", "CSE"),
    "usage.pronoun": ("act-usage", "CSE"),
    "usage.idiom": ("act-usage", "CSE"),
    # Math — Integrating Essential Skills (no catalog Domain for IES)
    "ies.percent": ("act-expressions", "IES"),  # percents are not a catalog skill; expressions is the closest bucket
    "ies.ratio_rate": ("act-expressions", "IES"),  # same: no ratio/rate skill on the ACT catalog
    "ies.mean": ("act-mean", "IES"),  # IES category, statistics skill — Domain check skipped for IES
    "ies.area_perimeter": ("act-plane-figures", "IES"),  # IES, geometry skill — Domain check skipped for IES
    "ies.arith": ("act-expressions", "IES"),
    # Math — Number & Quantity (no catalog Domain for NQ)
    "nq.number": ("act-expressions", "NQ"),
    "nq.complex": ("act-expressions", "NQ"),
    "nq.matrix": ("act-expressions", "NQ"),  # no matrices skill
    "nq.radicals_exponents": ("act-expressions", "NQ"),
    "nq.vectors": ("act-coordinate-geometry", "NQ"),  # vectors are not on the catalog; coordinate geometry is a guess
    # Math — Algebra
    "alg.linear": ("act-linear-graphs", "ALG"),  # linear equations/inequalities vs "linear graphs"
    "alg.systems": ("act-linear-graphs", "ALG"),  # no systems skill on the ACT catalog
    "alg.quadratic": ("act-quadratics", "ALG"),
    "alg.expressions": ("act-expressions", "ALG"),
    # Math — Functions (catalog Domain act-algebra)
    "fun.evaluate": ("act-functions", "FUN"),
    "fun.graphs": ("act-functions", "FUN"),
    "fun.exp_log": ("act-functions", "FUN"),
    "fun.sequences": ("act-functions", "FUN"),  # sequences are not a separate catalog skill
    "fun.trig": ("act-trig", "FUN"),
    "fun.inverse": ("act-functions", "FUN"),
    # Math — Geometry
    "geo.triangles": ("act-plane-figures", "GEO"),
    "geo.circles": ("act-plane-figures", "GEO"),
    "geo.coordinate": ("act-coordinate-geometry", "GEO"),
    "geo.solids": ("act-plane-figures", "GEO"),  # 3-D volume vs plane figures
    "geo.trig_right": ("act-trig", "GEO"),
    "geo.conics": ("act-coordinate-geometry", "GEO"),  # conics vs coordinate geometry
    # Math — Statistics & Probability
    "sp.probability": ("act-probability", "SP"),
    "sp.stats": ("act-mean", "SP"),  # mean/median/spread vs "Mean" skill
    "sp.counting": ("act-probability", "SP"),  # counting/Venn vs probability
    # Reading — Key Ideas & Details
    "kid.main_idea": ("act-main-idea", "KID"),
    "kid.detail": ("act-main-idea", "KID"),  # no detail-only catalog skill
    "kid.inference": ("act-reading-inferences", "KID"),
    "kid.sequence_cause": ("act-sequence", "KID"),
    "kid.comparison": ("act-main-idea", "KID"),  # within-passage comparison; not paired-passages
    # Reading — Craft & Structure
    "cs.vocab": ("act-word-meaning", "CS"),
    "cs.function": ("act-author-purpose", "CS"),  # sentence/paragraph function vs author's purpose
    "cs.pov_tone": ("act-author-purpose", "CS"),  # no POV/tone skill
    "cs.purpose": ("act-author-purpose", "CS"),
    # Reading — Integration of Knowledge & Ideas
    "iki.paired": ("act-paired-passages", "IKI"),
    "iki.graphic": ("act-visual-data", "IKI"),
    "iki.claims_evidence": ("act-arguments", "IKI"),
    # Science
    "iod.read": ("act-read-tables", "IOD"),
    "iod.trend": ("act-read-trends", "IOD"),
    "iod.interpolate": ("act-extrapolate", "IOD"),  # catalog skill covers interpolate and extend
    "sin.design": ("act-experimental-design", "SIN"),
    "emi.hypothesis": ("act-hypotheses", "EMI"),
    "emi.combine": ("act-model-predictions", "EMI"),  # combine both experiments to predict
}
