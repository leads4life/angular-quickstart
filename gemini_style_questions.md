# Questions for Gemini: style breakdown of the reference video

**How to use:** Open Gemini, attach the reference video (the "Your Life at Every Level of Living in Your Car" one), then paste everything below the line. If the answer is cut off, say "continue from question N". Paste all answers back to Claude.

---

You are helping me remake a different story in the exact style of the attached video. I need facts I can build from, not impressions.

**Rules for every answer**
1. Give a timestamp (mm:ss) for every claim, and a short quote or on-screen description as evidence.
2. If you can't tell, write "can't tell". Do not guess or fill gaps.
3. Prefer tables. Prefer exact numbers over words like "about" or "fast".
4. If two of your answers would contradict each other (for example average shot length vs. a shot list), tell me and fix it.

## A. The hook (0:00–1:00)
1. Shot by shot: timestamp, what is on screen, camera move, the exact words spoken, and the exact length of every pause.
2. What does the viewer learn in the first 10 seconds, and what do they have to keep watching to find out?
3. Is there a title card, logo, intro sting, or channel branding? How long does each last?
4. Is there a "promise" line, and what is it (word for word)?

## B. Narrator voice
5. Describe the voice in plain words: pitch (low, mid, high), warmth, roughness (smooth or gravelly), and how close the mic sounds.
6. Real person or synthetic? Give the evidence. If synthetic, which engine does it most resemble?
7. Words per minute for each level separately (table), plus the fastest and slowest 30-second stretches.
8. List 10 lines where the delivery changes (slower, quieter, flatter, longer pause). For each: timestamp, the line, and exactly how it differs from the normal lines.
9. How long are the pauses (in seconds): between sentences, before a number, after a short 2–4 word line, at the end of a level? Give a typical range for each.
10. Does the pitch drop at the end of sentences? Does the voice ever sound amused, sad, or angry, or is it always level?
11. Does the narrator ever breathe audibly, laugh, or stumble?

## C. Script and writing
12. Give me the full transcript with timestamps every 10–15 seconds. (If too long, split into 3 parts.)
13. Sentence length: average words per sentence, percent under 6 words, longest sentence in the video (quote it).
14. Point of view and tense. Does the narrator ever say "I" or "we"? Does the narrator ever address the character by name?
15. List every repeated phrase or refrain, with each timestamp.
16. How are numbers and money said out loud (for example "six thousand nine hundred" vs. "sixty-nine hundred")?
17. For each level: the opening line, the closing line, and what emotion the closing line leaves.
18. Where does humor appear? Quote each joke and say how it is delivered.
19. Is there a "twist", "turn", or "worst moment"? Where is it and what sets it up?

## D. Level cards and structure
20. For each level card: start, end, exact text on screen (and its font style, size, colour), exact words spoken over it, and whether any sound or music plays.
21. How long is each level, and what is its single job (introduce a rule, spend money, show a loss, a comfort, and so on)?
22. Does each level start with a calm beat or a problem? Does it end on a verdict, a cliffhanger, or a number?
23. Is there a recap or summary near the end? How long, and what does it list?

## E. Pictures and camera
24. How many distinct pictures does each level use? What is the longest a single picture stays on screen, and the shortest?
25. Give the full list of every picture change in minutes 0–6, then 6–12, then 12 to the end: timestamp, a one-line description, and the camera move on it (push in, pull out, pan left or right, still).
26. Is the camera always moving, or are there still shots? How big is a typical push-in (a little, or noticeable)?
27. Transitions between pictures: hard cut, dissolve, fade, or something else? Do transitions differ between levels?
28. Art style in detail: line weight, colour palette per level (day vs. night vs. interior), texture or grain, level of detail in faces and backgrounds.
29. Does the main character look the same in every picture? How are they drawn (face visible, from behind, silhouette)?
30. Which props appear again and again? List them, with the first timestamp for each.
31. How is the passage of time shown (a clock, a date, light changes)?

## F. On-screen text and numbers
32. List every number, price, or text that appears on screen: timestamp, what it says, where it sits on the image, and whether it is part of the picture (a receipt, a phone screen) or added on top.
33. Is there any running counter, progress bar, or "cost so far" display? If yes, describe it exactly.
34. Are there captions or subtitles?

## G. Music and sound
35. Music: when does it start, when does it stop, and is it present under speech or only in the gaps? Give the first and last 15 seconds in detail.
36. How loud is it compared to the voice (quieter, much quieter, same)? Does it get louder at emotional moments?
37. Genre, instruments, tempo, key or mood. Does it change per level?
38. Sound effects: list at least 20 with timestamp, the sound, and what was happening on screen. Are they continuous background sounds or only single hits?
39. Is there any silence? Where, and how long?
40. Is there any ambient bed (room tone, wind, traffic) under the narration? When?
41. Does the overall loudness stay level, or does the video get louder or quieter at points?

## H. Retention and pacing
42. Where would a viewer most likely stop watching, and what does the video do at that moment to keep them?
43. List every "open loop" (a question or promise that is answered later): where it is opened and where it is closed.
44. Does the narrator ever speak directly to the viewer (a question, a challenge)? Quote it.
45. Is there a call to action (subscribe, comment) anywhere? Where and how is it worded?
46. How does the video's energy change across the 19 minutes? Give a 1–10 score for each minute.

## I. Ending
47. The last 90 seconds, shot by shot, word for word. Include the very last frame and the last sound.
48. How long is the outro after the last spoken word?
49. What is the final emotion, and what image carries it?

## J. Packaging (for the upload)
50. Title, and a guess at why it works. Give 5 alternative titles in the same style.
51. Describe the thumbnail if you can see it (or what you would expect it to show).
52. Video description: is there a pinned comment, chapters, or links? What does the first line say?
53. Are chapter timestamps used? Give them.

## K. Honest critique
54. What are the 5 weakest things in this video (pacing, visuals, sound, script)? I do not want to copy them.
55. What makes this video feel professionally made that I have not asked about?
56. If you had to remake this story with a different subject, which 5 style rules would you never break?

## L. Final output
57. End with a single JSON block with these fields:
`narrator { pitch, warmth, wpm_by_level[], pause_sec { between_sentences, before_number, after_short_line, level_end } }`,
`script { avg_sentence_words, short_sentence_pct, refrains[] }`,
`levels [ { start, end, title, spoken_over_card, job } ]`,
`pictures { per_level[], longest_hold_sec, avg_hold_sec, transitions }`,
`text_overlays { count, style, placement }`,
`music { present_under_voice, level_vs_voice, genre, start, end }`,
`sfx { style, count, example_timestamps[] }`,
`hook { first_line, promise_line, first_picture }`,
`ending { last_line, last_image, outro_seconds }`.
