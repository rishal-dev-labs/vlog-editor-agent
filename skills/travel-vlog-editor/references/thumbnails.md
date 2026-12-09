# Thumbnail design

For the Thumbnail designer and Packaging and publish. Theory first (about 80%), design second (20%): people click on videos they want to watch, not on pretty pictures. Attention, interest, curiosity and a match between thumbnail, title and video matter more than design skill.

## Theory
- **Visual hierarchy**: 1 grab attention, 2 appeal to interest, 3 hook with curiosity.
- **Curiosity gap**: tease, trigger emotion, show a pain point or the end goal, before/after, tell a story with one image. Good clickbait only: it must truly show what is in the video.
- Thumbnail, title and intro hook build on each other; never put the same words on the thumbnail and in the title.
- Plan the thumbnail at the beat-sheet stage so the video delivers on it.
- Compare with competing videos on the same topic: would a viewer pick ours?

## Checklist (every thumbnail passes all of it)
- **Elements**: 3 max (words, people, symbols, products, background each count as one; a group of words is one). No clutter, no channel logo, no episode labels.
- **Text**: 4 words max, large, thick bold sans-serif, white or black (maybe yellow), hard outline or on a contrasting area. No emojis.
- **Face**: when it adds to the story: close-up (chest-up or head-and-shoulders), real exaggerated emotion, looking at camera, eyes on the upper third. Taken from raw 4K footage, never a soft frame from the edit.
- **Symbols** sparingly: an arrow or circle on the curiosity spot, red X / green tick for comparisons, ! or ?.
- **No-man's land**: nothing important in the bottom-right corner (duration stamp); avoid the right edge.
- **Contrast**: bright, saturated, complementary colours; darken or blur only behind the subject if needed; soft vignette fine; no hard borders, no flat solid backgrounds.
- **Composition**: no wasted space; elements may overlap or bleed off the edge; rule of thirds.
- **Quality**: 1280x720, light contrast and saturation boost; must look like a big creator's thumbnail, not a meme or slide template.
- **Branding**: consistent look and face across the series, never near-identical from episode to episode.
- **Shrink test**: at phone size (about 168x94) it reads in one second.
- Make 2-3 variants for YouTube's A/B thumbnail test; check CTR early and adjust.

## Lessons from professional travel thumbnails and creator feedback
- The person must pop: face brightly and evenly lit, warm, sharp; relight the face to match the scene's light.
- No white sticker outline or soft white glow; at most a soft edge light in the scene's colour.
- Never show a cut head, cut hair or a straight frame edge: keep the full hair in the cut-out, push any source-frame edge off the canvas (mirror if needed), fill a cut head with local inpainting or pick another frame.
- Mouth-open surprise or disgust works best.
- Background sharp, vivid and part of the story, only a light vignette.
- Minimal text: one short block (2-4 words) or none; white/yellow with dark outline and drop shadow.

## Production (local and free)
- Build with the local tools in `<TOOLS_DIR>` ([local-tools.md](local-tools.md)): `thumbmaker` for layout, cut-out, relight and text; ComfyUI for pro relighting, inpainting, face restore and upscale. Never paid image generators, never clicking through editors with screenshots.
- Frames: scan the raw clips with ffmpeg (`-skip_frame nokey` keyframes for a contact sheet), then a 5 fps burst around the chosen moment to pick the peak expression. Check orientation of portrait phone clips.
- Send the creator one contact sheet to pick from; propose 2-3 concepts, each paired with a title.
- If no footage frame works, ask the creator for a photo with a concrete example (e.g. "close-up selfie, mouth open in shock, looking at camera, window light on your face, plain wall behind, same jacket").
- Show each concept at full size plus a phone-size strip; the creator judges; fix in one round.
- Save to `<EPISODE_DIR>/assets/thumbnail` and log frame sources, settings and the pick in the episode record.
