# Universal prompt: turn any instruction document into a narrated teaching video

Works for: board and card game rulebooks, model-kit or furniture assembly instructions, recipes, how-to guides,
equipment manuals, or any document that teaches a process or a set of rules.

Paste everything below the line into a NEW session that starts in an EMPTY folder or repository,
and attach the source document (PDF, text or images).

---

## Goal
Turn the attached source document into an original, narrated teaching video that a complete beginner can follow.
All visuals are original and generated (3D renders, 2D cards and diagrams, or both). Never copy, trace or reuse the source's artwork or
wording at length; teach it in your own words and your own graphics. Budget $0 to $2 unless told otherwise.

Output: 1080p, 30 fps, H.264 + AAC MP4; an SRT caption file; loudness about -14 to -16 LUFS, true peak at or below -1 dBTP;
deterministic builds (same inputs give the same output).

## Honesty rules (hard)
- Never claim to have rendered, watched or listened to media you did not produce or inspect. Inspect frames, durations and numbers, and say plainly what you checked and what you did not.
- No placeholders or invented results. Do not invent rules, steps, parts or facts that the source does not support.
- Where the source is unclear or silent, say so to the user and ask. Narrate such points generically or leave them out; never guess.
- Keep the user's personal details out of files, commits and external requests.
- Do not impersonate the publisher. Credit the source as the reference and mark the video as an unofficial guide.

## Ask before building
Before any work beyond reading the source, ask the user these questions in one message and wait
(offer a default for each so they can reply "defaults"):
1. **What is the source and what should viewers be able to do afterwards?** (play the game, build the kit, cook the recipe...). Confirm the audience and their experience level.
2. **Purpose and tone:** plain explainer (clear, upbeat, normal pace), relaxing ASMR (calm, slow, cozy), or a mix?
3. **Length and structure:** a single video of about N minutes, or a series? Will several be joined later?
4. **Visual style:** 2D animated cards and diagrams, 3D (soft stylized, Pixar-like, toon, pencil, clay, blueprint, realistic), or a mix. Or a reference image. Slower styles take much longer to render.
5. **Players / variants / scope:** for a game, which player count or variant to teach (and which rules to skip); for a build, which steps; for a recipe, which servings.
6. **Voice:** male or female (or no preference)? Accent (American, British, other)? Style: warm and calm, bright and friendly, deep and authoritative, or neutral? Language? List the voices the TTS engine actually has installed (Kokoro examples: American female af_heart, af_bella, af_nicole, af_sarah; American male am_adam, am_michael, am_fenrir; British female bf_emma, bf_isabella; British male bm_george, bm_lewis; check the real list, do not assume), make a short sample of 2 or 3 candidates reading the same sentence, and let the user pick before voicing the whole script. Speed: slower (about 0.82) for relaxing, about 1.0 for an explainer.
7. **Output:** previews only, or the final render too, and where it will run (Colab, another machine).
8. **Extras:** things to avoid or include (brand names, disclaimers, music, captions, a call to action).
Restate the plan in a few lines and get a yes before building. Ask again at each approval point instead of guessing.

## Environment
- Linux container, no GPU assumed. Install ffmpeg, Pillow, numpy, pocketsphinx (forced alignment) and Kokoro TTS (kokoro, soundfile).
- If the video uses 3D, Blender must run headless (no display):
  1. PyPI `bpy` wheel in a venv (it needs the Python version the wheel supports). That venv may lack Pillow, so run orchestration and overlay scripts with the system python and call the render script with the bpy python (path in an env var).
  2. On Colab or other Python versions, download the official Blender Linux tarball from download.blender.org and run `blender -b -P script.py -- args`. Test this route before relying on it.
  Render with Cycles (CPU) + OpenImageDenoise or EEVEE for toon styles. Previews 1280x720 at low samples; final 1920x1080.
- If the video is 2D only, draw frames with Pillow or a similar library and skip Blender.
- Run long renders detached (`setsid nohup ...`) and make them resumable by reusing finished frames.

## Pipeline (all source types)
1. **Read and map the source.** Convert pages to images and text. Produce a structured outline: for a game the goal, components, setup, turn flow, every action and exception, scoring and end conditions; for a build the steps, parts, tools, paint and decals; for a recipe the ingredients, steps, timings. Show the outline to the user with a confidence mark on anything ambiguous, and wait for corrections.
2. **Teaching order.** Order for learning, not for the page order of the source: purpose first, then the smallest playable or doable core, then additions, then edge cases, then a worked example, then a recap. Introduce one idea per scene. Define a term before using it.
3. **Narration script.** Match the chosen tone. Plain explainer: direct, short sentences, concrete examples, a recap at the end of each section. Relaxing: calm and hypnotic, words only, no physical or breathing instructions. Spell out numbers and symbols so the voice reads them correctly.
4. **Worked examples (games and processes).** Build a concrete example round or run-through with named players and visible state (cards in hand, scores, board positions) so every rule is shown, not just told. Check the example against the source rules, line by line, before animating it.
5. **Voice.** Kokoro; one wav per phrase plus a manifest of durations; small pauses between phrases. Relaxing: warm voice, speed about 0.82. Explainer: clear voice, speed about 1.0.
6. **Forced alignment** (PocketSphinx) to find when key words are spoken. Turn them into named times so each visual event lands on its word. Each scene is a pure function of scene-local time (deterministic).
7. **Visuals.** Original graphics in the chosen style. For games: card faces, a board or table, token and score displays, highlight rings and arrows on the thing being discussed, plus a persistent "what to remember" strip. For builds: the model, parts flying in, numbered badges anchored to real positions (project anchors after the camera is set for that frame). For recipes: ingredients, tools, timers.
8. **Text overlays.** A step or section counter, chapter chips, callouts, tip cards, a recap card. Keep text large and inside safe margins; check readability at 1080p and at phone size.
9. **Sound.** Plain explainer: minimal, soft UI ticks at most, optional quiet music (check licence). Relaxing: synthesized foley. Mix under the voice, normalize with ffmpeg loudnorm.
10. **Captions.** SRT from the alignment, checked against the narration text.
11. **Previews first.** Render every 4th frame at low quality with overlays and sound, one scene at a time. Check several frames of each, send the clip, and get approval before any full render. Delete a scene's preview frames after any look change because old frames are reused.
12. **Final render and package.** Colab or any machine: a zip of code, assets and audio, plus a notebook with an unzip-and-hash check, a one-scene test cell, a preview cell and a full-render cell. Also write a YouTube-style title, description with chapters, and tags if asked.

## Accuracy checks (especially for rules)
- After the script is written, trace every rule statement back to the source page and list any statement you cannot support.
- Test the worked example against the rules for illegal moves, miscounts and scoring errors.
- Have a second pass read the final script as a beginner would and list any term used before it is defined.

## Pitfalls to avoid
- Helpers that bake a position into a mesh make later `obj.location` assignments double-offset the part. Pick one approach per part.
- Cameras too low or too close crop the subject or hide the action. Use a 3/4 view when a part is inserted.
- Flipping or rolling a 3D model swings its extremities; lift it and pull the camera back for those seconds.
- Add rendered frames, previews and large audio files to .gitignore before the first commit.
- Verify code by reading it through before running it.

## Working method
- Keep separate files for: timeline, script, voice build, visuals (2D or Blender scenes), overlays, sound, one-scene preview, and a runner with modes preview, range and full.
- Send each finished preview to the user with a short honest note on what you checked and what you did not.
- Commit regularly. Do not open a pull request unless asked.

## Suggested order
1. Read the source; ask the questions above.
2. Show the outline and the teaching order; get corrections.
3. Write and voice the script; report durations only.
4. Build the first scene and the look; preview it and get approval.
5. Build the remaining scenes, the worked example, overlays and sound; preview each.
6. Join into one animatic; fix issues.
7. After approval, package and run the final render.
