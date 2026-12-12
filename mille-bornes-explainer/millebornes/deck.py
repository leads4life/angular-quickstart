"""Deck composition, verified against the Parker Brothers rulebook (rules (c)1962, revised 1988), pp. 2 and 16."""

DISTANCE = {25: 10, 50: 10, 75: 10, 100: 12, 200: 4}           # 46 distance cards (p.2)
HAZARDS = {"Out of Gas": 3, "Flat Tire": 3, "Accident": 3, "Speed Limit": 4, "Stop": 5}       # 18
REMEDIES = {"Gasoline": 6, "Spare Tire": 6, "Repairs": 6, "End of Limit": 6, "Roll": 14}      # 38
SAFETIES = {"Extra Tank": 1, "Puncture-Proof": 1, "Driving Ace": 1, "Right of Way": 1}       # 4
NOT_IN_PLAY = 6                                                 # 3 score cards + 3 card guides
TOTAL_IN_BOX = 112

THREE_PLAYER_REMOVE = ["Stop", "Accident", "Out of Gas", "Flat Tire", "Speed Limit"]  # p.16, rule A
TRIP_3P = 700           # p.16 rule B
EXTENSION_TRIP = 1000   # p.16 rule C
HAND_SIZE = 6           # p.6 Setup step 3
MAX_200S = 2            # p.7

# hazard -> (remedy, safety)  (p.3 figure; Right of Way covers Stop and Speed Limit)
RELATIONS = {
    "Out of Gas": ("Gasoline", "Extra Tank"),
    "Flat Tire": ("Spare Tire", "Puncture-Proof"),
    "Accident": ("Repairs", "Driving Ace"),
    "Stop": ("Roll", "Right of Way"),
    "Speed Limit": ("End of Limit", "Right of Way"),
}

SCORING = {  # p.15 (+ p.16 C for extension)
    "trip": 400, "safety": 100, "all_four_safeties": 300, "coup_fourre": 300,
    "delayed_action": 300, "safe_trip": 300, "shut_out": 500, "extension": 200, "game": 5000,
}


def play_cards():
    return sum(DISTANCE.values()) + sum(HAZARDS.values()) + sum(REMEDIES.values()) + sum(SAFETIES.values())


def three_player_deck():
    hz = dict(HAZARDS)
    for name in THREE_PLAYER_REMOVE:
        hz[name] -= 1
    return sum(DISTANCE.values()) + sum(hz.values()) + sum(REMEDIES.values()) + sum(SAFETIES.values())


assert sum(DISTANCE.values()) == 46
assert sum(HAZARDS.values()) == 18 and sum(REMEDIES.values()) == 38 and sum(SAFETIES.values()) == 4
assert play_cards() + NOT_IN_PLAY == TOTAL_IN_BOX == 112
assert play_cards() == 106 and three_player_deck() == 101
assert three_player_deck() - 3 * HAND_SIZE == 83
