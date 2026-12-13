# Spitfire Mk II: full 3D guide plan

Script: `script_full.py` (8 scenes, 454 spoken words, about 4 min of video with pauses and ASMR gaps). Nothing below has been built or rendered yet except steps 1-5 and the intro and outro.

## Scene list
| Scene | Content | 3D parts that already exist | New modelling needed |
|---|---|---|---|
| f00 Intro | tools, paints | yes | none |
| f01 Steps 1-3 | wings, pilot, seat | yes | none |
| f02 Steps 4-5 | fuselage halves, join | fuselage in 3D is one piece; split into halves | halves, top-down join, dry-fit |
| f03 Steps 6-9 | small parts, underside, gear choice | no | parts 14-21, 26, upside-down turn |
| f04 Steps 10-14 | wheels and legs | one wheel prop | wheel, leg, hub, tire (x2), gear-up |
| f05 Steps 15-18 | canopy, propeller, spinner | propeller prop | canopy, spinner, parts 28/29, nose |
| f06 Paint, decals | camouflage, decals | pots only | paint pass, decal slide-in |
| f07 Outro | finished model | no | finished-model hero shot |

## Things to check before final
- Part roles were read from the drawings (zoomed 220 dpi) and are my reading, not sheet text: 14/15 tailplanes, 19/20 exhaust stacks, 21 tail wheel, 25 aerial mast, 28/29 propeller shaft parts. 16/17/18/26 are underwing parts whose exact names are still unknown, so the script says only "fits the underside of the wing". A second source (build review or parts list) would confirm them.
- Step 14 (B) and step 9 (A/B) are read as wheels-up and wheels-down options. The "?" icon means optional.
- "No cement" icon appears on steps 10, 12 and 17 (wheels, propeller parts). The script says so.
- Kit is H-50. The camouflage pattern is read from the top-view diagram.

## Render budget (honest numbers)
Measured here: 1280x720, 12 samples, CPU, 4 cores, about 6-10 s per frame.
| Setting | Frames (4 min, 24 fps) | Estimated time on this machine |
|---|---|---|
| 720p | about 5,800 | about 10-16 hours |
| 1080p | about 5,800 | about 25-36 hours (2.25x pixels, my estimate) |
A GPU would be much faster. The overlay is hard-coded to 1280x720, so 1080p needs the overlay scaled too. That is a small change but not made yet.

## Order of work
1. Model steps 6-18 parts and write their poses.
2. Generate narration audio from `script_full.py` and align it.
3. Add foley events for new steps.
4. Test frames for every new scene, then the full render.

## Description note (relaxation style)
Guided-relaxation phrasing is a mood only. Include in the video description: "A relaxing build-along for fun. Not medical advice or therapy, and not a substitute for either. Please don't watch while driving or operating machinery." Keep the narration free of health claims (sleep, anxiety, habits).

## Wording rule
Relaxing words only: no body or breathing instructions (no "take a breath", "drop your shoulders", "feel..."). Calm, unhurried, reassuring wording. Not a hypnosis track.

## Bridge between kits (20-minute compilation)
Decision: a plain fade, with a short generic line over it (`script_bridge.py`, about 10 s). It says nothing about the next kit, since we
don't know what's next. No separate bridge scene and no per-kit box prop. Relaxing words only; no body or breathing instructions.

## Reveal scene (final outro, `o3d` in the full video)
Rewards the viewer with the finished model. Built after steps 6-18 and paint/decals, because it needs the final airframe.
- Finished painted model on the mat: wheels, canopy, mast, propeller with spinner, decals, in the warm lamp light.
- Camera: one slow steady orbit (about 10 s) while the narration says "And there it is. Your Spitfire. Built slowly, and calmly,
  one little step at a time.", then settles on a front-three-quarter hero shot for "Thank you for building along. Rest easy."
- Sound: a soft bell at the reveal, same quiet style as the other foley; room tone continues under the tail.
- Narration unchanged (`script_calm_full.py`, scene `o3d`, 13.9 s). Overlay: title card "YOUR SPITFIRE", no progress dots.
- Build order: steps 6-9, 10-14, 15-18, paint and decals, then this reveal; then overlays and foley for each; then Colab render.
Replaces the preview outro ("next time: wheels, propeller, decals"), which stays only in the 2-minute preview.
