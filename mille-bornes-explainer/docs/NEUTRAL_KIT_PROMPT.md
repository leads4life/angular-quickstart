# Neutral prompt: relaxing build-along video from any model-kit instruction PDF

Paste everything below the line into a NEW session that starts in an EMPTY folder or repository
(so nothing from other projects carries over), and attach the kit's instruction PDF.

---

## Goal
From the attached model-kit instruction PDF, make a calm, relaxing, ASMR-style narrated "build-along" video of about
5 minutes (designed to be joined later with other kits into longer videos). All artwork is original and 3D-rendered;
do not copy or trace the PDF's artwork. Budget $0 to $2.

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
1. Video length and structure: about 5 minutes for this kit alone, or a different target? Will it be joined with other kits?
2. Voice and tone: calm female voice with soft step lead-ins (default), or something else?
3. Look: painted-first on a cozy desk (default), or plain parts, or a reference image they will supply?
4. Output: preview animatics only, or also the final render? Where will the final render run (Colab, another machine)?
5. Anything to avoid or include (brand names, disclaimers, music, captions)?
If an answer changes the plan, restate the plan in a few lines and get a yes before building. Ask again at
each approval point (step list, look, each preview) instead of guessing.

## Pipeline
1. **Read the PDF.** Render pages to images, list the steps, part numbers, paint and decal information. Show the user the step list and part list with your confidence per part before building.
2. **Narration script.** Calm and hypnotic. Words only; no physical or breathing instructions. Soft step lead-ins ("Let's begin with step one", "And now, step two"). Short unhurried sentences. Scenes: intro, build steps in groups of about 4 to 5, paint and decals, reveal.
3. **Voice.** Kokoro, a warm female voice, speed about 0.82, 24 kHz, upsampled to 48 kHz. One wav per phrase plus a manifest of durations. About 1 s between phrases.
4. **Forced alignment** (PocketSphinx) to find when key words are spoken. Turn these into named times so each animation event lands on its spoken word. Each scene is a pure function of scene-local time.
5. **3D scenes in Blender.** Build the model from simple original shapes. A cozy desk: cutting mat, warm lamp and small props at the back of the frame, warm key light, softer fill. Show the model painted-first. Parts fly in on cue and attach; the camera moves slowly. Follow the PDF's step order exactly.
6. **Overlays (Pillow).** Step counter, chips for the current steps, numbered part badges anchored to real 3D positions (project anchors after the camera is set for that frame), "no cement" style callouts, tip cards, paint swatches.
7. **Sound.** Synthesized foley (soft clicks, snaps, desk sounds, a gentle bell at the reveal), mixed under the voice, normalized with ffmpeg loudnorm.
8. **Reveal.** Slow orbit of the finished model, a hero shot, a bell, then a thank-you card.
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
