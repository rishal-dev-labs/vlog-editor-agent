---
description: Health-check the local tools (Whisper, thumbnail maker, ComfyUI, ffmpeg) and report what is broken
argument-hint: [tool names, default all]
---

Run the **Tools keeper** (`tools-keeper` agent) check from the travel-vlog-editor skill (`references/local-tools.md`) for: $ARGUMENTS (all tools if empty).

1. Read `tools.dir` from `vlog.config.yaml` and its `TOOLS.md`.
2. Run `python tools/healthcheck.py --tools-dir <TOOLS_DIR> <tools>` from this plugin (or the copy in the tools folder).
3. For each broken tool, say what is broken and which install script fixes it. Ask before running an install script.
