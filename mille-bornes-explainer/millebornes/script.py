"""Narration script. `text` = caption and on-screen wording; `say` = spelling fed to the TTS
(phonetic respellings from the rulebook: Mille Bornes = "MEEL BORN", Coup Fourré = "Coo-Foo-Ray").
Rules page references are to the Parker Brothers rulebook, rules (c)1962, last revised 1988.
"""

MB = "Meel Born"
CF = "Coo Foo Ray"
SUBS = {"meel": "meal", "coo": "coo", "foo": "foo"}   # alignment-dictionary stand-ins

SCENES = [
    dict(id="s01", title="Three players, one road trip", phrases=[
        dict(id="a", text="Three players, one road trip, and a deck full of flat tires.",
             say="Three players, one road trip, and a deck full of flat tires.", pause=0.35),
        dict(id="b", text="This is Mille Bornes, the classic French racing card game.",
             say=f"This is {MB}, the classic French racing card game.", pause=0.35, align_subs=SUBS),
        dict(id="c", text="With three players, you race on your own instead of in teams,",
             say="With three players, you race on your own instead of in teams,", pause=0.15),
        dict(id="d", text="you remove five cards, and the trip is shorter, with a twist at the end.",
             say="you remove five cards, and the trip is shorter, with a twist at the end.", pause=0.35),
        dict(id="e", text="We're following the 1988 Parker Brothers rulebook. Newer printings can differ, so check yours.",
             say="We're following the nineteen eighty-eight Parker Brothers rulebook. Newer printings can differ, so check yours.",
             pause=0.3),
    ]),
    dict(id="s02", title="Prepare the deck", tail=1.6, phrases=[
        dict(id="a", text="First, the deck.", say="First, the deck.", pause=0.3),
        dict(id="b", text="Set aside the six score and reference cards.",
             say="Set aside the six score and reference cards.", pause=0.35),
        dict(id="c", text="For three players, also remove five hazards: one Stop, one Accident, one Out of Gas, one Flat Tire, and one Speed Limit.",
             say="For three players, also remove five hazards: one Stop, one Accident, one Out of Gas, one Flat Tire, and one Speed Limit.",
             pause=0.4),
        dict(id="d", text="That leaves 101 cards.", say="That leaves one hundred and one cards.", pause=0.2),
    ]),
    dict(id="s03", title="Set up the table", tail=1.4, phrases=[
        dict(id="a", text="Shuffle, then deal six cards to each player, one at a time, face down.",
             say="Shuffle, then deal six cards to each player, one at a time, face down.", pause=0.6),
        dict(id="b", text="The rest is the draw pile.", say="The rest is the draw pile.", pause=0.3),
        dict(id="c", text="Each player builds their own battle pile, speed pile, distance row and safety area.",
             say="Each player builds their own battle pile, speed pile, distance row, and safety area.", pause=0.4),
        dict(id="d", text="The player to the dealer's left goes first.",
             say="The player to the dealer's left goes first.", pause=0.2),
    ]),
    dict(id="s04", title="Taking a turn", phrases=[
        dict(id="a", text="On your turn, draw one card, then play one card or discard one. You always end your turn holding six.",
             say="On your turn, draw one card, then play one card or discard one. You always end your turn holding six."),
        dict(id="b", text="Every car starts stopped. To get moving, Maya plays a Roll card, the green light, on her battle pile. Her turn ends.",
             say="Every car starts stopped. To get moving, Maya plays a Roll card, the green light, on her battle pile. Her turn ends."),
        dict(id="c", text="Leo plays his own Roll. Sam can't use any of his cards yet, so he discards one face up.",
             say="Leo plays his own Roll. Sam can't use any of his cards yet, so he discards one face up."),
        dict(id="d", text="Back to Maya. With a green light showing, she plays 75 miles.",
             say="Back to Maya. With a green light showing, she plays seventy-five miles."),
        dict(id="e", text="Distance cards come in 25, 50, 75, 100 and 200. You may play at most two 200s in a hand, and you can never go past the target.",
             say="Distance cards come in twenty-five, fifty, seventy-five, one hundred, and two hundred. You may play at most two two-hundreds in a hand, and you can never go past the target."),
    ]),
    dict(id="s05", title="Hazards and remedies", phrases=[
        dict(id="a", text="Now the fun part. Leo plays a Flat Tire on top of Maya's Roll. Her car is stopped.",
             say="Now the fun part. Leo plays a Flat Tire on top of Maya's Roll. Her car is stopped."),
        dict(id="b", text="To fix it she plays the matching remedy, a Spare Tire, on her own battle pile.",
             say="To fix it she plays the matching remedy, a Spare Tire, on her own battle pile."),
        dict(id="c", text="But she still needs a fresh Roll card on a later turn before she can drive again.",
             say="But she still needs a fresh Roll card on a later turn before she can drive again."),
        dict(id="d", text="Out of Gas needs Gasoline. Flat Tire needs a Spare Tire. Accident needs Repairs. And Stop needs a Roll.",
             say="Out of Gas needs Gasoline. Flat Tire needs a Spare Tire. Accident needs Repairs. And Stop needs a Roll."),
        dict(id="e", text="Speed Limit is different. It goes on a separate speed pile and only slows you to 25s and 50s, until you cover it with End of Limit.",
             say="Speed Limit is different. It goes on a separate speed pile and only slows you to twenty-fives and fifties, until you cover it with End of Limit."),
    ]),
    dict(id="s06", title="Safety cards", phrases=[
        dict(id="a", text="Safety cards are your best defense. There is only one of each.",
             say="Safety cards are your best defense. There is only one of each."),
        dict(id="b", text="Extra Tank stops Out of Gas. Puncture-Proof stops Flat Tire. Driving Ace stops Accident. Right of Way stops both Stop and Speed Limit.",
             say="Extra Tank stops Out of Gas. Puncture Proof stops Flat Tire. Driving Ace stops Accident. Right of Way stops both Stop and Speed Limit."),
        dict(id="c", text="A safety cures that hazard and protects you for the rest of the hand. With Right of Way, you never need a Roll card again.",
             say="A safety cures that hazard and protects you for the rest of the hand. With Right of Way, you never need a Roll card again."),
        dict(id="d", text="And whenever you play a safety, you draw and take another turn.",
             say="And whenever you play a safety, you draw and take another turn."),
    ]),
    dict(id="s07", title="Coup Fourré", phrases=[
        dict(id="a", text="Here's the move everyone loves. Sam plays an Accident on Leo. But Leo is holding Driving Ace.",
             say="Here's the move everyone loves. Sam plays an Accident on Leo. But Leo is holding Driving Ace."),
        dict(id="b", text="He immediately calls Coup Fourré, French for counter-thrust, and lays Driving Ace sideways in his safety area.",
             say=f"He immediately calls {CF}, French for counter thrust, and lays Driving Ace sideways in his safety area.",
             align_subs=SUBS),
        dict(id="c", text="The Accident goes to the discard pile. Leo scores 100 for the safety plus 300 for the Coup Fourré.",
             say=f"The Accident goes to the discard pile. Leo scores one hundred for the safety, plus three hundred for the {CF}.",
             align_subs=SUBS),
        dict(id="d", text="Then Leo takes the next turn. Maya, who sat between them in turn order, loses her turn.",
             say="Then Leo takes the next turn. Maya, who sat between them in turn order, loses her turn."),
    ]),
    dict(id="s08", title="Finish and extension", phrases=[
        dict(id="a", text="With three players, the trip is 700 miles, and you must land on it exactly.",
             say="With three players, the trip is seven hundred miles, and you must land on it exactly."),
        dict(id="b", text="Maya plays a 100 to reach exactly 700. Now she decides: end the hand, or call Extension and race on to 1,000.",
             say="Maya plays a one hundred to reach exactly seven hundred. Now she decides: end the hand, or call Extension and race on to one thousand."),
        dict(id="c", text="If she extends and is first to 1,000, she earns 200 more. If someone else gets there first, each opponent gets the 200 instead.",
             say="If she extends and is first to one thousand, she earns two hundred more. If someone else gets there first, each opponent gets the two hundred instead."),
        dict(id="d", text="And if Extension is called but the cards run out before anyone reaches 1,000, nobody gets the trip bonus.",
             say="And if Extension is called but the cards run out before anyone reaches one thousand, nobody gets the trip bonus."),
    ]),
    dict(id="s09", title="Scoring", phrases=[
        dict(id="a", text="Maya plays it safe and ends the hand at 700. Let's score.",
             say="Maya plays it safe and ends the hand at seven hundred. Let's score."),
        dict(id="b", text="Maya: 700 for miles, 400 for the completed trip, 100 for her Right of Way, and 300 for a safe trip with no 200s. That's 1,500.",
             say="Maya: seven hundred for miles, four hundred for the completed trip, one hundred for her Right of Way, and three hundred for a safe trip with no two-hundreds. That's fifteen hundred."),
        dict(id="c", text="Leo: 525 miles, plus 400 for Driving Ace and his Coup Fourré: 925. Sam: 450 miles.",
             say=f"Leo: five hundred twenty-five miles, plus four hundred for Driving Ace and his {CF}: nine hundred twenty-five. Sam: four hundred fifty miles.",
             align_subs=SUBS),
        dict(id="d", text="Keep a running total. Play more hands, and the first player to reach 5,000 points wins.",
             say="Keep a running total. Play more hands, and the first player to reach five thousand points wins."),
    ]),
    dict(id="s10", title="Recap", phrases=[
        dict(id="a", text="Quick recap for three players. Remove one Stop, Accident, Out of Gas, Flat Tire and Speed Limit.",
             say="Quick recap for three players. Remove one Stop, Accident, Out of Gas, Flat Tire, and Speed Limit."),
        dict(id="b", text="Deal six each. Race to exactly 700, then choose whether to extend to 1,000.",
             say="Deal six each. Race to exactly seven hundred, then choose whether to extend to one thousand."),
        dict(id="c", text="Now shuffle up and hit the road!", say="Now shuffle up and hit the road!"),
    ]),
]

SAMPLE_SCENES = ["s02", "s03"]

# Timing tweaks (pause after a phrase / scene tail) so demonstrations have room to land.
PAUSES = {
    ("s01", "e"): 0.3,
    ("s04", "b"): 0.5, ("s04", "c"): 0.4, ("s04", "d"): 1.0,
    ("s05", "a"): 1.6, ("s05", "b"): 0.5, ("s05", "c"): 0.5, ("s05", "d"): 0.6,
    ("s06", "a"): 0.3, ("s06", "b"): 2.4, ("s06", "c"): 0.3, ("s06", "d"): 1.4,
    ("s07", "a"): 0.4, ("s07", "b"): 0.4, ("s07", "c"): 0.4, ("s07", "d"): 1.0,
    ("s08", "a"): 0.5, ("s08", "b"): 0.6, ("s08", "c"): 0.6,
    ("s09", "a"): 0.4, ("s09", "b"): 0.6, ("s09", "c"): 0.6,
    ("s10", "a"): 0.5, ("s10", "b"): 0.5,
}
TAILS = {"s01": 0.8, "s07": 1.2, "s08": 1.4, "s09": 1.6, "s10": 3.4}
ALIGN_FIX = {("s05", "a"): {"maya's": "maya"}}

for _s in SCENES:
    if _s["id"] in TAILS:
        _s["tail"] = TAILS[_s["id"]]
    for _p in _s["phrases"]:
        if (_s["id"], _p["id"]) in PAUSES:
            _p["pause"] = PAUSES[(_s["id"], _p["id"])]
        if (_s["id"], _p["id"]) in ALIGN_FIX:
            _p["align_subs"] = {**_p.get("align_subs", {}), **ALIGN_FIX[(_s["id"], _p["id"])]}
