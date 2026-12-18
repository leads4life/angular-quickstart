# Prompt: Finish the Missing Pieces (Level 6 + Packaging)

Paste the text below into the original chat, the one that still has the earlier frames and reference cards.

---

Finish the missing pieces of "Your Life at Every Level of Living on a $5,000 Sailboat" (16:9, lighthearted 2D indie cartoon). Scenes 1–38 and the four reference cards already exist in this chat. Scenes 46–58 (Levels 7–8) are written up as JSON. What's missing is Level 6, "The 2 A.M. Squall", which is scenes S39–S45. It was blocked by the image quota.

## Part 1: Level 6 specs (text only, no images yet)

Write S39–S45 as one JSON file, `level_6_the_2am_squall.json`, in the same structure as my Level 7 and 8 files:

- Top-level keys: `video_title`, `segments_included`, `section_start_timestamp`, `section_end_timestamp`, `section_duration_seconds`, `scenes`.
- Each scene has: `scene_id`, `file_name` (format `S##_L6_Name_XmXXs-XmXXs`), `section`, `timestamp`, `duration_seconds`, `status` set to `pending_generation`, `visual_prompt`, `narration` and `audio_sfx`.
- Timing: the section must end at exactly 11:18, where S46 begins. Work the start time backward from scene durations of about 15–17 seconds each.
- Continuity: use the same cast, palette and props as the reference cards. The protagonist is 32 and Ray is 68. The boat is the 1978 Catalina 27. Match the narration voice used in Levels 1–5, and include the bilge pump "whir-and-gurgle" and the storm ambience.
- Story: the squall hits at 2 a.m. and the bilge float switch decides what happens. It should set up Level 7, where he sits down eight months in and adds up the receipts.
- Don't repeat visuals from S1–S38.
- List any facts in S1–S38 that these scenes depend on, so I can check them.

## Part 2: Image generation

When Part 1 is approved, generate one frame per scene, S39–S45, using the reference cards for consistency. Name the files with the `S##_` convention from the manifest. If the quota blocks you again, tell me which scenes went through.

## Part 3: Packaging

Give me every generated image, S1–S45 and the four reference cards, as individual downloadable files. Don't give me a zip that only has placeholders. Add a `manifest_update.json` that sets scenes 1–45 to `completed` and lists the file name of each image.

---

## Notes

- Send Part 1 alone first if you want to review the Level 6 text before spending image credits.
- Frames for S46–S58 can be generated afterward from `level_7_the_math.json` and `level_8_the_way_out.json`.
