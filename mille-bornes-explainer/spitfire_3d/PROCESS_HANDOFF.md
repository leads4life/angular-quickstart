# Process handoff: relaxing model-kit build-along videos

This document describes exactly how the Spitfire video is made, so another assistant can reproduce it for a new kit. It describes
what is done and what is not; where something has not been checked, it says so.

## 1. What is being made
A calm, ASMR-style build-along video of a plastic model kit, made from the kit's instruction PDF. About 5 minutes per kit; several kits
can be joined into about 20 minutes with a plain fade and one short generic spoken line (`script_bridge.py`).
Output: 1280x720, 24 fps, H.264 + AAC MP4, about -16 LUFS, true peak about -1.5 dBTP. No music.

## 2. Pipeline (in order)
1. **Read the instruction PDF.** Render each page to an image and zoom into every step drawing. The Revell H-50 sheet has almost no text,
   so each part's role is read from the drawing. Record every reading as "my reading, not text on the sheet". Parts that cannot be identified
   are described only generally ("find their places underneath the wing"). Do not invent names or scale.
2. **Write the narration** (`script_calm_full.py`). Scenes are lists of phrases `P(id, text, say, pause)`. `text` is the caption form,
   `say` is the spoken form (part numbers spelled out: "fourteen", "twenty-six"). See section 4 for the wording rules.
3. **Voice it** with Kokoro TTS (voice `af_heart`, speed 0.82) via `build_calm.py`. Output: one wav per scene plus a `manifest.json`.
   Env: `CALM_SCRIPT=script_calm_full CALM_SUFFIX=_full python3 build_calm.py af_heart` writes `audio_calm_heart_full/`.
   The TTS output is 24 kHz mono. It must be resampled to 48 kHz before mixing (a missed resample once made the voice play at double speed).
4. **Align words.** `engine/align.py` (PocketSphinx forced alignment) gives each spoken word a time inside its phrase. `SceneTimeline.word(phrase, word)`
   returns the first exact occurrence. If alignment fails, `timeline._W` falls back to a fraction of the phrase.
5. **Timeline** (`timeline.py`). One function per scene (`_c03` ... `_o3dr`) turns spoken words into named times (`l14` = when "fourteen" is said).
   The animation, overlays and sound effects all read these names. Each narration phrase therefore must keep its key words
   ("fourteen", "slides", "tucked", ...) or the timing drifts.
6. **3D scenes in Blender 5.1** (`scene3d.py`, `scene3d_full.py`, `scene_step45.py`, `scene_final.py`, `airframe.py`).
   Every pose is a **pure function of scene-local time** `t`, so any frame can be rendered alone and the job is resumable.
   Parts fly in from an offset converted to plane-local space, so the same code works right side up and upside down.
7. **Render frames** with Cycles (`blender -b -P scene3d_full.py -- --out out/all2 --meta out/meta2 --samples 12 --range lo:hi`).
   Per frame it also writes a small JSON of 2D anchor points (where a part is on screen) for the overlays.
8. **Overlays** (`overlay.py`, Pillow): scene title card, step chips, progress dots, part-number badges pinned to the anchors, tips,
   short callouts, outro cards, black dips at scene boundaries.
9. **Sound** (`asmr.py`, `asmr_full.py`): synthesized foley (click, tap, slide, rustle, brush, snip, tink, bell, thud) placed at the
   named times, a close-mic EQ on the voice, quiet room tone, loudness normalised to -16 LUFS.
10. **Encode** with ffmpeg (`colab_run.py`), then verify (section 6).

## 3. The look
- Warm cozy workbench: green cutting mat with grid, wood desk behind, a lamp with a warm spot light, small props (mug, magnifier,
  tweezers, brush, plant, kit box) pushed to the back so they never block the build.
- Model is painted from the start (camouflage on top, light blue underneath). `SPIT_PLAIN=1` gives the old grey look.
- Upside-down work (steps 7-8 and 11-13) happens on two foam blocks so the pilot clears the mat.
- The final scene is a reveal: one slow orbit around the finished model, then a three-quarter hero shot.

## 4. Narration rules (user decisions)
- Relaxing, hypnotic **words only**. No requests to breathe, relax shoulders, close eyes etc. It is not a hypnosis tape.
- Step numbers are spoken, but with soft lead-ins: "Let's begin with step one", "And now, step two", "Next, step four".
- Short "A gentle tip: ..." lines. No disclaimers about guessing or "reading the drawings like a detective".
- No entertainment-style game commentary. Game-like visuals (step counter, progress dots) are fine.
- Voice: Kokoro `af_heart`, slowed. It is a synthetic voice, not a whisper. A human-sounding upgrade (ElevenLabs) is optional and costs credits; ask first.
- Video description should say it is not medical advice and not for watching while driving.

## 5. Constraints and honesty
- Budget about $0 to $2. Original art only. Deterministic builds. Unofficial walkthrough: say it is not affiliated with the kit maker.
- Never claim to have listened to audio or watched a video that was not actually produced and inspected. Say what was measured
  (duration, loudness, frames viewed) and what was not (listening).
- Report test failures plainly. Do not mark anything checked that was not.

## 6. Verification used so far
- ffprobe: codecs, resolution, duration. ffmpeg `ebur128` for loudness and true peak.
- View contact sheets of frames from every scene before rendering the full video; fix cameras and geometry from what is seen.
- Run the timeline loader and confirm every key word resolves in every scene.
- Check that the Colab zip unpacks and its MANIFEST SHA-256 values match.
- Not yet done: listening to the final audio; a real Colab run.

## 7. Lessons learned (pitfalls to avoid)
- Blender: the PyPI `bpy` wheel has no Python 3.12 build (Colab's default). Use the official Blender Linux tarball and `blender -b -P`.
- `ellipsoid()` bakes its location into the mesh. Setting `obj.location` afterwards double-offsets the object (the wing panels once floated 4 cm high).
- Rotation about the plane's long axis swings the wing tips by up to 0.8 units, so a roll-over needs a high lift and a pulled-back camera for that moment only.
- Keep props and the lamp out of the camera's working area; a first version crowded the frame.
- Do not run commands that sleep in the foreground; poll in a loop with a timeout.
- Commit frames never; the output folders are git-ignored.

## 8. Rendering
About 7,000 frames for the full 4 to 5 minute video. At 12 samples a frame takes about 4 to 10 seconds on 4 CPU cores, so the full render
takes many hours on CPU. The plan is a Colab GPU runtime. The notebook (`Spitfire_Colab.ipynb`) installs ffmpeg and Blender from the
official tarball, unpacks and checksum-verifies the project zip, runs a 4-second preview first, then the full render.
Untested: the Blender download URL from Colab and the GPU switch (`SPIT_GPU=1`).

## 9. What an assistant needs to start a new kit
1. The kit's instruction PDF.
2. Page images and zoomed step drawings; a table of part number to role, with the source of each reading.
3. A scene list (about 4 to 8 steps per scene) and a narration script following section 4.
4. The code and notebook from the project zip. A new kit needs new geometry for its parts (see `airframe.py`, `scene_final.py`) and new
   timeline functions, overlay branches and sound events per scene.
