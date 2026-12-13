"""Calm preview narration (voice af_heart, slow). Same scene and phrase ids and the same key words as the original preview
(cutters, knife, cement, light, olive, earth, thirteen, twelve, base, onto, eight, seat, into, drop, slot, middle,
fuselage, wheels, propeller, decals) so the 3D animation timing (timeline.py) still lines up."""
def P(i, text, say=None, pause=0.9):
    return dict(id=i, text=text, say=say or text, pause=pause)

SCENES = [
    dict(id="sp00", title="Intro", lead=0.8, tail=0.8, phrases=[
        P("a", "Hello, and welcome. Let's build a little Revell Spitfire together.", pause=1.0),
        P("b", "You'll need hobby cutters, a craft knife, and a little plastic cement.", pause=1.0),
        P("c", "And three paints: light blue, matt olive green, and matt earth.", pause=1.0),
        P("d", "One honest note: this old sheet has almost no words, so I'm reading the drawings like a detective. Where it's a best guess, I'll say so.", pause=0.6),
    ]),
    dict(id="sp01", title="Steps 1-3", lead=0.6, tail=0.9, phrases=[
        P("b", "Step one. Two upper wing panels, parts 13 and 12.",
          "Step one. Two upper wing panels, parts thirteen and twelve.", 1.0),
        P("c", "Lower them down gently, onto the wing base, one on each side.", pause=1.6),
        P("d", "Step two. The pilot, part 8, goes into the seat, part 9.",
          "Step two. The pilot, part eight, goes into the seat, part nine.", 0.9),
        P("d2", "Tip: paint the pilot and the cockpit before you glue anything shut.", pause=1.0),
        P("e", "Step three. Now we drop the seat, softly, into the slot in the middle of the wing base.", pause=0.6),
    ]),
    dict(id="sp02", title="Steps 4-5", lead=0.6, tail=0.9, phrases=[
        P("a", "Step four. Take the two fuselage halves, parts 10 and 11.",
          "Step four. Take the two fuselage halves, parts ten and eleven.", 1.0),
        P("b", "Tip: test-fit them first, with no glue, to see the edges meet cleanly.", pause=1.4),
        P("b2", "Then brush a thin line of cement along the edge, and press the halves together.", pause=1.6),
        P("c", "Step five. Lower the fuselage onto the wing, right over the seat.", pause=1.4),
        P("d", "Press down gently, and the airframe is taking shape.", pause=0.6),
    ]),
    dict(id="o3d", title="Outro", lead=0.6, tail=2.4, phrases=[
        P("a", "That's the wings and the cockpit done. Three easy steps.", pause=1.0),
        P("b", "Next time: the fuselage, the wheels, the propeller, and the decals.", pause=1.0),
        P("c", "Thanks for building along.", pause=0.4),
    ]),
]
