# Motion graphics and maps

For the Motion graphics designer, with the VFX artist and Editor.

## Principles
1. **Explain, don't decorate.** Each graphic answers the line being spoken. If it only repeats a word, cut it. At most one idea per sentence; reflective lines stay clean.
2. **One system per series**: one accent colour, one type set and one card style from the config. Vary layout, never the palette.
3. **Calm motion**: entrances 0.3-0.5 s ease-out, short fades out. Energy comes from the edit, not wobbling text.
4. **Numbers are events**: count up and land on the spoken number.
5. Copy fixed series formats (title, location tag, cards) from the last published episode. Don't redesign them.

## Workflow
1. **Spot**: from word timestamps, list each line that needs a graphic: timecode, words it lands on, content, why it helps.
2. **Storyboard**: 1-3 stills per graphic on one contact sheet. **STOP for approval.**
3. **Build** at 3840x2160 as transparent overlays (ProRes 4444 with alpha), synced to the words.
4. **Check** start, middle and end frames at 100%: safe area, clipped or missing glyphs, clean alpha, verified numbers.
5. **Hand over** the file, a sound cue list and a review clip. The Editor places it from the approved change list.

## Engines
- **HyperFrames** (HTML + GSAP to video, optional): custom scenes and reusable effects such as pop captions, marker circles, headline cards, odometers and lower thirds.
- **`tools/graphics/`**: info cards and story windows, no browser needed.
- **Resolve**: punch-ins, speed ramps, freeze frames, transitions and Magic Mask work on the footage itself, so they stay in Resolve.
- Complex scripts such as Devanagari need a text engine with shaping support (RAQM or a browser). Look at every line before using it.

## Text behind a subject
Place the text between the clip and a masked copy of it. Set every transform on the masked copy before tracking. Text that must stay readable goes in front. Hide at most about a third of the letters. Check the frame after every restart and before every render.

## Maps
- Use a map only where the story needs it, not one per stop. The next-stop voice-over plays on the map.
- **Draft first**: a brief (stops in order, coordinates, transport per leg, the line each beat lands on) and 4-6 stills. Render only after the creator confirms.
- Move from globe to country to route as one camera move. The vehicle matches the real transport.
- Use a real GPS track when there is one, otherwise a road route between verified stops. The Fact checker verifies coordinates and local spelling.
- Use sources licensed for monetised video (for example AWS Terrain Tiles, Natural Earth, OpenStreetMap routes) and credit them in the description.
- Check that no label is cut off, especially on the last frame.
