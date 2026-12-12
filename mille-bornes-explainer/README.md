# How to Play Mille Bornes With 3 Players — animated explainer

A fully narrated, programmatically animated tutorial video. All graphics, music and sound effects are original and generated from code.
The narration is local Kokoro TTS. Incremental cost: $0.

**Status:** final video delivered: `out/mille_bornes_3p.mp4` (4:29, 1080p30, narrated), `out/mille_bornes_3p.srt`,
`out/thumbnail.png`, upload text in `docs/youtube_metadata.md`. The approved sample is kept as `out/sample.mp4`.

## Install (Linux / macOS / Colab: see `render_colab.ipynb`)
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
python tools/grid.py s07 4.5 9.0 19.0        # preview-frame grid of one scene at chosen times
python tools/thumbnail.py                    # 1280x720 thumbnail -> out/thumbnail.png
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
               board.py (rules-aware board state + timed draw/play/discard actions, auto SFX),
               script.py (narration), scenes/sNN.py (one module per scene; base.py = live-table scene)
docs/          rules_verification, competition, tech_selection, storyboard, design_spec, license_manifest
audio/narration/  per-scene and per-phrase WAVs (24 kHz) + manifest.json with word timings
```

## Output specs
H.264 High, yuv420p, 1920×1080, 30 fps, CRF 18; AAC-LC 192 kb/s 48 kHz stereo; integrated loudness -14 LUFS, true peak ≤ -1 dBTP; SRT captions.
