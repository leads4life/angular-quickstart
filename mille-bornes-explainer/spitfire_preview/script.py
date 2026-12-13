"""Narration for the Spitfire Mk II steps 1-3 preview.
Part numbers and step order follow the Revell H-50 instruction sheet (steps 1-3, page 1).
`text` = caption; `say` = what the TTS speaks (numbers spelled out)."""

SCENE = dict(id="sp01", title="Spitfire Mk II: steps 1-3", tail=2.6, phrases=[
    dict(id="a", text="Let's build a Spitfire Mark Two, one step at a time.",
         say="Let's build a Spitfire Mark Two, one step at a time.", pause=0.45),
    dict(id="b", text="Step one. Take the two upper wing panels, parts 13 and 12.",
         say="Step one. Take the two upper wing panels, parts thirteen and twelve.", pause=0.4),
    dict(id="c", text="Lower them onto the wing base, part 7, one on each side.",
         say="Lower them onto the wing base, part seven, one on each side.", pause=0.55),
    dict(id="d", text="Step two. Seat the pilot, part 8, into the cockpit seat, part 9.",
         say="Step two. Seat the pilot, part eight, into the cockpit seat, part nine.", pause=0.55),
    dict(id="e", text="Step three. Drop the seat into the slot in the middle of the wing base.",
         say="Step three. Drop the seat into the slot in the middle of the wing base.", pause=0.6),
    dict(id="f", text="That's the cockpit in place. Next up, the fuselage halves.",
         say="That's the cockpit in place. Next up, the fuselage halves.", pause=0.2),
])
