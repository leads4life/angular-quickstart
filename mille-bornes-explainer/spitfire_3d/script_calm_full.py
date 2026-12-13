"""FULL relaxing narration (steps 1-18, paint and decals, outro). Scenes sp00-sp02 are identical to script_calm.py; c03-c06 and the full outro o3d are new.
Original note: Relaxing, hypnotic preview narration (voice af_heart, slow). Same scene and phrase ids and the same key words as before
(cutters, knife, cement, light, olive, earth, thirteen, twelve, base, onto, eight, seat, into, drop, slot, middle, halves, fit,
edges, brush, edge, press, lower, gently, wheels, propeller, decals) so the 3D animation timing (timeline.py) still lines up.
Each key word must stay in its phrase, and the first occurrence is the one used."""
def P(i, text, say=None, pause=1.0):
    return dict(id=i, text=text, say=say or text, pause=pause)

SCENES = [
    dict(id="sp00", title="Intro", lead=0.9, tail=1.0, phrases=[
        P("a", "Welcome. Today, we're going to build a little Spitfire, slowly, in a very relaxing way. Quiet, and calm, and unhurried.", pause=1.6),
        P("b", "On the table, we have our cutters, a craft knife, and a little cement. Nothing to rush. Nothing to worry about.", pause=1.3),
        P("c", "And three soft colours: light blue, olive green, and earth. Soft, and calm, and easy.", pause=1.4),
        P("d", "Now, let's begin.", pause=0.8),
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
        P("d", "Press down, gently, and the airframe is taking shape, quietly.", pause=0.7),
    ]),
    dict(id="c03", title="Steps 6-9", lead=0.6, tail=1.0, phrases=[
        P("a", "Next, step six. The two tailplanes, parts 14 and 15, rest onto the tail. Soft, and steady.",
          "Next, step six. The two tailplanes, parts fourteen and fifteen, rest onto the tail. Soft, and steady.", 1.3),
        P("b", "And the little exhaust stacks, parts 19 and 20, settle along each side of the nose.",
          "And the little exhaust stacks, parts nineteen and twenty, settle along each side of the nose.", 1.4),
        P("c", "A gentle tip: cut small parts from the sprue slowly, and smooth the little nub with the knife.", pause=1.6),
        P("d", "And now, step seven. We turn the model over. Part 17 fits under the wing, and part 21, the tail wheel, goes beneath the tail.",
          "And now, step seven. We turn the model over. Part seventeen fits under the wing, and part twenty-one, the tail wheel, goes beneath the tail.", 1.6),
        P("e", "Step eight. Parts 26, 16 and 18 find their places, underneath the wing. Quietly, one by one.",
          "Step eight. Parts twenty-six, sixteen and eighteen find their places, underneath the wing. Quietly, one by one.", 1.5),
        P("f", "And for step nine, there is a choice. Wheels down, or wheels up, tucked away. Whichever feels right.", pause=0.8),
    ]),
    dict(id="c04", title="Steps 10-14", lead=0.6, tail=1.0, phrases=[
        P("a", "Now, step ten. A wheel, from parts 1, 2 and 3. The leg, the tire, and the hub cap. No cement, so it can turn.",
          "Now, step ten. A wheel, from parts one, two and three. The leg, the tire, and the hub cap. No cement, so it can turn.", 1.5),
        P("b", "Slow, and smooth. Let it roll, just a little.", pause=1.5),
        P("c", "Step eleven, for wheels down. The leg slides into its socket, beneath the wing.", pause=1.4),
        P("d", "And for step twelve, the second wheel, parts 4, 5 and 6. Again, no cement.",
          "And for step twelve, the second wheel, parts four, five and six. Again, no cement.", 1.3),
        P("e", "Step thirteen. It slides into the other wing, so both legs match. Even, and calm.", pause=1.5),
        P("f", "Step fourteen is for wheels up, if you chose that one. Tucked away, out of sight.", pause=0.8),
    ]),
    dict(id="c05", title="Steps 15-18", lead=0.6, tail=1.0, phrases=[
        P("a", "Next, step fifteen. The canopy, part 22, rests over the cockpit, and the little aerial mast, part 25, just behind it.",
          "Next, step fifteen. The canopy, part twenty-two, rests over the cockpit, and the little aerial mast, part twenty-five, just behind it.", 1.5),
        P("b", "A gentle tip: only a tiny dab of cement here, so the clear plastic stays clear.", pause=1.6),
        P("c", "And now, step sixteen. The spinner, part 30, settles onto the propeller, part 27.",
          "And now, step sixteen. The spinner, part thirty, settles onto the propeller, part twenty-seven.", 1.4),
        P("d", "Step seventeen. Parts 28 and 29 slide onto the shaft. No cement, so it can spin, freely.",
          "Step seventeen. Parts twenty-eight and twenty-nine slide onto the shaft. No cement, so it can spin, freely.", 1.5),
        P("e", "And for step eighteen, the propeller goes into the nose. Slowly. Softly.", pause=1.5),
        P("f", "And the little airframe is complete.", pause=0.8),
    ]),
    dict(id="c06", title="Paint and decals", lead=0.6, tail=1.0, phrases=[
        P("a", "Now, the finish. Light blue underneath, soft and pale.", pause=1.3),
        P("b", "And on top, olive green and earth, in a gentle camouflage pattern.", pause=1.4),
        P("c", "A gentle tip: paint the parts while they're still on the sprue, where you can.", pause=1.6),
        P("d", "And the decals. Cut each one out, dip it in water, and slide it into place. Nice and slow.", pause=1.6),
        P("e", "Press softly, and blot it dry. And the little Spitfire is finished.", pause=0.8),
    ]),
    dict(id="o3d", title="Outro", lead=0.6, tail=2.6, phrases=[
        P("a", "And there it is. Your Spitfire. Built slowly, and calmly, one little step at a time.", pause=1.5),
        P("b", "Thank you for building along. Rest easy.", pause=0.5),
    ]),
]
