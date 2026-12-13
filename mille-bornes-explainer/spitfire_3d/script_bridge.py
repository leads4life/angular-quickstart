"""Bridge narration between kits in the 20-minute compilation: finished model goes on a display stand, the mat is brushed clean,
the next kit box slides in. Relaxing words only, no body instructions. Same voice (af_heart, speed 0.82)."""
def P(i, text, say=None, pause=1.0):
    return dict(id=i, text=text, say=say or text, pause=pause)

SCENES = [
    dict(id="br", title="Bridge", lead=0.8, tail=1.2, phrases=[
        P("a", "And there it rests. Quiet, and finished, ready for the shelf.", pause=1.6),
        P("b", "A soft brush, and a clean mat. Nothing left on the table, but calm.", pause=1.8),
        P("c", "And now, a new box, waiting. Let's begin again.", pause=0.8),
    ]),
]
