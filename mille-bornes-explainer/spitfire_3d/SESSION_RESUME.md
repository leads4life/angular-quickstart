# Spitfire build-along: resume notes

Branch: `claude/hopeful-volta-apog7x` (all code committed; last commit = look redesign).
Dir: `mille-bornes-explainer/spitfire_3d/`

## State
- Full video = 8 scenes, 7,003 frames (291.8 s): sp00, sp01, sp02, c03, c04, c05, c06, o3d (reveal).
- Narration is voiced (Kokoro af_heart, 0.82) in `audio_calm_heart_full/`. Never listened to by Claude.
- Look redesign applied (slim fuselage, tall fin flash, low canopy, pale spinner, yellow-tipped blades). Canopy still a bit bubble-like.
- Reveal preview (o3d) rendered and sent. c03 preview was mid-render; the rest not rendered.
- Colab zip in the scratchpad predates the redesign and must be rebuilt.

## To do
1. Animatic previews with the new look, in order: c03, sp00, sp01, sp02, c04, c05, c06.
   `export SPIT_AUDIO=audio_calm_heart_full PY_RENDER=<python with bpy>; python3 preview_scene.py <id> 4 4`
   (system python3 has PIL; the bpy python does not). Output `out/prev_<id>.mp4`. About 3 s/frame; c03 about 17 min.
   Delete `out/prev_<id>/` after any look change.
2. Fix c04 cameras: show the wheel inserting (steps 11-12) and a 3/4 view for the wheels-up moment and the end.
3. Rebuild the Colab zip + notebook (`Spitfire_Colab.ipynb`) after approvals; keep the unzip + manifest check.
4. Full render on Colab only after scene approvals.

## Setup in a fresh container
- `pip install bpy` (Blender 5.1, Python 3.13) into a venv for rendering; ffmpeg, Pillow, PocketSphinx, Kokoro for audio.
- `out/` is git-ignored, so renders and soundtrack wavs are not in the repo; rebuild with `asmr_full.build`.

## Decisions to keep
- Calm, hypnotic narration only; no physical or breathing instructions. Keep ASMR sounds.
- Instruction flow and step order follow the kit's drawings; the image reference is for look only.
- Bridge between kits: plain fade plus generic two-line narration (`script_bridge.py`).
- Parts 16, 17, 18, 26 are unidentified in the drawings, so narration stays generic for them.
- Never claim to have listened to or watched media that was not inspected.
