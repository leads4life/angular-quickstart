# Technology selection, cost and licensing

## Rendering stack — chosen: Python + skia-python → FFmpeg (libx264)
| Option | Verdict |
|---|---|
| **skia-python (BSD-3) + FFmpeg** | **Chosen.** GPU-quality anti-aliased vector drawing, gradients and real fonts, all in Python with no browser. Frames are pure functions of time, so renders are deterministic. 1080p renders at about 30 fps on 4 CPU cores (the 32.7 s sample took 34 s). |
| Remotion + SVG | Excellent, but needs a Node/Chromium toolchain and is slower per frame. Its license is free only for individuals and companies of up to 3 people; larger companies need a paid license. Not needed here. |
| Manim | Built for math explainers; card and tabletop work would fight its scene model. |
| HTML Canvas via headless Chromium | Workable but slower (screenshot per frame) and less deterministic. |
| Python/Pillow | Poor anti-aliasing for vector shapes and text transforms. |
| Blender | Overkill for 2D and much slower to render. |

## Narration — chosen: Kokoro-82M v1.0 via kokoro-onnx, voice `af_heart` (American English, female)
- Model and voice pack: **Apache-2.0** (hexgrad/Kokoro-82M). Commercial use including YouTube is allowed. No voice cloning.
- Runtime: `kokoro-onnx` (MIT) on CPU via onnxruntime (MIT). Phonemizer: espeak-ng via `espeakng-loader` (GPL-3). It is used only as a build-time tool; the GPL does not cover the audio it produces.
- Model files come from the kokoro-onnx GitHub release `model-files-v1.0` (see `tools/fetch_models.sh`, which checks the SHA-256 hashes).
- French terms use the rulebook's own respellings: Mille Bornes = "MEEL BORN", Coup Fourré = "Coo-Foo-Ray". Phonemes checked: `miːl bɔːɹn`, `kuː fuː ɹeɪ`.
- Piper was the fallback; it was not needed.
- An ElevenLabs connector is available in this session but **was not used**, because it would spend paid credits.

## Word-level sync — PocketSphinx forced alignment (BSD-2, bundled US English model)
Every narration phrase is force-aligned, and animations key off the exact spoken word (`tl.word("c", "flat tire")`).
The same alignment drives caption cue boundaries.

## Sound effects and music
Both are synthesized in code (`engine/sfx.py`, `engine/music.py`): original, no samples, no third-party audio, so there is nothing to license.

## Fonts
Inter / Inter Display (SIL Open Font License 1.1), bundled in `assets/fonts` with the license.

## Cost
| Item | Cost |
|---|---|
| All software, models, fonts | $0 (open source) |
| Compute | Local CPU in this session, $0 incremental |
| **Total incremental** | **$0.00**, within the $0–$2 budget |

## Blockers encountered
- `hasbro.com` is blocked by the sandbox proxy, so I used the user-supplied copy of the PDF.
- YouTube is unreachable, so the competitive review is limited to web search (see `competition.md`).
- I cannot listen to audio myself. Intelligibility was checked with offline speech recognition (PocketSphinx) on the final mix, plus loudness and true-peak measurement. A human listening pass is still recommended.
