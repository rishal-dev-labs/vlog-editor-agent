# Local tools

Free, local tools the agent team uses for heavy media work, so footage never has to leave your computer.

| Folder | Tool | Needs |
|---|---|---|
| `whisper/` | faster-whisper large-v3 transcription with word timestamps and a VAD speech map | NVIDIA GPU recommended (CPU works with `--cpu`, slowly) |
| `thumbnails/` | `thumbmaker.py` (cut-out, face relight, bold text, phone-size test) and `comfy_person.py` (pro relight via ComfyUI) | shared `venv/` |
| `comfyui/` | ComfyUI with IC-Light, Realistic Vision SD1.5 + inpainting, BiRefNet, CodeFormer, Real-ESRGAN | NVIDIA GPU with 6 GB+, ~8 GB disk |
| `graphics/` | 4K ProRes 4444 info cards and the vertical story window | shared `venv/`, fonts |
| `healthcheck.py` | checks every tool and tells you which install script fixes it | any Python 3.9+ |

## Install

Copy this `tools/` folder to where you want your tools to live (that path is `tools.dir` in `vlog.config.yaml`), then:

```bat
:: Windows (needs Python 3.12 and ffmpeg: winget install Python.Python.3.12 Gyan.FFmpeg)
install.bat            :: shared venv + fonts + face model + Whisper
install.bat comfyui    :: also ComfyUI and its models (~8 GB)
```

```bash
# macOS / Linux
./install.sh
./install.sh comfyui
```

Then copy `TOOLS.md.template` to `TOOLS.md` (the installer does this) and fill in your machine details. Agents read `TOOLS.md` first in every session.

## Check

```bash
python healthcheck.py                 # everything
python healthcheck.py whisper ffmpeg  # just these
```

## Use

```bash
# Transcribe (Hindi with place names; add --en for an English translation)
whisper/env/Scripts/python whisper/tx.py ep6.json --lang hi --prompt "Reykjavik, Vik, Skogafoss" clip1.mp4 clip2.mp4@0-90

# Thumbnail
venv/Scripts/python thumbnails/thumbmaker.py my_job.json

# Info card (4 s, ProRes 4444 with alpha)
venv/Scripts/python graphics/info_card.py --label "Fun fact" --text "This lake never freezes." --out card.mov
```

Use `bin/` instead of `Scripts/` on macOS and Linux.

## Rules the agents follow
- Reuse transcripts that already exist; never transcribe a clip twice.
- One heavy GPU job at a time; Resolve, Whisper, ComfyUI and a local LLM all compete for video memory.
- On Windows every tool runs hidden (no console windows).
- Before upgrading or removing Python, list every venv here and rebuild them straight after.
- Model and font licences: Realistic Vision (CreativeML Open RAIL-M), IC-Light, BiRefNet, CodeFormer (S-Lab licence, non-commercial), Real-ESRGAN (BSD-3), fonts (SIL OFL). Check them before commercial use.
