# Neutral prompt: relaxing build-along video from any model-kit instruction PDF

Paste everything below the line into a NEW session that starts in an EMPTY folder or repository
(so nothing from other projects carries over), and attach the kit's instruction PDF.

---

## Goal
From the attached model-kit instruction PDF, make a narrated 3D build-along video (about 5 minutes by default; it may be
joined later with other kits). All artwork is original and 3D-rendered; do not copy or trace the PDF's artwork. Budget $0 to $2.

The STYLE is the user's choice, so do not assume one. Ask first (see "Ask before building"). The two main modes:
- **Relaxing / ASMR:** calm hypnotic words only, soft step lead-ins, slow camera, foley sounds, a cozy desk, a gentle reveal.
  No physical or breathing instructions.
- **Plain explainer (no relaxation):** clear, upbeat, efficient narration at a normal pace, a clean neutral background,
  brisker cuts, tight callouts and tips, minimal or no ambient sound. Same accuracy to the PDF, just no calm treatment.
Anything in the sections below that says "calm", "soft" or "cozy" applies only to Relaxing mode.

Output: 1080p, 30 fps, H.264 + AAC MP4; an SRT caption file; loudness about -16 LUFS (up to -14 is fine), true peak at or below -1 dBTP;
deterministic builds (same inputs give the same output).

## Honesty rules (hard)
- Never claim to have rendered, watched or listened to media you did not produce or inspect. Inspect frames and numbers, and say plainly what you checked and what you did not.
- No placeholders or invented results.
- If the PDF is mostly drawings, part roles are your reading of the drawings. Narrate unidentifiable parts generically and tell the user which ones.
- Keep the user's personal details out of files, commits and external requests.

## Environment
- Linux container, no GPU assumed. Install ffmpeg, Pillow, numpy, pocketsphinx, and Kokoro TTS (kokoro, soundfile).
- Blender must run headless (no display). Two routes:
  1. PyPI `bpy` wheel in a venv (needs the Python version the wheel supports). That venv may lack Pillow, so run orchestration and overlay scripts with the system python and call the render script with the bpy python (pass its path in an env var).
  2. On Colab or other Python versions, download the official Blender Linux tarball from download.blender.org and run `blender -b -P script.py -- args`. Test this route before relying on it.
- Render with Cycles on CPU with OpenImageDenoise, AgX view transform. Previews: 1280x720 at 4 to 12 samples. Final: 1920x1080.
- Run long renders detached (`setsid nohup ...`) and make them resumable by reusing finished frames.

## Ask before building
Before any work beyond reading the PDF, ask the user these questions in one message and wait for the answers
(offer a sensible default for each so they can reply "defaults"):
1. **Purpose and tone:** relaxing ASMR build-along (calm voice, slow, cozy), or a plain explainer with no relaxation (clear, normal pace)? Or a mix?
2. **Length and structure:** about 5 minutes for this kit alone, or another target? Will it be joined with other kits?
3. **Visual style (Blender can do all of these):** soft stylized 3D (default), Pixar-like, toon / cel-shaded, pencil / sketch,
   clay / stop-motion, blueprint / technical, or a realistic miniature. Or supply a reference image. Say that slower styles
   (Pixar-like, realistic) take much longer to render.
4. **Voice:** warm calm voice (default for relaxing), neutral clear voice (default for explainer), or another?
5. **Output:** preview animatics only, or also the final render? Where will the final render run (Colab, another machine)?
6. **Extras:** anything to avoid or include (brand names, disclaimers, music, captions)?
If an answer changes the plan, restate the plan in a few lines and get a yes before building. Ask again at
each approval point (step list, look, each preview) instead of guessing.

## Pipeline
1. **Read the PDF.** Render pages to images, list the steps, part numbers, paint and decal information. Show the user the step list and part list with your confidence per part before building.
2. **Narration script.** Match the chosen tone. Relaxing: calm and hypnotic, words only, no physical or breathing instructions, soft step lead-ins ("Let's begin with step one", "And now, step two"), short unhurried sentences. Explainer: clear and direct, normal pace. Scenes: intro, build steps in groups of about 4 to 5, paint and decals, reveal.
3. **Voice.** Kokoro. Relaxing: a warm female voice, speed about 0.82; explainer: a clear voice at speed about 1.0; 24 kHz, upsampled to 48 kHz. One wav per phrase plus a manifest of durations. About 1 s between phrases.
4. **Forced alignment** (PocketSphinx) to find when key words are spoken. Turn these into named times so each animation event lands on its spoken word. Each scene is a pure function of scene-local time.
5. **3D scenes in Blender.** Build the model from simple original shapes. Use the chosen visual style. Relaxing default: a cozy desk with cutting mat, warm lamp and small props at the back of the frame, warm key light, softer fill. Explainer default: a clean neutral backdrop with even lighting. Show the model painted-first unless told otherwise. Parts fly in on cue and attach; the camera moves slowly. Follow the PDF's step order exactly.
6. **Overlays (Pillow).** Step counter, chips for the current steps, numbered part badges anchored to real 3D positions (project anchors after the camera is set for that frame), "no cement" style callouts, tip cards, paint swatches.
7. **Sound.** Relaxing: synthesized foley (soft clicks, snaps, desk sounds, a gentle bell at the reveal), mixed under the voice, normalized with ffmpeg loudnorm. Explainer: keep sound minimal (soft UI-style ticks at most).
8. **Reveal.** Relaxing: slow orbit of the finished model, a hero shot, a bell, then a thank-you card. Explainer: a short turntable and a summary card.
9. **Bridge** to a following video: a plain fade with a short generic narration that says nothing about what comes next.
10. **Animatic previews first.** Render every 4th frame at low samples with overlays and sound, one scene at a time. Check several frames of each and get the user's approval before any full render. Delete a scene's preview frames after any look change, because old frames are reused.
11. **Final render** on Colab or any machine: a zip of code, assets and audio, plus a notebook with an unzip-and-hash check, a one-scene test cell, a preview cell and a full-render cell.

## Pitfalls to avoid
- Helper functions that bake a position into a mesh make later `obj.location` assignments double-offset the part. Choose one approach per part.
- Flipping or rolling a model swings its extremities; lift it and pull the camera back for those seconds.
- Cameras that are too low or too close crop the model or hide the action. Use a 3/4 view when a part is inserted.
- Add rendered frames, previews and large audio files to .gitignore before the first commit.
- Verify code by reading it through before running it.

## Working method
- Keep separate files for: timeline, voice script, voice build, Blender scenes, overlays, sound, one-scene preview, and a Colab runner with modes preview, range and full.
- After each finished preview, send the clip to the user with a short honest note on what you checked.
- Commit regularly. Do not open a pull request unless asked.

## Suggested order
1. Read the PDF; ask the questions above; show the step and part list.
2. Write and voice the narration; report durations only.
3. Build the model and the intro scene; preview it and get the look approved.
4. Build the remaining scenes, overlays and sound; preview each.
5. Build the reveal and bridge; join into one animatic.
6. After approval, package for Colab and run the full render.
