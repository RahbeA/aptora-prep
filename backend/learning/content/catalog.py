"""Course structure and diagnostic questions, kept in code and upserted by `manage.py load_content`.

Slugs are permanent IDs: change wording freely, but never reuse or rename a slug once students have
answers stored against it. All questions are original Aptora content.

In the app a section is a course, a domain is a unit, and each skill gets its own chapter.

SECTIONS = [(exam, slug, name, seconds_per_question, title, icon, description, [
    (domain_slug, domain_name, weight %, description, [
        (skill_slug, skill_name, description, [objectives]), ...]), ...]), ...]
"""

SECTIONS = [
    ("sat", "sat-rw", "Reading and Writing", 71, "SAT Reading and Writing", "book-open-text",
     "Short passages, one question each: understanding ideas, how texts are built, revising for clarity, and "
     "standard English conventions.", [
        ("sat-information-ideas", "Information and Ideas", 26,
         "Find the main point, back claims with evidence from text or data, and draw inferences the passage supports.", [
            ("sat-central-ideas", "Central ideas and details",
             "Find the main point of a short passage and the details that support it.",
             ["State the main idea in your own words", "Tell a supporting detail from the main point"]),
            ("sat-inferences", "Inferences",
             "Complete a passage with the conclusion its evidence supports, and nothing more.",
             ["Pick the conclusion the evidence supports", "Rule out choices that go too far"]),
            ("sat-command-of-evidence", "Command of evidence: textual",
             "Choose the quotation or finding that best supports or weakens a claim.",
             ["Match evidence to the exact claim", "Tell support from mere relevance"]),
            ("sat-quant-evidence", "Command of evidence: quantitative",
             "Use data from a table or graph to complete a claim accurately.",
             ["Read the right row, column or bar", "Match the data to the claim's wording"]),
        ]),
        ("sat-craft-structure", "Craft and Structure", 28,
         "Words in context, how a passage is put together, and how two texts relate.", [
            ("sat-words-in-context", "Words in context",
             "Choose the most precise word for a blank by predicting from the clues around it.",
             ["Predict a word before reading the choices", "Use contrast and cause clues"]),
            ("sat-text-structure-purpose", "Text structure and purpose",
             "Describe what a passage or a sentence in it is doing.",
             ["Name the function of a sentence", "Describe the overall structure"]),
            ("sat-cross-text", "Cross-text connections",
             "Predict how one author would respond to another.",
             ["Find each author's position", "Predict a response from one to the other"]),
        ]),
        ("sat-expression-ideas", "Expression of Ideas", 20,
         "Connect ideas with the right transition and use notes to meet a writing goal.", [
            ("sat-transitions", "Transitions",
             "Name the relationship between two sentences, then choose the transition that signals it.",
             ["Name the relationship first", "Tell contrast, cause, addition and example apart"]),
            ("sat-rhetorical-synthesis", "Rhetorical synthesis",
             "Use a student's notes to write a sentence that meets a stated goal.",
             ["Read the goal before the notes", "Pick the choice that does exactly that"]),
        ]),
        ("sat-conventions", "Standard English Conventions", 26,
         "Sentence boundaries, punctuation, agreement and verb forms.", [
            ("sat-boundaries", "Boundaries",
             "Punctuate between and within sentences: periods, semicolons, colons, dashes and commas.",
             ["Spot comma splices and run-ons", "Use paired commas around extra information"]),
            ("sat-form-structure-sense", "Form, structure and sense",
             "Choose verb forms, pronouns and possessives that agree with the rest of the sentence.",
             ["Match subjects and verbs", "Use the right possessive form"]),
        ]),
    ]),
    ("sat", "sat-math", "Math", 95, "SAT Math", "sigma",
     "Every Math domain on the digital SAT: algebra, advanced math, data analysis, and geometry and trigonometry.", [
        ("sat-algebra", "Algebra", 35,
         "Linear equations, functions, systems and inequalities. They show up in word problems, graphs and tables, "
         "so the unit teaches each form and how to move between them.", [
            ("sat-linear-equations", "Linear equations in one variable",
             "Solve one-variable linear equations, including ones with fractions and parentheses, and answer for the "
             "expression the question asks about.",
             ["Solve linear equations, including those with fractions", "Write a linear equation from a context",
              "Answer for the expression asked, not just x"]),
            ("sat-linear-two-var", "Linear equations in two variables",
             "Write and interpret equations like ax + by = c, and find solutions that make them true.",
             ["Write a two-variable equation from a context", "Interpret the coefficients in context"]),
            ("sat-linear-functions", "Linear functions",
             "Read slope and intercept from equations, tables and graphs, and say what they mean in context.",
             ["Find slope from two points, a table or a graph", "Interpret slope and intercept in context"]),
            ("sat-systems", "Systems of two linear equations",
             "Solve a system of two linear equations by substitution or by elimination, and tell when a system has "
             "no solution or infinitely many.",
             ["Recognize when a variable already has opposite coefficients",
              "Choose the multiplier that makes coefficients opposites",
              "Solve for the remaining variable and substitute back",
              "Answer for the expression asked, such as x + y, not just x"]),
            ("sat-linear-inequalities", "Linear inequalities",
             "Solve and graph one- and two-variable inequalities, and write them from constraints in a context.",
             ["Flip the inequality when multiplying or dividing by a negative", "Write inequalities from a context"]),
        ]),
        ("sat-advanced-math", "Advanced Math", 35,
         "Equivalent expressions, quadratic and other nonlinear equations, and nonlinear functions, including "
         "exponential growth and decay.", [
            ("sat-equivalent-expressions", "Equivalent expressions",
             "Rewrite expressions by expanding, factoring and combining like terms to find an equivalent form.",
             ["Expand and factor polynomials", "Rewrite rational and radical expressions"]),
            ("sat-quadratics", "Nonlinear equations and systems",
             "Solve quadratic and other nonlinear equations by factoring, the quadratic formula or graphing, and solve "
             "systems with a nonlinear equation.",
             ["Solve quadratics by factoring", "Use the quadratic formula and discriminant",
              "Solve a system with one linear and one quadratic equation"]),
            ("sat-nonlinear-functions", "Nonlinear functions",
             "Work with quadratic and exponential functions: vertex form, zeros, growth and decay, and what each part "
             "means in context.",
             ["Find the vertex and zeros of a quadratic", "Model exponential growth and decay"]),
        ]),
        ("sat-psda", "Problem-Solving and Data Analysis", 15,
         "Ratios, rates, percentages, data displays, probability and what samples can and can't tell you.", [
            ("sat-ratios-rates", "Ratios, rates and proportions",
             "Set up and solve ratio, rate and unit-conversion problems.",
             ["Set up a proportion from a context", "Convert units with rates"]),
            ("sat-percentages", "Percentages",
             "Find percents, percent change and original values, including working backward from a price after an "
             "increase or discount.",
             ["Write percent change as a multiplier", "Work backward to an original value"]),
            ("sat-one-var-data", "One-variable data",
             "Find and compare mean, median, range and standard deviation from lists, tables and charts.",
             ["Compare mean and median", "Judge spread from a display"]),
            ("sat-two-var-data", "Two-variable data",
             "Read scatterplots and lines of best fit, and use a model to make predictions.",
             ["Interpret a line of best fit", "Predict a value from a model"]),
            ("sat-probability", "Probability",
             "Find simple and conditional probabilities from descriptions and two-way tables.",
             ["Read probabilities from a two-way table", "Find a conditional probability"]),
            ("sat-inference", "Inference from samples",
             "Use sample statistics and margin of error to say what is likely true of a population.",
             ["Use a margin of error to give a plausible range"]),
            ("sat-stat-claims", "Evaluating statistical claims",
             "Decide what a study supports, and tell observational studies from experiments.",
             ["Tell correlation from cause", "Judge what a sample can be generalized to"]),
        ]),
        ("sat-geometry-trig", "Geometry and Trigonometry", 15,
         "Area and volume, lines and angles, right triangles, trigonometry and circles.", [
            ("sat-area-volume", "Area and volume",
             "Find area, surface area and volume, and see how they change when dimensions scale.",
             ["Use the reference formulas", "Scale area and volume"]),
            ("sat-lines-angles", "Lines, angles and triangles",
             "Use angle relationships, parallel lines and similar triangles.",
             ["Use angles formed by parallel lines", "Set up similar triangle ratios"]),
            ("sat-right-triangles", "Right triangles",
             "Use the Pythagorean theorem and special right triangles.",
             ["Find a missing side with the Pythagorean theorem", "Use 30-60-90 and 45-45-90 triangles"]),
            ("sat-trigonometry", "Right triangle trigonometry",
             "Use sine, cosine and tangent in right triangles, and the link between sine and cosine of complementary "
             "angles.",
             ["Write sine, cosine and tangent as side ratios", "Use sin x = cos(90° − x)"]),
            ("sat-circles", "Circles",
             "Work with arcs, sectors, radians and the equation of a circle.",
             ["Find arc length and sector area", "Read center and radius from a circle's equation"]),
        ]),
    ]),
    ("act", "act-english", "English", 42, "ACT English", "spell-check",
     "Revise passages for development, organization, style and standard English conventions.", [
        ("act-production-of-writing", "Production of Writing", None,
         "Whether a sentence belongs and where it goes.", [
            ("act-topic-development", "Topic development",
             "Decide whether to add, keep or delete a sentence based on the writer's purpose.",
             ["Judge whether a sentence serves the paragraph"]),
            ("act-organization", "Organization and cohesion",
             "Place sentences and paragraphs in a logical order with clear transitions.",
             ["Find where a sentence fits best"]),
        ]),
        ("act-knowledge-language", "Knowledge of Language", None,
         "Concise, precise wording that fits the tone.", [
            ("act-concision", "Concision and redundancy",
             "Choose the shortest version that keeps the meaning.", ["Cut words that repeat an idea"]),
            ("act-style-tone", "Style and tone",
             "Choose words that match the passage's tone and are precise.", ["Match the passage's tone"]),
        ]),
        ("act-conventions", "Conventions of Standard English", None,
         "Sentence structure, punctuation and usage.", [
            ("act-sentence-boundaries", "Sentence boundaries",
             "Fix comma splices, run-ons and fragments.",
             ["Spot a comma splice", "Fix it with a period, semicolon or conjunction"]),
            ("act-possessives", "Punctuation and possessives",
             "Use apostrophes, commas and other punctuation correctly.", ["Tell plural from possessive"]),
            ("act-usage", "Usage",
             "Agreement, verb forms, pronouns and modifiers.", ["Match subjects and verbs", "Fix unclear pronouns"]),
        ]),
    ]),
    ("act", "act-math", "Math", 67, "ACT Math", "sigma",
     "Algebra, functions, geometry and statistics, at the ACT's faster pace.", [
        ("act-algebra", "Algebra and functions", None,
         "Expressions, linear and quadratic equations, and functions.", [
            ("act-expressions", "Evaluating expressions",
             "Substitute values into expressions and simplify in the right order.",
             ["Substitute carefully with negatives", "Follow the order of operations"]),
            ("act-linear-graphs", "Lines and slope",
             "Find slope and intercepts and write the equation of a line.",
             ["Find slope from two points", "Write y = mx + b"]),
            ("act-quadratics", "Quadratics",
             "Factor and solve quadratic equations.", ["Factor trinomials", "Solve by factoring"]),
            ("act-functions", "Functions",
             "Evaluate and compose functions, and read them from graphs.", ["Evaluate f(x)", "Compose functions"]),
        ]),
        ("act-geometry", "Geometry", None,
         "Plane figures, the coordinate plane and trigonometry.", [
            ("act-plane-figures", "Plane figures",
             "Find angles, perimeter and area of triangles, quadrilaterals and circles.",
             ["Use angle sums", "Find area of composite figures"]),
            ("act-coordinate-geometry", "Coordinate geometry",
             "Use distance, midpoint and graphs on the coordinate plane.", ["Use distance and midpoint"]),
            ("act-trig", "Trigonometry",
             "Use SOH-CAH-TOA in right triangles.", ["Write trig ratios from a triangle"]),
        ]),
        ("act-statistics", "Statistics and probability", None,
         "Averages, data and probability.", [
            ("act-mean", "Mean and missing values",
             "Use the mean to find totals and missing values.", ["Turn an average into a total"]),
            ("act-probability", "Probability",
             "Find the probability of single and combined events.", ["Count outcomes", "Combine independent events"]),
        ]),
    ]),
    ("act", "act-reading", "Reading", 67, "ACT Reading", "book-open",
     "Longer passages with several questions each: key ideas, craft and connecting ideas across texts.", [
        ("act-key-ideas", "Key Ideas and Details", None,
         "Main ideas, details, sequence and inference.", [
            ("act-main-idea", "Main idea",
             "Find the main idea of a passage or paragraph.", ["Summarize a passage in one sentence"]),
            ("act-sequence", "Sequence of events",
             "Put events in order, even when the passage tells them out of order.", ["Track time words and flashbacks"]),
            ("act-reading-inferences", "Inferences",
             "Draw conclusions the passage supports.", ["Back each inference with a line"]),
        ]),
        ("act-craft-structure", "Craft and Structure", None,
         "Word meaning, author's purpose and point of view.", [
            ("act-word-meaning", "Meaning of words and phrases",
             "Find what a word or phrase means in context.", ["Use the sentence around it"]),
            ("act-author-purpose", "Author's purpose",
             "Explain why an author includes a detail or uses a structure.", ["Name the purpose of a detail"]),
        ]),
        ("act-integration", "Integration of Knowledge", None,
         "Arguments, evidence and paired passages.", [
            ("act-arguments", "Arguments and evidence",
             "Find a claim and the evidence an author uses for it.", ["Tell claims from evidence"]),
            ("act-visual-data", "Data in passages: tables and graphs",
             "Use a table or graph that appears with a reading passage.",
             ["Read the right cell or bar", "Match the figure to the question"]),
            ("act-paired-passages", "Paired passages",
             "Compare how two passages treat the same topic.", ["Find agreement and disagreement"]),
        ]),
    ]),
    ("act", "act-science", "Science", 60, "ACT Science", "flask-conical",
     "Read data, evaluate experiments and compare models. No outside science needed for most questions.", [
        ("act-interpretation-of-data", "Interpretation of Data", None,
         "Read tables and graphs, find trends and predict beyond the data.", [
            ("act-read-tables", "Read values from tables",
             "Find a value in a table or graph quickly and accurately.", ["Match the question to the right column"]),
            ("act-read-trends", "Identify trends in data",
             "Describe how one variable changes as another changes.",
             ["Describe a trend in one sentence", "Spot when a trend changes direction"]),
            ("act-extrapolate", "Extrapolate from data",
             "Predict values between or beyond the data using its trend.", ["Interpolate between values", "Extend a trend"]),
        ]),
        ("act-investigation", "Scientific Investigation", None,
         "How experiments are designed and what they test.", [
            ("act-experimental-design", "Experimental design",
             "Identify what an experiment tests and how it is set up.", ["Find the independent and dependent variables"]),
            ("act-controls", "Controls and variables",
             "Identify controls and the variables held constant.", ["Tell a control from a constant"]),
        ]),
        ("act-models", "Evaluation of Models", None,
         "Compare hypotheses and use models to predict.", [
            ("act-hypotheses", "Competing hypotheses",
             "Compare two scientists' explanations and what each predicts.", ["Find where two hypotheses disagree"]),
            ("act-model-predictions", "Predictions from models",
             "Use a model or trend to predict a new result.", ["Apply a model to a new case"]),
        ]),
    ]),
]

# (prerequisite, skill it unlocks). A skill with a prerequisite below Familiar starts locked.
PREREQS = [
    ("sat-linear-equations", "sat-linear-two-var"), ("sat-linear-equations", "sat-linear-functions"),
    ("sat-linear-equations", "sat-linear-inequalities"), ("sat-linear-two-var", "sat-systems"),
    ("sat-equivalent-expressions", "sat-quadratics"), ("sat-quadratics", "sat-nonlinear-functions"),
    ("sat-linear-functions", "sat-nonlinear-functions"),
    ("sat-ratios-rates", "sat-percentages"), ("sat-ratios-rates", "sat-probability"),
    ("sat-one-var-data", "sat-two-var-data"), ("sat-one-var-data", "sat-inference"), ("sat-inference", "sat-stat-claims"),
    ("sat-lines-angles", "sat-right-triangles"), ("sat-right-triangles", "sat-trigonometry"),
    ("sat-lines-angles", "sat-circles"),
    ("sat-central-ideas", "sat-inferences"), ("sat-inferences", "sat-command-of-evidence"),
    ("sat-command-of-evidence", "sat-quant-evidence"), ("sat-text-structure-purpose", "sat-cross-text"),
    ("sat-transitions", "sat-rhetorical-synthesis"), ("sat-boundaries", "sat-form-structure-sense"),
    ("act-expressions", "act-linear-graphs"), ("act-expressions", "act-quadratics"),
    ("act-linear-graphs", "act-functions"), ("act-linear-graphs", "act-coordinate-geometry"),
    ("act-plane-figures", "act-trig"), ("act-mean", "act-probability"),
    ("act-topic-development", "act-organization"), ("act-concision", "act-style-tone"),
    ("act-sentence-boundaries", "act-usage"),
    ("act-main-idea", "act-sequence"), ("act-main-idea", "act-reading-inferences"),
    ("act-reading-inferences", "act-arguments"), ("act-main-idea", "act-visual-data"),
    ("act-main-idea", "act-paired-passages"),
    ("act-word-meaning", "act-author-purpose"),
    ("act-read-tables", "act-read-trends"), ("act-read-trends", "act-extrapolate"),
    ("act-experimental-design", "act-controls"), ("act-hypotheses", "act-model-predictions"),
    ("act-read-trends", "act-model-predictions"),
]

_GRANDMOTHER = (
    "My grandmother kept her recipes in a shoebox, written on the backs of envelopes and receipts. None of them "
    "listed amounts. “A handful,” one card said, and “enough salt” said another. When I asked her how much a "
    "handful was, she laughed and took my hand in hers, shaping it around a pile of flour. “Your hand will learn,” "
    "she said.\n\nFor years I thought the cards were incomplete. Only after she died, standing alone in her kitchen "
    "with the shoebox open, did I understand that she had never meant them to be read without her. They were not "
    "instructions. They were invitations to stand beside her."
)

_REACTION = (
    "A student measured how long a chemical reaction took to finish at four temperatures. All other conditions "
    "were kept the same."
)
_REACTION_TABLE = {
    "headers": ["Temperature (°C)", "Reaction time (s)"],
    "rows": [["10", "48"], ["20", "31"], ["30", "19"], ["40", "12"]],
}

# (slug, skill, difficulty, passage, prompt, choices, answer index, explanation[, table])
DIAGNOSTIC = [
    # ---- ACT English ----
    ("act-dx-storm", "act-sentence-boundaries", "medium",
     "The storm knocked out power across the county, crews worked through the night to restore it.",
     "Which choice best replaces the underlined portion “county, crews”?",
     ["NO CHANGE", "county; crews", "county crews", "county, and, crews"],
     1, "Two complete sentences joined by only a comma is a comma splice. A semicolon correctly joins them. Removing the "
        "comma (C) creates a run-on, and “and,” needs no comma after it (D)."),
    ("act-dx-team", "act-possessives", "easy",
     "The team uniforms arrived a week late, just before the season opener.",
     "The uniforms belong to one team. Which choice correctly replaces “team uniforms”?",
     ["teams uniforms", "team’s uniforms", "teams’ uniforms", "teams’s uniforms"],
     1, "One team owns the uniforms, so add ’s to the singular noun: team’s. “Teams’” would mean several teams."),
    ("act-dx-morning", "act-concision", "medium",
     "The orientation meeting will begin at 9 a.m. in the morning in the main gym.",
     "Which choice best replaces “at 9 a.m. in the morning”?",
     ["NO CHANGE", "at 9 a.m.", "at 9 a.m. early in the morning", "in the morning at 9 a.m."],
     1, "“a.m.” already means morning, so “in the morning” repeats it. The ACT rewards the shortest choice that "
        "keeps the meaning."),
    # ---- ACT Math ----
    ("act-dx-evaluate", "act-expressions", "medium", "",
     "What is the value of 2x² − 3x when x = −2?", ["−14", "−2", "2", "14"],
     3, "Substitute carefully: 2(−2)² − 3(−2) = 2(4) + 6 = 14. Squaring −2 gives positive 4, and subtracting "
        "a negative adds."),
    ("act-dx-slope", "act-linear-graphs", "easy", "",
     "What is the slope of the line through the points (1, 3) and (4, 12)?", ["1/3", "3", "4", "9"],
     1, "Slope is rise over run: (12 − 3) ÷ (4 − 1) = 9 ÷ 3 = 3."),
    ("act-dx-average", "act-mean", "medium", "",
     "The average of 5 test scores is 82. Four of the scores are 78, 85, 90 and 80. What is the fifth score?",
     ["75", "77", "79", "82"],
     1, "The five scores add to 5 × 82 = 410. The four known scores add to 333, so the fifth is 410 − 333 = 77."),
    # ---- ACT Reading ----
    ("act-dx-recipes-main", "act-main-idea", "medium", _GRANDMOTHER,
     "Which choice best states the main idea of the passage?",
     ["The narrator comes to see the recipe cards as reminders of time shared with her grandmother rather than as complete instructions.",
      "The narrator learns to cook by following her grandmother’s recipes exactly.",
      "The narrator is frustrated that her grandmother never wrote down measurements.",
      "The narrator decides to rewrite the recipes with precise amounts."],
     0, "The passage turns on the narrator’s realization that the cards “were not instructions” but “invitations "
        "to stand beside her.” Her early frustration (C) is only the starting point, and she never rewrites them (D)."),
    ("act-dx-recipes-phrase", "act-word-meaning", "medium", _GRANDMOTHER,
     "The grandmother’s statement “Your hand will learn” mainly suggests that:",
     ["cooking skill comes from practice rather than from exact measurements.",
      "the narrator’s hands are too small to measure flour.",
      "the grandmother planned to write the amounts down later.",
      "baking requires special tools."],
     0, "She shapes the narrator’s hand around the flour instead of giving a number: the knowledge comes from doing it."),
    ("act-dx-recipes-sequence", "act-sequence", "easy", _GRANDMOTHER,
     "According to the passage, when did the narrator understand the purpose of the recipe cards?",
     ["The first time she read them", "When her grandmother shaped her hand around the flour",
      "After her grandmother died", "When she found the shoebox in a store"],
     2, "The passage says that “only after she died” did the narrator understand them."),
    # ---- ACT Science ----
    ("act-dx-reaction-trend", "act-read-trends", "easy", _REACTION,
     "According to the table, as temperature increased, the reaction time:",
     ["increased only.", "decreased only.", "increased, then decreased.", "stayed the same."],
     1, "Reaction time goes 48 → 31 → 19 → 12 seconds as temperature rises, so it decreases at every step.",
     _REACTION_TABLE),
    ("act-dx-reaction-predict", "act-extrapolate", "medium", _REACTION,
     "If the student ran the reaction at 50°C, the reaction time would most likely be:",
     ["about 31 s.", "about 19 s.", "less than 12 s.", "more than 48 s."],
     2, "The trend is steadily decreasing, so at a higher temperature than 40°C the time should fall below 12 s.",
     _REACTION_TABLE),
    ("act-dx-reaction-read", "act-read-tables", "easy", _REACTION,
     "At which temperature was the reaction time closest to 30 seconds?", ["10°C", "20°C", "30°C", "40°C"],
     1, "At 20°C the reaction took 31 s, the closest value to 30 s. (Don’t confuse the 30°C row with 30 seconds.)",
     _REACTION_TABLE),
]
