# Simulation assumptions

The [generator](../generate.py) uses three separate random streams for enrolment, assignment and behaviour. Varying the journey logic doesn't change who was assigned to which arm at a given seed.

Daily volume varies around 2,600 learners on weekdays and 2,250 at weekends. Each learner enters once, with one unfinished lesson. The simulation allows up to five visits, including returns on another device. It records events until the common data cutoff, so some events fall outside an individual learner's seven-day window.

A card may not render, and some impression events are missing even when a click is recorded. Returning learners can reach a lesson without using the card. The event log alone doesn't distinguish every missing impression from a genuine lack of exposure.

The new layout changes the chances of selecting each action. The simulation also varies the likelihood of returning, playing a lesson and completing it. It doesn't assign a different completion probability to a learner simply because they received the button. Any difference can arise through the route taken, the mix of learners who play the lesson and random variation.

The model covers one course per learner and at most one card click per visit. It doesn't model course difficulty, learning outcomes, longer-term retention or interactions between learners. No production observations were used to select parameters.
