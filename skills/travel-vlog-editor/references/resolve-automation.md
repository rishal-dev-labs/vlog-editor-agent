# DaVinci Resolve automation, pipeline and file management

For the Pipeline engineer.

## Folders per episode
- Raw footage stays where it is (`footage.*` in the config, often a slow external USB drive).
- Active episode working folder: `<EPISODE_DIR>` (from `episode_dir`, e.g. `<PROJECTS_DIR>/<SERIES_NAME> Ep{N}`), containing `raw/` (copies of only the clips the edit uses, same relative layout as the source) and `assets/` (cards, VOs, memes, thumbnails). These are throwaway working copies; the originals stay put.
- One Resolve project per episode (e.g. "<SERIES_NAME> Ep{N} - Rough Cut") with edit timelines, BACKUP timelines and a separate FINAL timeline for rendering.

## Episode setup (new episode N)
1. Create `<EPISODE_DIR>` with `raw/` and `assets/`.
2. Create a new Resolve project: 3840x2160, footage frame rate, DaVinci YRGB Color Managed v2, Rec.709 Gamma 2.4 output, cache in `<PROXY_DIR>/CacheClip`, Proxy handling Prefer Proxies, timeline proxy resolution Quarter. Don't add new episodes to an old project.
3. Log footage first, then copy only the clips the edit will use into `raw/` (robocopy/rsync, same relative layout), verify sizes, and import or relink the media pool to the copies.
4. Make proxies for the used clips only, link them, verify names match.
5. Keep each episode's job files in its own folder (`<PROXY_DIR>/_jobs/ep{N}`: job list, copy list, logs, runner script) so episodes never overwrite each other's jobs. One heavy job at a time, detached, with a check-in to relink when it finishes.

## Episode wrap-up (after publishing, each step with the creator's OK)
1. Relink the project back to the original media (`ReplaceClip`) and confirm no offline media.
2. Move files that exist only in `<EPISODE_DIR>` (new VOs, downloaded memes, new graphics) into `<SFX_LIBRARY_DIR>` or the series asset folder.
3. Export the project (.drp) to `<ARCHIVE_DIR>` as the long-term backup.
4. Then delete `<EPISODE_DIR>` and that episode's proxies (they can be regenerated).

## Drives, proxies and cache (check at the start of every session)
- List the drives that hold footage, working files, proxies and exports; time a 50 MB read on each, check free space, check every clip is online. Tell the creator plainly if a drive is slow, nearly full or disconnected, what that will cause (stutter, slow proxies, slow render, offline clips) and the fix.
- Footage on an external USB drive: copy the used clips to the fast internal drive (`<EPISODE_DIR>/raw`), verify sizes, relink.
- USB drives can drop out together during long jobs. Background scripts must wait for the drive to come back (check a known folder exists before each file, sleep and retry) and log every step. If drives vanish, ask the creator to replug them (ideally another port) and turn off USB selective suspend.
- **Proxies on the GPU, never the CPU** (CPU ProRes took ~11 min per clip; GPU 5-30 s): `ffmpeg -nostdin -hwaccel cuda -i SRC -vf scale=1920:-2 -c:v h264_nvenc -preset p5 -cq 23 -c:a aac OUT.mp4` (1080 wide for vertical; ProRes 4444 at half size only for cards with alpha). Only for clips used in the timelines, written under `<PROXY_DIR>`, run detached; link each with `MediaPoolItem.LinkProxyMedia`, set Prefer Proxies, then verify each proxy name matches its source clip (wrong links show the wrong footage; proxies can also show vertical clips rotated differently).
- Render cache: Smart mode in `<PROXY_DIR>/CacheClip`; don't create new cache folders.
- Don't start proxy, copy or render jobs while frame checks or edits run in Resolve.
- If Resolve shows an empty "Untitled Project", reload the vlog project before doing anything. Never leave Resolve in Dynamic Trim mode or with Loop playback on after scripted GUI edits.

## Timeline dumps
Before each work session and before each render, dump every timeline item (track, name, start, end, left offset, enabled, volume) to `<WORKING_DIR>/ep{N}_agents/pipeline/timeline_<date-time>.json` and diff it with the previous dump. Changes you didn't make (the creator edited in Resolve) go to the Director before anything else, so no cut is ever applied twice.

## Who does what in Resolve
Scripts are one of three ways of working. Pick the best one per step and say which one in the plan.

| Step | By script | By screen control (with permission) | By hand (the creator) |
|---|---|---|---|
| Timeline build, trims, ripples, markers | yes | - | final trims by feel |
| First balance per shot (CDL), LUTs, copying grades | yes | - | - |
| Creative grade, hero shots, difficult faces | - | windows, qualifiers, curves | yes, the creator's eye decides |
| Magic Mask, tracked windows, keyframes, retime curves | tracking after the points are placed | yes | yes |
| Noise reduction, ResolveFX, Super Scale | check the values | yes | yes |
| Clip levels, stems, render jobs | yes | - | listening and approval |

- Mark each step that is waiting for hand work with a red marker and one plain line: what to do, where, and how it should look.
- One mask or window template can be built by hand on a hero shot, exported as a still (.drx) and applied to the other shots by script. Re-check every shot after it.
- Hand work is protected. Before any script runs, compare the timeline with the last snapshot, ask about changes, and never apply an automatic grade over a hand grade. List hand-graded clips and skip them in every pass over all clips.
- After hand work, take a new snapshot and a still of each changed shot, so a restart can't lose it unnoticed.

## Resolve scripting API notes
- Always `SetCurrentTimeline` before editing: `MediaPool.AppendToTimeline` and `DeleteClips` act on the current timeline; track enable states read wrong on non-current timelines.
- `AppendToTimeline` places clips (startFrame/endFrame in source frames at the clip's own fps, trackIndex, recordFrame, mediaType 1 video / 2 audio). It does not ripple-insert. To change part of a clip's volume, split it by deleting and re-appending segments with continuous source offsets.
- Clip gain: `TimelineItem.SetProperty("AudioVolume", dB)`. Position: Pan, Tilt, ZoomX, ZoomY; crops clamp (CropTop/CropBottom max about 540).
- Stills appended by API come in at a fixed default length and can show Media Offline past the first frame: render stills (polaroid cards, AI images) to short ProRes 4444 alpha .mov clips with ffmpeg (1920x1080 is enough and much faster) and place those instead.
- Speed ramps: `SetSpeed` with Optical Flow on b-roll only, never on dialogue.
- Magic Mask: `CreateMagicMask` only works after subject points are clicked in the Color page GUI; then add an Alpha Output and connect the key; never click Invert by mistake. Do these GUI steps with the creator (or via computer use with their permission).
- No keyframes, retime curves, qualifiers or NR parameters via the API: do them in the GUI or mark them red for the creator.
- Check results with frame grabs after every visual change.
- Duplicate a timeline as a backup before any large replace (music, memes, structure).
- Units: `AppendToTimeline` startFrame/endFrame are in the clip's own frames (variable-frame-rate phone clips can report 28 fps), but `TimelineItem.GetLeftOffset()` is in timeline frames. Convert via seconds and verify the placed item's start/end afterwards. Sped-up clips map timeline frames to source frames times the speed.
- Timeline start is usually 01:00:00:00 (frame 108000 at 30 fps); compute timecodes with code, never by hand.
- `AppendToTimeline` often lands 1 frame short: always `SetEnd` to the exact frame and verify.
- A slot occupied by a disabled clip blocks `AppendToTimeline` on that track: delete it or use a free track.
- Ripple delete a range (all tracks): append a filler clip on an empty video track over the exact range, fix its end with `SetEnd`, then `tl.DeleteClips([filler], True)`. Items crossing the range are trimmed; items fully inside it on any track are deleted, so re-add anything that should stay (VO, cards, sounds). Alternative: `SetMarkInOut` then Edit > Ripple Delete in the GUI.
- Ripple insert: `tl.SetCurrentTimecode(tc)` then `tl.InsertGeneratorIntoTimeline('Solid Color')` inserts 150 frames on all tracks; delete the generator, fill the gap, ripple-delete the extra.
- Freeze frame: append 1-2 source frames, `SetSpeed({'Percentage': 0.0})`, `SetEnd` to the wanted length, `CopyGrades` from the original, copy Zoom/Pan/Tilt.
- Moving an item: note media, left offset, length and AudioVolume, delete, re-append at the new record frame, restore volume. Replacing an item but keeping its grade: append a temp copy, `CopyGrades` old to temp, delete old, append new, `CopyGrades` temp to new, delete temp.
- Pan/Tilt units depend on the clip's source size; adjust in small steps and check a still (`ExportCurrentFrameAsStill`).
- Ducking by clip gain: `SetProperty('AudioVolume', dB)` per music/ambience item under VO (about -19 dB under VO).
- `SetRenderSettings` can return False while the job is still correct: read the job back from `GetRenderJobList` and check format, size and name.
- Check every track is enabled and unlocked by script before rendering (a disabled V1 once slipped into a test render).
- Overlay text/cards built with Pillow as ProRes 4444 alpha; non-Latin scripts (e.g. Devanagari) need a font that supports them and Pillow's RAQM layout engine. Moving an alpha region inside a card: crop the parts and overlay them on a transparent source; alpha tricks with `geq` leave ghosts.
- Green-screen clips: key with ffmpeg (`chromakey` + `despill` to ProRes 4444 alpha), then `ReplaceClip` on the media pool item, or use Resolve's 3D Keyer.
- Razor (Ctrl+B) needs the timeline focused and acts on selected clips if any are selected.

## File and library management
- New sounds and assets go into `<SFX_LIBRARY_DIR>` category folders; give unclear files descriptive names that keep the original ID; log moves in a dated `_reorganised_<DATE>.txt`; add sounds to `index.csv`.
- Corrupt files, duplicates and junk go to `_review_or_delete` for the creator; claim-risk audio goes to `_claim_risk`.
- Moving files: copy, verify size, delete verified originals only after the creator's OK; keep personal voice memos unless told otherwise.
- After any move or rename, relink every affected media pool clip (`ReplaceClip`) and confirm no offline media.
- Deleting needs the creator's permission; if not granted, leave the files and say so.
