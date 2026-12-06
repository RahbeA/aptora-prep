"""Item banks for the games with fixed content. Loaded into GameItem by `manage.py load_content`.
Percent Blitz and Cancel Out generate their items, so they have no bank here.
"""

# (key, text, ok, why): ok=True means the sentence is punctuated correctly.
SPLICES = [
    ('cs-01-the-library-closes-at-nine', 'The library closes at nine, I usually leave by eight.', False, 'Two sentences joined by only a comma.'),
    ('cs-02-the-library-closes-at-nine', 'The library closes at nine; I usually leave by eight.', True, 'A semicolon can join two sentences.'),
    ('cs-03-maya-finished-the-essay-and', 'Maya finished the essay, and she started on the bibliography.', True, 'Comma plus "and" joins two sentences.'),
    ('cs-04-the-data-were-clear-the', 'The data were clear, the hypothesis was wrong.', False, 'Two sentences joined by only a comma.'),
    ('cs-05-although-it-rained-all-morning', 'Although it rained all morning, the game started on time.', True, '"Although it rained all morning" can\'t stand alone.'),
    ('cs-06-we-missed-the-bus-however', 'We missed the bus, however, the next one came quickly.', False, '"However" isn\'t a conjunction, so this is still a splice.'),
    ('cs-07-the-fossils-which-were-found', 'The fossils, which were found in 1998, are millions of years old.', True, 'The commas set off extra information.'),
    ('cs-08-bees-communicate-through-dance-it', 'Bees communicate through dance, it tells others where food is.', False, 'Two sentences joined by only a comma.'),
    ('cs-09-she-studied-for-an-hour', 'She studied for an hour, then she took a short break.', False, '"Then" isn\'t a conjunction; this is a splice.'),
    ('cs-10-the-museum-reopened-in-may', 'The museum reopened in May, and attendance doubled.', True, 'Comma plus "and" joins two sentences.'),
    ('cs-11-our-team-lost-the-first', 'Our team lost the first game, we won the next three.', False, 'Two sentences joined by only a comma.'),
    ('cs-12-because-the-road-was-icy', 'Because the road was icy, the buses ran late.', True, '"Because the road was icy" can\'t stand alone.'),
    ('cs-13-the-recipe-looked-simple-but', 'The recipe looked simple, but it took all afternoon.', True, 'Comma plus "but" joins two sentences.'),
    ('cs-14-the-river-flooded-the-valley', 'The river flooded the valley, farmers moved their cattle uphill.', False, 'Two sentences joined by only a comma.'),
    ('cs-15-my-brother-who-plays-the', 'My brother, who plays the cello, practices every night.', True, 'The commas set off extra information.'),
    ('cs-16-the-test-was-long-it', 'The test was long, it covered six chapters.', False, 'Two sentences joined by only a comma.'),
    ('cs-17-the-storm-passed-quickly-the', 'The storm passed quickly; the cleanup took weeks.', True, 'A semicolon can join two sentences.'),
    ('cs-18-the-coach-blew-the-whistle', 'The coach blew the whistle, the players ran to the line.', False, 'Two sentences joined by only a comma.'),
    ('cs-19-when-the-lights-went-out', 'When the lights went out, everyone reached for a phone.', True, '"When the lights went out" can\'t stand alone.'),
    ('cs-20-tickets-sold-out-in-an', 'Tickets sold out in an hour, so the band added a second show.', True, 'Comma plus "so" joins two sentences.'),
    ('cs-21-the-painting-is-old-it', 'The painting is old, it is still bright and clear.', False, 'Two sentences joined by only a comma.'),
    ('cs-22-owls-hunt-at-night-therefore', 'Owls hunt at night, therefore they rely on hearing.', False, '"Therefore" isn\'t a conjunction; this is a splice.'),
    ('cs-23-the-bridge-built-in-1932', 'The bridge, built in 1932, still carries heavy traffic.', True, 'The commas set off extra information.'),
    ('cs-24-i-wanted-to-join-the', "I wanted to join the club, I didn't have time.", False, 'Two sentences joined by only a comma.'),
]

# (key, text with ___, correct, [wrong...], why)
TRANSITIONS = [
    ('tm-01-even-so', 'The trail was steep and muddy. ___, we reached the top by noon.', 'Even so', ['Therefore', 'For example'], 'Reaching the top happened despite the trail: contrast.'),
    ('tm-02-as-a-result', 'The factory closed. ___, hundreds of workers needed new jobs.', 'As a result', ['However', 'Similarly'], 'Losing jobs follows from the closing: cause and effect.'),
    ('tm-03-for-instance', 'Some birds travel huge distances. ___, arctic terns fly from pole to pole.', 'For instance', ['Nevertheless', 'Therefore'], 'Terns are a specific example of the claim.'),
    ('tm-04-moreover', 'The plan is cheap. ___, it can be finished in a week.', 'Moreover', ['In contrast', 'Instead'], 'A second point in the same direction: addition.'),
    ('tm-05-in-contrast', 'Cats sleep up to sixteen hours a day. ___, giraffes sleep only a few.', 'In contrast', ['Moreover', 'As a result'], 'Two things compared that differ: contrast.'),
    ('tm-06-instead', 'He skipped the bus. ___, he rode his bike to school.', 'Instead', ['For example', 'Moreover'], 'One thing in place of another: replacement.'),
    ('tm-07-similarly', 'Owls hunt in the dark. ___, bats find food at night.', 'Similarly', ['However', 'Therefore'], 'Two things that are alike: comparison.'),
    ('tm-08-after-all', 'Bring a coat. ___, the forecast calls for snow.', 'After all', ['Instead', 'Similarly'], 'The second sentence gives the reason: support.'),
    ('tm-09-nevertheless', 'The first draft was rough. ___, the final essay won an award.', 'Nevertheless', ['For instance', 'Moreover'], 'Winning happened despite the rough draft: contrast.'),
    ('tm-10-consequently', 'The town built a new park. ___, more families visit downtown.', 'Consequently', ['For example', 'In contrast'], 'More visits follow from the park: cause and effect.'),
    ('tm-11-weeks-later', 'She planted the seeds in March. ___, the first sprouts appeared.', 'Weeks later', ['However', 'Similarly'], 'Events in time order: sequence.'),
    ('tm-12-however', 'Many apps are free. ___, they often show ads.', 'However', ['Therefore', 'For instance'], 'The second sentence qualifies the first: contrast.'),
    ('tm-13-ultimately', 'The team practiced daily. ___, they won the championship.', 'Ultimately', ['For example', 'Instead'], 'The final result after a process: conclusion.'),
    ('tm-14-for-this-reason', 'Some metals conduct heat well. ___, copper is used in cookware.', 'For this reason', ['Nevertheless', 'Similarly'], "Copper's use follows from conducting heat: cause."),
    ('tm-15-specifically', 'The map was outdated. ___, it showed roads that no longer exist.', 'Specifically', ['Moreover', 'Instead'], 'The second sentence gives the details: clarification.'),
    ('tm-16-still', 'Most frogs live near water. ___, some species live in dry deserts.', 'Still', ['Therefore', 'For instance'], 'Desert frogs go against the general rule: contrast.'),
]

CLUES = [
    ('cc-01-meticulous', 'The ___ editor checked every comma twice.', 'meticulous', ['careless', 'hasty'], 'Checking every comma twice means very careful.'),
    ('cc-02-ambiguous', 'The statement was ___: it could mean two different things.', 'ambiguous', ['precise', 'brief'], 'The colon explains it: two meanings.'),
    ('cc-03-barren', 'After the fire, the hillside was ___, with no plants at all.', 'barren', ['lush', 'crowded'], 'No plants at all means lifeless.'),
    ('cc-04-impartial', 'A good referee stays ___ and favors neither team.', 'impartial', ['biased', 'anxious'], 'Favoring neither team means fair.'),
    ('cc-05-tempered', 'Her excitement was ___ by the long wait ahead.', 'tempered', ['increased', 'revealed'], 'A long wait would soften excitement.'),
    ('cc-06-corroborated', "The second witness ___ the first one's story, adding the same details.", 'corroborated', ['contradicted', 'ignored'], 'Adding the same details supports the story.'),
    ('cc-07-tentative', 'Their plans were ___, since nobody knew if it would rain.', 'tentative', ['final', 'secret'], "Uncertain weather means plans weren't fixed."),
    ('cc-08-ubiquitous', 'Phones have become ___; nearly every student carries one.', 'ubiquitous', ['rare', 'expensive'], 'Nearly everyone means found everywhere.'),
    ('cc-09-mitigate', 'Planting trees can ___ summer heat on city streets.', 'mitigate', ['worsen', 'measure'], 'Trees make heat less severe.'),
    ('cc-10-disparate', 'The panel brought together ___ views that rarely agree.', 'disparate', ['identical', 'popular'], 'Views that rarely agree are very different.'),
    ('cc-11-candid', 'His ___ review named every flaw in the plan.', 'candid', ['vague', 'polite'], 'Naming every flaw is honest and direct.'),
    ('cc-12-conceded', 'She finally ___ that the other plan was cheaper.', 'conceded', ['denied', 'forgot'], '"Finally" suggests admitting it reluctantly.'),
    ('cc-13-pragmatic', 'Instead of a perfect fix next year, they chose a ___ one now.', 'pragmatic', ['theoretical', 'risky'], 'Choosing what works now is practical.'),
    ('cc-14-undermined', "Constant interruptions ___ the speaker's argument.", 'undermined', ['strengthened', 'summarized'], 'Interruptions would weaken the argument.'),
    ('cc-15-scrutinized', 'Scientists ___ the data, looking for any error.', 'scrutinized', ['skimmed', 'deleted'], 'Looking for any error is examining closely.'),
    ('cc-16-novel', 'The startup tried a ___ approach no one had used before.', 'novel', ['familiar', 'costly'], 'No one had used it before means new.'),
]

BANKS = {"comma-splice-sprint": "binary", "transition-match": "choice", "context-clues": "choice"}
