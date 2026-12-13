"""Relaxing, hypnotic preview narration (voice af_heart, slow). Same scene and phrase ids and the same key words as before
(cutters, knife, cement, light, olive, earth, thirteen, twelve, base, onto, eight, seat, into, drop, slot, middle, halves, fit,
edges, brush, edge, press, lower, gently, wheels, propeller, decals) so the 3D animation timing (timeline.py) still lines up.
Each key word must stay in its phrase, and the first occurrence is the one used."""
def P(i, text, say=None, pause=1.0):
    return dict(id=i, text=text, say=say or text, pause=pause)

SCENES = [
    dict(id="sp00", title="Intro", lead=0.9, tail=1.0, phrases=[
        P("a", "Welcome. Today, we're going to build a little Spitfire, slowly, in a very relaxing way. Let your shoulders drop, and take a slow, easy breath.", pause=1.6),
        P("b", "On the table, we have our cutters, a craft knife, and a little cement. Nothing to rush. Nothing to worry about.", pause=1.3),
        P("c", "And three soft colours: light blue, olive green, and earth. With each part, let yourself relax a little more.", pause=1.4),
        P("d", "This old sheet has hardly any words, so we'll read the drawings slowly, like a detective. And where it's only a best guess, I'll let you know. Now, let's begin.", pause=0.8),
    ]),
    dict(id="sp01", title="Steps 1-3", lead=0.6, tail=1.0, phrases=[
        P("b", "Let's begin with step one. Two wing panels, parts 13 and 12. Nice and slow.",
          "Let's begin with step one. Two wing panels, parts thirteen and twelve. Nice and slow.", 1.2),
        P("c", "Lower them down, gently, onto the wing base. One on each side. And let them rest.", pause=1.9),
        P("d", "And now, step two. The pilot, part 8, settles into the seat, part 9.",
          "And now, step two. The pilot, part eight, settles into the seat, part nine.", 1.1),
        P("d2", "A gentle tip: paint the pilot and the cockpit first, before anything is glued shut.", pause=1.3),
        P("e", "And for step three, softly, we drop the seat into the slot, right in the middle of the wing base.", pause=0.7),
    ]),
    dict(id="sp02", title="Steps 4-5", lead=0.6, tail=1.0, phrases=[
        P("a", "Next, step four. Two fuselage halves, parts 10 and 11. Smooth, and quiet.",
          "Next, step four. Two fuselage halves, parts ten and eleven. Smooth, and quiet.", 1.2),
        P("b", "A gentle tip: fit them together first, with no glue, and watch the edges meet.", pause=1.6),
        P("b2", "Then, slowly, brush a thin line of cement along the edge, and press the halves together.", pause=1.8),
        P("c", "And now, step five. Lower the fuselage, slowly, onto the wing, right over the seat.", pause=1.5),
        P("d", "Press down, gently, and feel the airframe taking shape.", pause=0.7),
    ]),
    dict(id="o3d", title="Outro", lead=0.6, tail=2.6, phrases=[
        P("a", "Take one more slow breath. The wings, the cockpit, the fuselage. All done, in five easy steps.", pause=1.2),
        P("b", "Next time: the wheels, the propeller, and the decals.", pause=1.2),
        P("c", "Thank you for building along. Rest easy.", pause=0.5),
    ]),
]
