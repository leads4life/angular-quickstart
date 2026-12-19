# Sailboat video build (stills + Kokoro narration + ffmpeg)

Scripts that assemble "Your Life at Every Level of Living on a $5,000 Sailboat" without Blender.
They were written for a temporary working folder (`/tmp/.../scratchpad/vb`); the absolute paths at the top of each
script (`VB = ...`) must be edited for any other machine. Source pictures, the Kokoro model and the reference zips are not in this repo.

| File | Job |
|---|---|
| `script_v7.json` | Narration for all 60 scenes (third person, about Danny) and the 8 spoken level cards |
| `scripts/timeline.py` | Maps scenes S01-S38 to the supplied pictures |
| `scripts/draw_lib.py`, `scenes.py`, `scenes_extra.py` | Pillow drawings used as stand-ins for S39-S58 and the two extra Level 6 scenes (S59 lantern, S60 voltmeter) |
| `scripts/v7_audio.py` | Kokoro (`am_michael`) narration, one sentence at a time with pauses; slower on endings, faster on math; writes the timeline and voice track |
| `scripts/v14_video.py` | Static crops of each picture, hard cuts, black level cards, no camera movement; frames with text stay one full frame |
| `scripts/v15_xfade.py` | 0.4 s crossfade between consecutive scenes (not cards, not crops) |
| `scripts/film_light.sh` | Light 1970s-80s TV look (grain, fade, scan lines, soft vignette) |
| `scripts/v16_run.sh` | Runs everything and muxes the final file |

Scene order: S01..S43, S59, S60, S44..S58.
Run `v7_audio.py` with the Kokoro virtualenv's Python; the other scripts use system Python with Pillow and numpy.
