# Fresh-start prompt: relaxing ASMR "build-along" video from a model-kit instruction PDF

Paste everything below the line into a new Claude Code session, and attach the kit's instruction PDF
(the Revell Supermarine Spitfire Mk II, kit H-50 PDF).

---

## Goal
Make a calm, relaxing, ASMR-style narrated "build-along" video (about 5 minutes per kit, designed to be joined
with other kits later into a ~20-minute video) from the attached model-kit instruction PDF. All art is original
(3D-rendered, no scans or copied artwork). Budget $0-$2.

Output: 1080p/30 fps H.264+AAC MP4, an SRT caption file, loudness about -14 to -16 LUFS with true peak <= -1 dBTP,
deterministic builds (same inputs give same output).

## Honesty rules (hard)
- Never claim to have rendered, watched or listened to media you did not actually produce or inspect.
  Check frames and numbers, and say what you checked and what you did not.
- No placeholders or made-up results.
- The PDF's drawings have almost no text. Part roles are your reading of the drawings. Where a part cannot be
  identified, narrate it generically ("finds its place underneath the wing") and say so in your notes to the user.
- Do not put the user's personal details in any file, commit or outside request.

## Environment (set up first)
- Linux container, no GPU assumed. Install `ffmpeg`, `pillow`, `numpy`, `pocketsphinx`, Kokoro TTS (`kokoro`, `soundfile`).
- Blender headless. Two routes:
  1. Python: `pip install bpy` (PyPI wheel, Blender 5.1, needs Python 3.13) in a venv. This venv has no Pillow, so run
     overlay and orchestration scripts with the system python3 and call the render script with the bpy python
     (pass it with an env var such as `PY_RENDER`).
  2. Colab or other Python versions: download the official Blender 5.1.x Linux tarball from download.blender.org
     and run `blender -b -P script.py -- args` (headless). Not yet tested on Colab, so test it before relying on it.
- Render: Cycles, CPU, OpenImageDenoise, AgX view transform, 1280x720 for previews (about 3-5 s per frame at 8-12 samples),
  1920x1080 for the final. An optional `SPIT_GPU=1` switch exists but is untested.

## Pipeline (build in this order)
1. **Read the PDF**: render the pages to images, identify the steps (this kit: 18 steps on page 2), the part numbers, and
   the paint and decal info. Write the part list with your confidence for each.
2. **Script**: calm, hypnotic narration only. No physical or breathing instructions ("breathe in", "relax your shoulders").
   Soft lead-ins ("Let's begin with step one", "And now, step two", "Next, step four"). Short sentences, unhurried.
   Scenes: intro (3 scenes), build steps in groups (about 4-5 steps per scene), paint and decals, reveal outro.
3. **Voice**: Kokoro `af_heart`, speed 0.82, 24 kHz, upsample to 48 kHz. One wav per phrase, a manifest.json of durations.
   Keep gaps about 1 s between phrases.
4. **Forced alignment** (PocketSphinx) to get the time each key word is spoken. A `timeline.py` turns these into named
   times, so every animation event happens when the narrator says its word. The scene is a pure function of scene-local time.
5. **3D scenes in Blender** (one model, posed per scene): a desk with a green cutting mat, warm lamp and props at the back
   (mug, magnifier, tweezers, brush, plant, kit box), warm key light and softer fill. The model is shown painted-first
   (rich look), parts fly in on cue and attach, and the camera moves slowly. Keep the instruction flow and step order exactly
   as in the PDF. Use the reference image only for looks.
6. **Overlays** (Pillow): "STEP n / 18" counter, chips for the current steps, numbered part badges anchored to the real 3D
   positions, "NO CEMENT" callouts, tip cards, paint swatches, decal callouts. Project the anchors after the camera is
   set for that frame (deferred anchors), or badges land in the wrong place.
7. **Sound** (synthesized foley, no samples): soft clicks, snaps, fabric and desk sounds, a gentle bell at the reveal,
   mixed under the voice. Normalize with ffmpeg loudnorm.
8. **Reveal scene**: slow orbit of the finished model, then a hero shot, a bell, and a "Thanks for building along / Rest easy" card.
9. **Bridge** between kits: a plain fade plus a generic two-line narration that says nothing about the next kit.
10. **Animatic previews first**: render every 4th frame at 4 samples with overlays and sound, one scene at a time,
    check a few frames of each, and get approval before any full render. Delete the preview frames after any look change,
    because the old frames are reused on resume.
11. **Final render**: Colab (or any machine) with a zip of the code, assets and audio, a notebook with unzip + manifest check,
    one-scene test cell, preview cell and full-render cell. Only approved scenes go in.

## The look (all of these are required upgrades)
- **Fuselage**: slim, long body with a taller rounded fin. Red/white/blue fin flash on both sides.
- **Canopy**: low, flatter bubble, not a tall dome. (Still a bit bubble-shaped in the last version, so make it flatter.)
- **Nose**: pale spinner, three black radial blades with yellow tips attached to the blades, exhaust stacks along the nose.
- **Roundels**: wing and fuselage roundels, the fuselage one with an extra yellow outer ring.
- **Details to add**: wing gun barrels, a visible tail wheel, pilot scaled to fit the cockpit.
- **Colours**: tan/green camouflage upper surface, pale blue underside, matte materials, soft lamp-lit desk.

## Known pitfalls (do not repeat)
- Helpers like `ellipsoid()` bake their position into the mesh. Setting `obj.location` afterwards double-offsets the part.
- A roll or flip of the plane swings the wing tips by about +/-0.8 units. Lift the model and pull the camera back for those seconds.
  Rest the upside-down model on two foam blocks.
- Cameras that sit too low or too close crop the plane or hide the action. Use a 3/4 view for wheel insertion and the
  wheels-up or wheels-down moments.
- Do not commit rendered frames, preview frames or soundtrack wavs to git. Add them to `.gitignore` before the first commit.
- Run long renders detached (`setsid nohup ...`) so they survive the shell. Resume by reusing finished frames.
- Overlay badges must be projected after the camera is set.

## Working method
- Keep a `timeline.py`, `build_<script>.py` (voice), `scene_*.py` (Blender), `overlay.py`, `asmr_*.py` (sound), `preview_scene.py`
  (one-scene animatic) and a Colab runner with modes `preview`, `range LO HI`, `full`.
- Verify code by reading it through before running it, and mark completed reviews: "Self-reviewed: <what you checked>".
- Send each finished preview clip to the user as it completes, with a short honest note on what you checked.
- Commit and push to the working branch regularly. No pull request unless asked.

## Suggested order for the first session
1. Read the PDF, write the part list and step list, and show them to the user.
2. Write the narration script and voice it. Report durations only (you cannot listen).
3. Build the model and one scene (the intro), preview it, and get approval of the look.
4. Build the remaining scenes, overlays and sound. Preview each. Fix issues.
5. Build the reveal and the bridge. Join into one animatic.
6. After approval, package the Colab zip and notebook and run the full render.
