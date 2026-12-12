# QA report: final video `out/mille_bornes_3p.mp4`

| Check | Result |
|---|---|
| Container / video | MP4, H.264 High, 1920×1080, 30 fps, yuv420p, about 0.7 Mb/s (flat vector art), duration 268.87 s (4:28.9) |
| Audio stream | AAC-LC, 48 kHz stereo, 192 kb/s, duration 268.86 s (matches video to 3 ms) |
| Loudness (ffmpeg ebur128, on the final MP4) | **-14.0 LUFS integrated, -1.4 dBTP true peak**: pass. The first encode measured -0.6 dBTP because AAC adds inter-sample peaks; I re-normalized to -1.8 dBTP before encoding and remuxed |
| Missing speech / dead air | `silencedetect` (-40 dB, ≥ 2.5 s) found no gaps |
| Intelligibility | PocketSphinx (offline, crude) recognized **92%** of script words from the final mix, music included |
| Music vs voice | Music bed ducks to about 17 dB below narration during speech |
| Captions | 70 SRT cues, split at clause boundaries, timed from forced-aligned words |
| Sync | Every animation beat is keyed to a force-aligned spoken word (`SceneTimeline.word`). All 41 phrases aligned (none fell back to estimates) |
| Rules / arithmetic | Asserted in code: 112 − 6 = 106, −5 = 101, −18 = 83 (`deck.py`); per-player totals equal the sum of their scoreboard cells, and miles equal the sum of played distance cards (`s09.py`): Maya 700 + 400 + 100 + 300 = 1,500; Leo 525 + 100 + 300 = 925; Sam 450 |
| Game continuity | One hand from deal to score. Each scene's starting snapshot equals the previous scene's end state, except the two labelled time skips (s07 "a few turns later", s08 near the end). Tracker statuses (GO / STOP / HAZARD) are derived from the board, not hand-set |
| Visual sweep | 30-frame sweep (`docs/final_contact_sheet.png`) plus per-scene frame grids. Checked for overflow, overlapping text and leftover elements; layout issues found during build were fixed |
| Licensing | See `license_manifest.md`. No third-party art, music or samples |

## Not verified or limitations
- **No human listening pass.** I cannot hear audio. Intelligibility was judged with speech recognition and level measurements only. Please listen once before upload, especially to the pronunciations "Meel Born" and "Coo-Foo-Ray".
- The rulebook scan is missing a few lines between pp.7–8 (see `rules_verification.md`). The video's "exactly 700" statement rests on the surviving pp.1, 13 and 16.
- The competitive review could not reach YouTube itself.
- Small on-card print (category bands, card names inside table cards) is below 20 px at 1080p. The colour, icon and narration carry the meaning, and the key labels use large tags.
