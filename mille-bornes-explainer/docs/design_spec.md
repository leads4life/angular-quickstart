# Visual design specification

- **Canvas:** 1920×1080 design space, 30 fps. Preview renders the same frames at 1/3 scale (640×360).
- **Setting:** overhead tabletop. A dark walnut rim surrounds deep teal felt (radial #2b7c69 → #123d34), with a thin gold inlay and a faint dashed road loop as the table's motif.
- **Seats:** Maya bottom (coral #ff6b5b), Leo left (blue #3ab0ff), Sam right (amber #ffc23d). Each player has a pill name plate with a car glyph; the dealer gets a chip.
- **Cards (original art, drawn in code):** cream face with a category colour band.
  Hazard red #e5484d · Remedy green #2a9d63 · Safety gold #e0a21b (thicker border + shield badge) · Distance blue #2e6fe0 with milestone-shaped numerals (tinted cap per value) · Not-in-play grey.
  Icons: traffic lights (Stop/Roll), fuel gauge on E, fuel can, flat or spare tire, collision, wrench, 50 sign with/without strike, steering wheel, priority diamond. The back is navy with a winding road and a 1000 milestone.
  None of it is traced from or styled on the published card art, and there are no Hasbro or Parker Brothers marks.
- **Type:** Inter Black/ExtraBold for labels, instructional labels, tags and banners at 20 px or larger at 1080p (readable on phones); text printed inside the cards is smaller and backs up the icon and colour. Captions are delivered as SRT rather than burned in.
- **HUD:** a step chip top-left (number + title), a red rule banner top-centre for rule callouts, pill count badges, cream caption tags.
- **Motion:** cards fly on arcs with lift (bigger, softer shadow mid-flight) and flip by horizontal squash. Ease in-out for moves, out-back for pops. Each beat is keyed to the aligned spoken word, usually leading it by 0.05–0.15 s. There is no idle decorative motion.
- **Continuity:** one deck, one table and one hand state across scenes. Each scene starts where the previous one ended (e.g. the s02 deck position and scale are the s03 starting point).
- **Reusable engine (`engine/`):** easing and keyframe tracks, a `CardActor` with chained moves, flips, lift and glow, skia drawing helpers, TTS + forced alignment, SFX synth, music synth, ducking mixer, two-pass loudness normalisation, an SRT writer, and a parallel frame renderer. Game-specific code lives in `millebornes/`.
