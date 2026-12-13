"""Narration for the one-minute Spitfire Mk II guide: intro, steps 1-5, outro.
Part numbers and step order follow the Revell H-50 instruction sheet. `text` = caption, `say` = spoken form."""

SCENES = [
    dict(id="sp00", title="Intro", lead=0.5, tail=0.5, phrases=[
        dict(id="a", text="Let's build the Revell Spitfire Mark Two.", say="Let's build the Revell Spitfire Mark Two.", pause=0.35),
        dict(id="b", text="You'll need hobby cutters, a craft knife, and plastic cement.",
             say="You'll need hobby cutters, a craft knife, and plastic cement.", pause=0.35),
        dict(id="c", text="The sheet lists three paints: light blue, matt olive green, and matt earth.",
             say="The sheet lists three paints: light blue, matt olive green, and matt earth.", pause=0.2),
    ]),
    dict(id="sp01", title="Steps 1-3", lead=0.3, tail=0.5, phrases=[
        dict(id="b", text="Step one. Take the two upper wing panels, parts 13 and 12.",
             say="Step one. Take the two upper wing panels, parts thirteen and twelve.", pause=0.4),
        dict(id="c", text="Lower them onto the wing base, part 7, one on each side.",
             say="Lower them onto the wing base, part seven, one on each side.", pause=0.5),
        dict(id="d", text="Step two. Seat the pilot, part 8, into the cockpit seat, part 9.",
             say="Step two. Seat the pilot, part eight, into the cockpit seat, part nine.", pause=0.4),
        dict(id="d2", text="Tip: paint the pilot and the cockpit before you glue anything shut.",
             say="Tip: paint the pilot and the cockpit before you glue anything shut.", pause=0.5),
        dict(id="e", text="Step three. Drop the seat into the slot in the middle of the wing base.",
             say="Step three. Drop the seat into the slot in the middle of the wing base.", pause=0.2),
    ]),
    dict(id="sp02", title="Steps 4-5", lead=0.3, tail=0.5, phrases=[
        dict(id="a", text="Step four. Join the two fuselage halves, parts 10 and 11.",
             say="Step four. Join the two fuselage halves, parts ten and eleven.", pause=0.4),
        dict(id="b", text="Tip: test-fit them first, with no glue, to be sure the edges meet cleanly.",
             say="Tip: test-fit them first, with no glue, to be sure the edges meet cleanly.", pause=0.45),
        dict(id="b2", text="Then brush a thin line of cement along the edge, and press the halves together.",
             say="Then brush a thin line of cement along the edge, and press the halves together.", pause=0.5),
        dict(id="c", text="Step five. Lower the fuselage onto the wing, right over the seat.",
             say="Step five. Lower the fuselage onto the wing, right over the seat.", pause=0.45),
        dict(id="d", text="Press down gently, and the airframe is taking shape.",
             say="Press down gently, and the airframe is taking shape.", pause=0.2),
    ]),
    dict(id="sp03", title="Outro", lead=0.3, tail=2.2, phrases=[
        dict(id="a", text="That's the cockpit, wings and fuselage joined in five easy steps.",
             say="That's the cockpit, wings and fuselage joined in five easy steps.", pause=0.4),
        dict(id="b", text="Up next: the wheels, the propeller, and the decals.",
             say="Up next: the wheels, the propeller, and the decals.", pause=0.45),
        dict(id="c", text="Thanks for building along!", say="Thanks for building along!", pause=0.2),
    ]),
]
