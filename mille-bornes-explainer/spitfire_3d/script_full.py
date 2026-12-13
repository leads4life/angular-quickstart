"""Full narration for the Spitfire Mk II 3D guide: intro, steps 1-18, painting/decals, outro.
Part numbers and step order follow the Revell H-50 sheet (page 2). The sheet has almost no text, so the wording and
every tip are written by us, not taken from the sheet. `text` = caption, `say` = spoken form (numbers spelled out).
Parts whose purpose the sheet does not name (14, 15, 16, 17, 18, 19, 20, 21, 26) are described by number and
position only. Check those against the pictures before the final render (see FULL_PLAN.md)."""


def P(i, text, say=None, pause=0.4):
    return dict(id=i, text=text, say=say or text, pause=pause)


SCENES = [
    dict(id="f00", title="Intro", lead=0.5, tail=0.5, phrases=[
        P("a", "Let's build the Revell Spitfire Mark Two.", pause=0.35),
        P("b", "You'll need hobby cutters, a craft knife, and plastic cement.", pause=0.35),
        P("c", "The sheet lists three paints: light blue, matt olive green, and matt earth.", pause=0.35),
        P("d", "Take your time, and let's begin.", pause=0.2),
    ]),
    dict(id="f01", title="Steps 1-3", lead=0.3, tail=0.5, phrases=[
        P("b", "Step one. Take the two upper wing panels, parts 13 and 12.",
          "Step one. Take the two upper wing panels, parts thirteen and twelve."),
        P("c", "Lower them onto the wing base, part 7, one on each side.",
          "Lower them onto the wing base, part seven, one on each side.", 0.5),
        P("d", "Step two. Seat the pilot, part 8, into the cockpit seat, part 9.",
          "Step two. Seat the pilot, part eight, into the cockpit seat, part nine."),
        P("d2", "Tip: paint the pilot and the cockpit before you glue anything shut.", pause=0.5),
        P("e", "Step three. Drop the seat into the slot in the middle of the wing base.", pause=0.2),
    ]),
    dict(id="f02", title="Steps 4-5", lead=0.3, tail=0.5, phrases=[
        P("a", "Step four. Join the two fuselage halves, parts 10 and 11.",
          "Step four. Join the two fuselage halves, parts ten and eleven."),
        P("b", "Tip: test-fit them first, with no glue, to be sure the edges meet cleanly.", pause=0.45),
        P("b2", "Then brush a thin line of cement along the edge, and press the halves together.", pause=0.5),
        P("c", "Step five. Lower the fuselage onto the wing, right over the seat.", pause=0.45),
        P("d", "Press down gently, and the airframe is taking shape.", pause=0.2),
    ]),
    dict(id="f03", title="Steps 6-9", lead=0.3, tail=0.5, phrases=[
        P("a", "Step six. Turn to the small parts: 19 and 20 go on the wing, and 14 and 15 on top.",
          "Step six. Now the small parts: nineteen and twenty go on the wing, and fourteen and fifteen on top."),
        P("b", "Tip: cut small parts from the sprue slowly, then trim the nub with the knife.", pause=0.45),
        P("c", "Step seven. Turn the model over. Fit part 17 and part 21 underneath.",
          "Step seven. Turn the model over. Fit part seventeen and part twenty-one underneath."),
        P("d", "Step eight. Parts 26, 16 and 18 go on the underside, in their marked places.",
          "Step eight. Parts twenty-six, sixteen and eighteen go on the underside, in their marked places."),
        P("e", "Step nine is your choice. A shows the wheels down; B shows them up, for a flying display.",
          "Step nine is your choice. A shows the wheels down. B shows them up, for a flying display.", 0.2),
    ]),
    dict(id="f04", title="Steps 10-14", lead=0.3, tail=0.5, phrases=[
        P("a", "Step ten. Build a wheel from parts 1, 2 and 3. Do not cement it.",
          "Step ten. Build a wheel from parts one, two and three. Do not cement it."),
        P("b", "Leaving the wheel unglued lets it turn.", pause=0.45),
        P("c", "Step eleven, for wheels down. Fit the leg into the wing underside.", pause=0.45),
        P("d", "Step twelve. The second wheel is parts 4, 5 and 6. Again, no cement.",
          "Step twelve. The second wheel is parts four, five and six. Again, no cement."),
        P("e", "Step thirteen. Fit it into the other side, so both legs match.", pause=0.45),
        P("f", "Step fourteen is the wheels-up option, if you chose B.",
          "Step fourteen is the wheels-up option, if you chose B.", 0.2),
    ]),
    dict(id="f05", title="Steps 15-18", lead=0.3, tail=0.5, phrases=[
        P("a", "Step fifteen. Fit the canopy, parts 22 and 25, over the cockpit.",
          "Step fifteen. Fit the canopy, parts twenty-two and twenty-five, over the cockpit."),
        P("b", "Tip: use only a tiny dab of cement here, so the clear plastic stays clear.", pause=0.45),
        P("c", "Step sixteen. Put the spinner, part 30, onto the propeller, part 27.",
          "Step sixteen. Put the spinner, part thirty, onto the propeller, part twenty-seven."),
        P("d", "Step seventeen. Add parts 28 and 29 behind the propeller. No cement, so it can spin.",
          "Step seventeen. Add parts twenty-eight and twenty-nine behind the propeller. No cement, so it can spin."),
        P("e", "Step eighteen. Slide the propeller into the nose.", pause=0.45),
        P("f", "And the airframe is complete.", pause=0.2),
    ]),
    dict(id="f06", title="Paint and decals", lead=0.3, tail=0.5, phrases=[
        P("a", "Now the finish. The sheet shows light blue underneath.",
          "Now the finish. The sheet shows light blue underneath.", 0.4),
        P("b", "The top is matt olive green and matt earth, in the camouflage pattern.", pause=0.4),
        P("c", "Tip: paint the parts on the sprue before you cut them off, where you can.", pause=0.45),
        P("d", "For the decals: cut each one out, dip it in water, then slide it into place.",
          "For the decals: cut each one out, dip it in water, then slide it into place.", 0.45),
        P("e", "Press down with your fingers, and blot it dry.", pause=0.2),
    ]),
    dict(id="f07", title="Outro", lead=0.3, tail=2.2, phrases=[
        P("a", "And there it is: your Supermarine Spitfire Mark Two.", pause=0.4),
        P("b", "Thanks for building along!", pause=0.2),
    ]),
]
