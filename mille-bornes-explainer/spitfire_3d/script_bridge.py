"""Generic bridge narration between kits in the 20-minute compilation, laid over a plain fade. Says nothing about what comes next. Relaxing words only, no body instructions. Same voice (af_heart, speed 0.82)."""
def P(i, text, say=None, pause=1.0):
    return dict(id=i, text=text, say=say or text, pause=pause)

SCENES = [
    dict(id="br", title="Bridge", lead=0.8, tail=1.2, phrases=[
        P("a", "And there it rests. Quiet, and finished.", pause=1.6),
        P("b", "Nothing left to do, but rest. And now, something new.", pause=0.8),
    ]),
]
