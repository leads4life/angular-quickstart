# How to Play Mille Bornes With 3 Players — animated explainer

A fully narrated, programmatically animated tutorial video. All graphics, music and sound effects are original and generated from code.
The narration is local Kokoro TTS. Incremental cost: $0.

**Status:** approval-gate sample delivered (`out/sample.mp4`, scenes 2–3, 32.7 s). The full script and narration audio exist for all 10 scenes;
scenes 1 and 4–10 animate after approval.

## Install (Linux / macOS / Colab)
```bash
sudo apt-get install -y ffmpeg libegl1      # libegl1 is needed by skia-python on headless Linux
pip install -r requirements.txt
./tools/fetch_models.sh                      # Kokoro-82M v1.0 ONNX + voices (≈350 MB), checksum-verified
```

## Build
```bash
python build.py tts                          # narration WAVs + word alignment for every scene -> audio/
python build.py sample --preview             # fast 640x360 preview of the sample
python build.py sample                       # 1920x1080 sample  -> out/sample.mp4 + out/sample.srt
python build.py full [--preview]             # all scenes that have an animation module
python build.py frame --scene s03 --t 10     # single PNG for inspection
python tools/qa.py out/sample.mp4 s02 s03    # streams, loudness/true-peak, ASR word recall
python tools/card_sheet.py                   # contact sheet of all card designs
```
Rendering is deterministic: frames are pure functions of time, and the audio is seeded synthesis plus cached TTS.

## Layout
```
engine/        reusable for any card/board-game explainer
  ease.py        easing, keyframe Track, arcs
  gfx.py         skia drawing helpers, text, groups, arrows
  cards.py       CardActor (chained moves, flip, lift, glow), draw_card
  tts.py         Kokoro narration per phrase, silence trim, scene assembly
  align.py       PocketSphinx forced alignment -> word timings; SceneTimeline.word()
  sfx.py         synthesized effects (flick, deal, riffle, whoosh, thud, ding, engine, horn, shield…)
  music.py       synthesized background loop
  mix.py         voice+sfx+ducked music, two-pass loudnorm to -14 LUFS / -1 dBTP, measurement
  captions.py    SRT from aligned words
  video.py       parallel frame rendering piped to ffmpeg (H.264 + AAC)
millebornes/   game-specific: deck.py (verified counts, asserted), faces.py (card art), table.py (layout/HUD),
               script.py (narration), scenes/sNN.py (one module per scene)
docs/          rules_verification, competition, tech_selection, storyboard, design_spec, license_manifest
audio/narration/  per-scene and per-phrase WAVs (24 kHz) + manifest.json with word timings
```

## Output specs
H.264 High, yuv420p, 1920×1080, 30 fps, CRF 18; AAC-LC 192 kb/s 48 kHz stereo; integrated loudness -14 LUFS, true peak ≤ -1 dBTP; SRT captions.
