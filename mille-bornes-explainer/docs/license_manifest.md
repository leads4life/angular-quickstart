# Asset & dependency license manifest

| Asset / dependency | Origin | License | Commercial YouTube use |
|---|---|---|---|
| All card art, table, icons, HUD graphics | Original, drawn in code (`millebornes/faces.py`, `table.py`) | Project's own | ✔ |
| Background music | Original, synthesized (`engine/music.py`) | Project's own | ✔ |
| Sound effects | Original, synthesized (`engine/sfx.py`) | Project's own | ✔ |
| Narration audio | Generated with Kokoro-82M v1.0, voice `af_heart` | Model & voices Apache-2.0 | ✔ (no cloning) |
| kokoro-onnx 0.6.1 | PyPI | MIT | ✔ |
| onnxruntime | PyPI | MIT | ✔ |
| espeak-ng (via espeakng-loader, phonemizer) | PyPI | GPL-3.0 (build tool only; the generated audio is not a derivative) | ✔ |
| PocketSphinx + bundled en-US model | PyPI | BSD-2-Clause | ✔ (QA/alignment only) |
| skia-python | PyPI | BSD-3-Clause | ✔ |
| numpy, scipy, soundfile, Pillow, pyloudnorm | PyPI | BSD / MIT / HPND | ✔ |
| FFmpeg (libx264, native AAC) | System package | GPL-2.0+ build (libx264); used as a tool | ✔ |
| Inter / Inter Display fonts | rsms/inter (bundled) | SIL OFL 1.1 (`assets/fonts/LICENSE-Inter.txt`) | ✔ |
| Rulebook | Parker Brothers / Hasbro | © Hasbro; used **only as a factual reference**. No artwork, text or logos reproduced | n/a |

"Mille Bornes" is a trademark of its owner. The video is an independent tutorial and implies no endorsement;
the final description should say so.
