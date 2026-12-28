# Local tools and local models

For the Tools keeper, Pipeline engineer, Footage logger, Thumbnail designer, Motion graphics designer, VFX artist and AI generator.

All heavy media work runs on the creator's own computer with free local models, from one folder: `<TOOLS_DIR>` (`tools.dir` in the config), indexed in `<TOOLS_DIR>/TOOLS.md`. The repo's `tools/` folder installs it. Never send footage to a cloud workspace for transcription or image work when the local tool exists: cloud sandboxes are slow (few CPU cores, no GPU) and worse at non-English speech.

## The tools

| Tool | What it does | Run |
|---|---|---|
| `whisper/` | Speech to text: faster-whisper large-v3 on the GPU, word timestamps, VAD speech map, optional English translation | `whisper/env/<bin>/python whisper/tx.py OUT.json [--en] [--lang hi] FILE[@start-end] ...` |
| `thumbnails/thumbmaker.py` | 1280x720 thumbnails + phone-size test: cut-out, face relight, bold text | `venv/<bin>/python thumbnails/thumbmaker.py job.json` |
| `comfyui/` + `thumbnails/comfy_person.py` | Local image models: IC-Light relight, Realistic Vision SD1.5 + inpainting, BiRefNet cut-out, CodeFormer face restore, Real-ESRGAN upscale | start ComfyUI on 127.0.0.1:8188, then `python thumbnails/comfy_person.py persons.json` |
| `graphics/` | Info cards and the vertical story window as 4K ProRes 4444 alpha clips | `venv/<bin>/python graphics/info_card.py ...`, `graphics/story_window.py` |
| HyperFrames (optional, installed separately) | HTML + GSAP to video for captions, callouts and custom graphics | see [motion-graphics.md](motion-graphics.md) |
| ClearerVoice-Studio (optional, installed separately) | Wind, noise and echo removal on dialogue | clean a copy for the mix only; transcribe the original; check the output level after every run |
| ffmpeg / ffprobe | Frames, proxies (NVIDIA `h264_nvenc`), keying, loudness | on PATH |

`<bin>` is `Scripts` on Windows and `bin` on macOS/Linux.

## Whisper rules
- Reuse first: check `whisper/*.json` and `<WORKING_DIR>` for transcripts that already exist; never transcribe a clip twice.
- Set `transcription.language` and `transcription.prompt` (place names, names, topic words) in the config; the prompt makes names come out right.
- `--en` adds an English translation pass; it can loop on near-silent clips, so leave it off unless needed.
- Run with Resolve idle when possible (they share the GPU). Run long batches detached and read `OUT.json.done` / `OUT.json.log`.
- Output per clip: `dur`, `vad` (speech ranges), `segments` with words `[start, end, word]`, optional `en`.

## Running tools from an agent
- On Windows, start every tool hidden (`subprocess` with `creationflags=CREATE_NO_WINDOW`, `stdin=DEVNULL`); never leave console windows open on the creator's screen.
- One heavy GPU job at a time (transcription, proxies, ComfyUI, render).
- Keep usage low: one contact sheet for picking, one small review image per round.

## Tools keeper (start of every session)
1. Read `<TOOLS_DIR>/TOOLS.md`.
2. Health-check only the tools this session needs: `python tools/healthcheck.py --tools-dir <TOOLS_DIR> whisper thumbnails comfyui ffmpeg`.
3. Rebuild a broken environment in place with its install script before the work starts, and tell the creator plainly what was broken. Never quietly fall back to a worse tool.
4. Before Python is upgraded or removed, list every venv in the tools folder and its base Python, and rebuild them on the new version straight after. (Lesson: removing an old Python silently broke the Whisper environment and transcription fell back to a slow cloud run.)
5. Every new tool gets its own subfolder, a line in TOOLS.md and a line in this file.

## Local LLM as the agent's brain (optional)
The agent itself can run on a local model through an Anthropic-compatible server (Ollama 0.14+ or LM Studio 0.4.1+). See the repo's `docs/local-llm.md`. Do not run a local LLM on the same small GPU while Resolve, Whisper or ComfyUI are working; they will run out of video memory.
