<p align="center"><img src=".claude-plugin/icon.png" width="120" alt="vlog-editor-agent icon"></p>

# Vlog Editor Agent

**A story-first post-production team for vlogs in DaVinci Resolve: one Director agent and 22 specialists that plan, cut, score, mix, grade, review, thumbnail and publish your episodes, with your approval at every important step.**

[![Validate](https://github.com/rishal-dev-labs/vlog-editor-agent/actions/workflows/validate.yml/badge.svg)](https://github.com/rishal-dev-labs/vlog-editor-agent/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-D97757)](#claude-code-plugin-recommended)
[![Agent Skills](https://img.shields.io/badge/format-Agent%20Skills-8A2BE2)](https://agentskills.io)

You bring raw footage from your phone, camera or drone. The agent team finds the story with you, edits without ever cutting someone mid-sentence, scores and mixes like a film, grades the footage, and delivers a 4K episode with subtitles, Shorts, thumbnails and publishing text. Transcription, thumbnails and graphics run on **free local models on your own computer**, and the agents themselves can run on **Claude or a local LLM**.

It was built while editing a real multi-day Iceland road-trip series and then generalised, so every rule in it comes from a real edit.

**New in v3.0:** quality gates that need proof instead of "done", a learning loop that turns every correction into a rule, Solo, Crew and Studio modes to control token cost, a full story method, and three new specialists. See the [changelog](CHANGELOG.md).

---

## Contents

1. [What you get](#1-what-you-get)
2. [How it works](#2-how-it-works)
3. [The agent team](#3-the-agent-team)
4. [Requirements](#4-requirements)
5. [Install](#5-install)
6. [Configure](#6-configure)
7. [Use it](#7-use-it)
8. [Local tools (Whisper, ComfyUI, thumbnails, graphics)](#8-local-tools)
9. [Local LLM as the brain](#9-local-llm-as-the-brain)
10. [What the agents produce](#10-what-the-agents-produce)
11. [The rules it always follows](#11-the-rules-it-always-follows)
12. [Repository layout](#12-repository-layout)
13. [Customising](#13-customising)
14. [Privacy and safety](#14-privacy-and-safety)
15. [FAQ and troubleshooting](#15-faq-and-troubleshooting)
16. [Contributing and licence](#16-contributing-and-licence)

---

## 1. What you get

| Area | What the team does |
|---|---|
| **Story** | Finds the episode's emotional centre with you, writes a one-page story brief, builds an arc, opens loops and closes them visibly, links every scene join, writes the beat sheet and voice-over scripts |
| **Editing** | Cuts only in silent gaps from a speech map and word timestamps, J/L-cuts, softened jump cuts, b-roll over talking, pattern breaks, a fine cut and picture lock, a library of eight sequence types |
| **Music** | Film-composer method: spotting sheet, intensity curve, layered score (bed, theme, pulse, signature, accents, world), key-compatible stacking, phrase-aware edits, hits on cuts and reveals |
| **Sound** | Dialogue-first mix, ducking, ambience, foley, an emotion sound map, a sound on every pop-in, loudness test at -14 LUFS / -1 dBTP |
| **Colour** | HDR colour management, shot matching across cameras, a series look, skin-tone checks, 4K noise reduction and sharpening in the right order |
| **Effects** | Text behind subject, tracked labels, info cards, story windows, cost cards, route maps, speed ramps, memes (only if you allow them) |
| **Review** | A retention review like a first-time viewer, an independent QA pass that did not build the edit, a proof checklist before anything reaches you, and a regression check against the last approved version |
| **Learning** | Every mistake, correction and approved idea is logged and proposed as a rule; approved rules apply from the next session |
| **Delivery** | 4K export, SRT subtitles, 3-5 vertical Shorts, thumbnails built locally, titles, chapters, description and credits |
| **Pipeline** | Episode setup and wrap-up, GPU proxies, drive checks, timeline snapshots and diffs, Resolve scripting, tool health checks |

It works in four places from the same files:

| Where | What you install | Best for |
|---|---|---|
| **Claude Code** | Plugin: Director + 22 subagents + commands + skill | The full team, recommended |
| **Standalone app** | `vlog-agent` terminal app (Claude Agent SDK) | Running without opening Claude Code; local LLMs |
| **Claude.ai / Claude desktop app** | The `travel-vlog-editor` skill zip | Chatting with the Director in the Claude app |
| **GitHub Copilot, Codex, Cursor, Gemini CLI** | Clone the repo (`AGENTS.md`, Copilot custom agent) | Teams that live in another coding agent |

---

## 2. How it works

### Architecture

```mermaid
flowchart TB
    You([You, the creator]) <-->|approvals, answers, feedback| D

    subgraph Agent["Agent layer: Claude Code plugin, vlog-agent app, Claude.ai skill, Copilot agent"]
        D[Director<br/>skill: travel-vlog-editor]
        D --> S[22 specialist agents<br/>agents/*.md]
        D -.reads.-> C[(vlog.config.yaml)]
        D -.reads.-> REF[(references/*.md)]
    end

    subgraph Brain["Model"]
        CL[Claude]
        LL[Local LLM<br/>Ollama / LM Studio]
    end
    Agent --- CL
    Agent -. optional .- LL

    subgraph Machine["Your computer"]
        R[DaVinci Resolve Studio<br/>scripts, screen control<br/>and work by hand]
        T[Local tools<br/>Whisper, ComfyUI, thumbmaker,<br/>graphics, HyperFrames, ffmpeg]
        F[(Footage, SFX library,<br/>music, LUTs)]
    end
    S --> R
    S --> T
    S --> F
```

- The **Director** is the only agent that talks to you. It plans, delegates and merges results, and stops for your approval.
- **Specialists** each get a narrow job, the files they need and nothing else. Reviewers are read-only.
- **Heavy media work stays local**: transcription, cut-outs, relighting, cards and proxies run on your GPU with free models.
- **DaVinci Resolve** does the real finishing: the cut, grade, masks, mix and render. The work there is shared three ways:

| How | What it covers in Resolve |
|---|---|
| **By script** (Resolve MCP server or scripting API) | Building and trimming the timeline, markers, basic balance values, LUTs, copying grades, stabiliser, clip levels, render jobs, checks |
| **By screen control** (an agent clicks in Resolve, with your permission) | Magic Mask points, windows and qualifiers, noise reduction settings, keyframes |
| **By hand** (you) | Creative grading of important shots, final trims by feel, listening to the mix, every approval |

The agents compare the timeline with the last snapshot before each session, so your hand work is noticed and kept, never overwritten. More detail: [who does what in Resolve](skills/travel-vlog-editor/references/resolve-automation.md#who-does-what-in-resolve).

### The episode flow

```mermaid
flowchart LR
    P0[0. Tools keeper +<br/>Pipeline engineer<br/>tools, drives,<br/>timeline snapshot] --> P1[1. Footage logger<br/>+ Drone specialist<br/>transcript, speech map,<br/>best moments]
    P1 --> P2[2. Story writer +<br/>Dialogue and script writer<br/>+ Fact checker, first passes from<br/>composer, graphics, thumbnails]
    P2 --> G1{{"STOP<br/>you approve the<br/>beat sheet"}}
    G1 --> P3[3. Sound first, then build<br/>Editor, Composer, Music, Sound,<br/>VFX, Graphics, Memes, AI gen]
    P3 --> G3{{"Fine cut:<br/>you lock<br/>the picture"}}
    G3 --> P4[4. Colourist]
    P4 --> P5[5. Retention reviewer<br/>then fixes]
    P5 --> P6[6. QA reviewer<br/>proof checklist]
    P6 --> G2{{"STOP<br/>you approve<br/>the render"}}
    G2 --> P7[7. Subtitles, Shorts,<br/>Thumbnails, Packaging]
    P7 --> W[Wrap-up<br/>relink, archive, clean]
    W --> L[(Lessons log)]
    L -. approved rules .-> P0
```

### Nothing counts as done without proof

```mermaid
flowchart LR
    B[Work finished] --> C{Compliance gate<br/>every rule ticked<br/>with proof?}
    C -- no --> B
    C -- yes --> Q{Independent QA<br/>did not build it}
    Q -- findings --> B
    Q -- pass --> Y{{You approve<br/>the render}}
    Y --> R[Render]
    R --> G{Regression check<br/>vs last approved}
    G -- unexplained<br/>difference --> B
    G -- clean --> D[Deliver]
```

Details: [references/quality-gates.md](skills/travel-vlog-editor/references/quality-gates.md).

### It learns from every edit

A mistake, a correction or an idea you liked becomes a log row and a proposed rule in the same reply. You approve it, it is merged into the skill, and the next session starts with it. Rules you decline are never proposed again. Details: [references/learning-loop.md](skills/travel-vlog-editor/references/learning-loop.md).

### Three modes control cost

| Mode | Agents | Use for |
|---|---|---|
| Solo | The Director does every role | A question or one tweak |
| Crew (default) | Director + separate QA reviewer and shot finder | Fix rounds |
| Studio | Specialists in parallel | A new episode from scratch |

Say "Studio mode" to switch, or set `agent.mode` in the config.

### Picture and sound are designed together

```mermaid
sequenceDiagram
    participant SW as Story writer
    participant SC as Score composer
    participant ED as Editor
    participant FX as VFX artist
    participant SD as Sound designer
    participant DIR as Director
    SW->>SC: Spotting session on the beat sheet (music in/out, intensity, silences)
    ED->>SC: Rough cut + scene timings
    SC->>ED: Beat grid, hit points, cut suggestions
    ED->>ED: Nudge b-roll cuts onto beats (never dialogue)
    SC->>FX: Hit points for titles and transitions
    SC->>SD: Hit points for SFX and emotion sounds
    SC->>SC: Refit music to final picture, set the mix
    Note over SW,SD: Repeat after every picture change
    DIR-->>ED: Story and dialogue win every conflict
```

### Every change goes through you

```mermaid
sequenceDiagram
    actor You
    participant D as Director
    participant A as Specialist
    participant R as Resolve
    D->>R: Dump timeline, diff with last snapshot
    D->>You: "Resolve changed since last time: ...?" (only if it did)
    You->>D: Feedback (e.g. "cut 2:14-2:20, bigger laugh at 5:03")
    D->>You: Numbered change list: where, what is there now, what changes, why, cost
    You->>D: 1 go, 2 no, 3 change to ...
    D->>A: Apply only the "go" items
    A->>R: Backup timeline, edit from the end backwards
    A->>D: Done / not done / changed, with new timecodes
    D->>You: Report + red marker and playhead 3 s before each cut
```

---

## 3. The agent team

```mermaid
mindmap
  root((Director))
    Prep
      Tools keeper
      Pipeline engineer
      Footage logger
      Drone specialist
    Story
      Story writer
      Dialogue and script writer
      Fact checker
    Build
      Editor
      VFX artist
      Motion graphics designer
      Meme and comedy editor
      AI generator
    Sound
      Score composer
      Music supervisor
      Sound designer
    Finish
      Colourist
    Review
      Retention reviewer
      QA reviewer
    Deliver
      Subtitles
      Shorts and reels director
      Thumbnail designer
      Packaging and publish
```

| Agent | Job | Tools |
|---|---|---|
| `director` | Plans, delegates, collects approvals, owns the task list. The only one who talks to you | all |
| `tools-keeper` | Health-checks and repairs the local tools at the start of every session | files, shell |
| `pipeline-engineer` | Timeline dumps, drives, proxies, cache, relinking, render settings, episode setup and wrap-up | all (Resolve MCP) |
| `footage-logger` | Clip inventory, local Whisper transcript, VAD speech map, best moments | files, shell |
| `drone-specialist` | Rates drone shots, matches them to script lines, verifies places from GPS | files, shell |
| `story-writer` | Story brief, emotional centre, arc, hook, beat sheet, story review, approval list | files, web |
| `dialogue-script-writer` | Bite list, radio cut, join-check table, voice-over script, on-screen wording | files, web |
| `fact-checker` | Verifies every claim on screen and in VO with sources | files, web |
| `editor` | Builds and revises the Resolve timeline from approved items only | all (Resolve MCP) |
| `vfx-artist` | Text behind subject, tracked labels, transitions, trend check | all |
| `motion-graphics-designer` | Titles, cards, captions, count-ups and route maps, storyboard first | all |
| `score-composer` | Spotting sheet, layers, beat grid, hit points, cue sheet | files, shell |
| `music-supervisor` | Finds and clears licence-safe music, credits | files, shell, web |
| `sound-designer` | SFX, ambience, emotion sounds, dialogue cleanup, loudness test | all |
| `meme-comedy-editor` | Jokes, memes, stings and laughs (only if allowed) | files, shell |
| `ai-generator` | Voice-overs, your own VO cleanup, rare AI images or stingers | all (voice MCP) |
| `colourist` | Grade, shot matching, series look, 4K finishing | all (Resolve MCP) |
| `retention-reviewer` | First-time-viewer review with timestamped fixes (read-only) | read, shell |
| `qa-reviewer` | Independent final checklist, proof check and privacy pass (read-only) | read, shell |
| `subtitles` | SRT files per language from the final export | files, shell |
| `shorts-editor` | 3-5 vertical Shorts, each a small story | files, shell |
| `thumbnail-designer` | Thumbnail concepts and builds with the local tools | files, shell |
| `packaging-publisher` | Titles, description, chapters, tags, credits, upload checklist | files, web |

The agent files in [`agents/`](agents) are generated from one table in [`scripts/build_agents.py`](scripts/build_agents.py), so the plugin, the app and the Copilot agent always describe the same team.

---

## 4. Requirements

| Need | Notes |
|---|---|
| **DaVinci Resolve Studio** | Where the edit, grade, mix and render happen. With a Resolve MCP server the agents script the repeatable steps. Without one, they write exact plans and mark each step for you to do by hand |
| **Screen control** (optional) | Lets an agent do Color page steps that scripts can't reach. Without it, you do them by hand |
| **An agent host** | Claude Code (2.1+), or Python 3.10+ for the standalone app, or the Claude app, or Copilot/Codex/Cursor |
| **A model** | Claude (Pro/Max plan or an API key), or a local LLM through Ollama 0.14+ / LM Studio 0.4.1+ |
| **Local tools** (recommended) | Python 3.12, ffmpeg, git; NVIDIA GPU with 6 GB+ for Whisper and ComfyUI (CPU and Apple work, slower) |
| **Disk** | ~3 GB for Whisper large-v3 and the tools venv; ~8 GB more for ComfyUI models; space for proxies and 4K renders |

---

## 5. Install

### Claude Code plugin (recommended)

```text
/plugin marketplace add rishal-dev-labs/vlog-editor-agent
/plugin install vlog-editor-agent@vlog-editor-agent
```

On Claude Code 2.1.275 or later you can do it in one step:

```text
/plugin install vlog-editor-agent --marketplace rishal-dev-labs/vlog-editor-agent
```

You get the `director` agent, 22 specialist subagents (`/agents` lists them as `vlog-editor-agent:<name>`), the `travel-vlog-editor` skill, and four commands:

| Command | What it does |
|---|---|
| `/vlog-editor-agent:init-config` | Asks for your folders and settings and writes `vlog.config.yaml` |
| `/vlog-editor-agent:new-episode 6` | Folders, Resolve project, used-clip copies, GPU proxies, footage log and transcript |
| `/vlog-editor-agent:edit-episode 6` | Runs the whole flow as the Director (also: `... 6 apply my feedback list`) |
| `/vlog-editor-agent:tools-check` | Health-checks Whisper, ComfyUI, thumbmaker, graphics, ffmpeg and the GPU |

To make the Director the main agent of a session: `claude --agent vlog-editor-agent:director`.

### Standalone app

```bash
git clone https://github.com/rishal-dev-labs/vlog-editor-agent
cd vlog-editor-agent
python -m venv .venv
.venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
pip install -e app
vlog-agent edit 6 --project "<PROJECT_DIR>"
```

Details: [app/README.md](app/README.md).

### Claude.ai or the Claude desktop app

1. Download `travel-vlog-editor.zip` from the [latest release](https://github.com/rishal-dev-labs/vlog-editor-agent/releases/latest).
2. In the Claude app, open **Settings → Capabilities → Skills** and upload the zip.
3. Ask: *"Edit episode 6 of my series with the travel-vlog-editor skill."* The Director runs the specialist roles itself, or as sub-agents where the app offers them.

### GitHub Copilot, Codex, Cursor and others

Clone the repo (or add it to your workspace). Copilot picks up `.github/copilot-instructions.md` and the **`vlog-director`** custom agent; Codex, Cursor and Gemini CLI read [`AGENTS.md`](AGENTS.md). Each role's instructions are in `agents/<role>.md`.

### Local tools

```bat
:: Windows
copy the tools\ folder to where you keep your tools, then:
install.bat            :: shared venv, fonts, face model, Whisper
install.bat comfyui    :: also ComfyUI and image models
```

```bash
# macOS / Linux
./tools/install.sh
./tools/install.sh comfyui
```

See [section 8](#8-local-tools).

---

## 6. Configure

Everything personal lives in one file in your project folder, `vlog.config.yaml`. It is git-ignored, so your paths never end up in a repo. Run `/vlog-editor-agent:init-config`, or copy the [template](skills/travel-vlog-editor/assets/vlog.config.example.yaml) and replace every `<PLACEHOLDER>`. **The agents refuse to start while any placeholder is left.**

| Key | Placeholder | What it is |
|---|---|---|
| `creator.name`, `co_creators` | `<CREATOR_NAME>`, `<CO_CREATOR_NAME>` | People on screen |
| `series.*` | `<SERIES_NAME>`, `<SERIES_THEME_TRACK>`, `<SERIES_LOOK>` | Series identity, motifs, signature sounds |
| `languages`, `transcription` | `<LANGUAGE_1>`, `<WHISPER_LANGUAGE>`, `<WHISPER_PROMPT>` | Spoken and subtitle languages; names and places Whisper should spell right |
| `footage.*` | `<RAW_FOOTAGE_DIR>`, `<DRONE_FOOTAGE_DIR>` | Raw footage per source (`{N}` = episode) |
| `episode_dir` | `<PROJECTS_DIR>` | Fast working copy per episode (`raw/`, `assets/`), deleted after publishing |
| `working_dir`, `export_dir`, `archive_dir`, `proxy_dir` | `<WORKING_DIR>` ... | Agent outputs, renders, project backups, proxies and cache |
| `lut_dir`, `sfx_library`, `music_dirs` | `<LUT_DIR>`, `<SFX_LIBRARY_DIR>`, `<MUSIC_DIR>` | Your LUTs, sound library and music |
| `tools.dir` | `<TOOLS_DIR>` | Where you installed `tools/` |
| `edit.*` | | Length, max dialogue speed (1.05x), memes on/off, versioned export name |
| `voice_over.*` | `<VOICE_TOOL>`, `<VOICE_NAME>`, `<VO_RECORDINGS_DIR>` | Optional AI narration (licensed voices only) and where your own recordings land |
| `hardware.low_power_gpu` | | Turns on laptop performance rules |
| `learning.log_file` | `<WORKING_DIR>` | Where lessons are logged |
| `agent.mode` | | Default working mode: solo, crew or studio |
| `agent.*` (rest) | | Standalone app: backend, model, MCP config, spend cap |

A filled-in example for a travel series: [examples/iceland](examples/iceland).

---

## 7. Use it

### A typical episode

```text
You:   /vlog-editor-agent:new-episode 6
Agent: Tools OK (Whisper large-v3 on GPU, ffmpeg nvenc). 41 clips logged, 38 transcribed (3 reused).
       Best moments: ... What is the emotional centre of this day?
You:   The moment we finally saw the glacier after the storm.
You:   /vlog-editor-agent:edit-episode 6
Agent: Beat sheet (7 beats, 8:20) with music, sound, meme and thumbnail plan. 4 lines may not fit: ...
       STOP: approve the beat sheet?
You:   Yes, but keep the breakfast scene.
Agent: ... rough cut built. Retention review: 6 fixes.
       Change list: 1) 2:14 cut repeated "chalo chalo" ... 2) 5:03 ... Go / no per item?
You:   1 go, 2 no, rest fine.
Agent: QA passed. Render 4K H.265 ~38 min, 21 GB free on the export drive. STOP: render?
```

### Good things to ask

- "Transcribe the new clips for episode 6 and list the funniest moments."
- "Here is my feedback list for Part 1: ..." (the Director turns it into a change list)
- "Make three thumbnail concepts for episode 5 from the raw footage."
- "Check the cut for duplicate dialogue and mid-sentence cuts."
- "Build the info card: AREA OF NOTHING / No houses. No trees. Just the road."
- "Wrap up episode 4: relink, archive the project and clean the working copy."

### Marker colours in Resolve

| Colour | Meaning |
|---|---|
| Cyan | Done (what was changed) |
| Yellow | Needs your decision |
| Red | Needs manual GUI work (Magic Mask points, keyframes) |
| Purple | Meme slot |
| Blue | Voice-over slot |
| Green | Music notes |

---

## 8. Local tools

```mermaid
flowchart LR
    RAW[(Raw clips)] --> FF[ffmpeg<br/>audio, frames, GPU proxies]
    FF --> WH[Whisper large-v3<br/>tx.py]
    WH --> TR[(transcript.json<br/>words + speech map)]
    TR --> AG[Agents: story, cuts,<br/>gaps for SFX and VO]
    FF --> FR[(Frames)]
    FR --> CO[ComfyUI<br/>BiRefNet, IC-Light,<br/>CodeFormer, ESRGAN]
    CO --> TM[thumbmaker.py]
    FR --> TM
    TM --> TH[(1280x720 thumbnail<br/>+ phone-size test)]
    GR[graphics/<br/>info_card, story_window] --> PR[(4K ProRes 4444<br/>alpha clips)]
    PR --> RS[Resolve timeline]
```

| Tool | Command |
|---|---|
| Transcribe | `whisper/env/Scripts/python whisper/tx.py out.json --lang hi --prompt "names, places" clip.mp4 [clip2.mp4@0-90] [--en]` |
| Thumbnail | `venv/Scripts/python thumbnails/thumbmaker.py job.json` ([example](tools/thumbnails/example_job.json)) |
| Pro relight / cut-out | start ComfyUI, then `venv/Scripts/python thumbnails/comfy_person.py persons.json` |
| Info card | `venv/Scripts/python graphics/info_card.py --label "Fun fact" --text "..." --out card.mov` |
| Story window | `venv/Scripts/python graphics/story_window.py --out <folder>` |
| Health check | `python healthcheck.py [whisper thumbnails graphics comfyui ffmpeg gpu]` |

(`bin/` instead of `Scripts/` on macOS and Linux.) Full guide: [tools/README.md](tools/README.md). The agents' rules for these tools are in [references/local-tools.md](skills/travel-vlog-editor/references/local-tools.md): reuse existing transcripts, one heavy GPU job at a time, hidden windows on Windows, and rebuild every venv after a Python upgrade.

---

## 9. Local LLM as the brain

The agents can think with a local model instead of Claude, because Ollama (0.14+) and LM Studio (0.4.1+) serve the Anthropic Messages API.

```bash
ollama pull qwen3-coder
vlog-agent edit 6 --project . --backend ollama --model qwen3-coder
```

```mermaid
flowchart LR
    A[Claude Code or vlog-agent] -->|ANTHROPIC_BASE_URL| B{backend}
    B -->|claude| C[Claude API]
    B -->|ollama :11434| D[Ollama]
    B -->|lmstudio :1234| E[LM Studio]
    B -->|custom| F[Any Anthropic-compatible server]
```

Be realistic: story judgement and tool calling across 23 agents are much stronger on Claude, and a capable local model needs roughly 16-24 GB of video memory, which a laptop GPU shared with Resolve doesn't have. The recommended setup is **Claude as the brain, media tools local**. Full guide, Claude Code settings and troubleshooting: [docs/local-llm.md](docs/local-llm.md).

---

## 10. What the agents produce

Everything goes to `<WORKING_DIR>/ep{N}_agents/<role>/`:

| Output | From |
|---|---|
| `pipeline/status.md`, `timeline_<date>.json` | Pipeline engineer |
| `footage-logger/clip_log.csv`, `transcript.json`, `moments.md` | Footage logger |
| `drone/drone_best.md` | Drone specialist |
| `story/story_brief.md`, `beat_sheet.md`, `story_review.md`, `approval_list.md` | Story writer |
| `dialogue/bite_list.md`, `join_table.md`, `vo_script.md` | Dialogue and script writer |
| `graphics/spotting.md` and 4K overlays | Motion graphics designer |
| `tools/health.md` | Tools keeper |
| `fact-check/claims.md` | Fact checker |
| `score/spotting_sheet.md`, `beat_grid.json`, `cue_sheet.csv` | Score composer |
| `music/credits.md`, `sound/credits.md`, `sound/loudness_report.md` | Music supervisor, Sound designer |
| `memes/joke_list.md`, `vfx/effects_plan.md`, `ai/generated_items.md` | Comedy, VFX, AI generator |
| `retention/review.md`, `qa/report.md` | Reviewers |
| `<EXPORT_NAME>_<lang>.srt`, Shorts, thumbnails, `publish/package.md` | Delivery agents |

**Beat sheet format**: story brief and first-minute times at the top; per beat: scene, join and link type, loops and rewards, emotional job, intensity 1-10, start/end, shots and b-roll, cut rhythm and J/L-cuts, audio plan (dialogue, ambience, music layers, hit points, silences, ducking, SFX with file and source), on-screen text, memes, effects with the reason for each, items needing approval.

---

## 11. The rules it always follows

The full list is in [SKILL.md](skills/travel-vlog-editor/SKILL.md#1-hard-rules-every-agent-every-episode). The most important:

- **Never cuts mid-sentence or mid-word.** Cuts only in silences longer than 0.6 s.
- **Never removes anything silently.** Lines, scenes, music, text, effects: all go on a numbered change list first, and only "go" items are applied.
- **Two hard stops**: the beat sheet, and every render (including test renders).
- **Dialogue first**: at most 1.05x speed, always on top of the mix, no SFX or laugh over a word, duplicate dialogue removed.
- **Honest content**: every fact verified with a source; places and distances match where you really were; no real person's likeness generated; no commercial songs.
- **Safe with your files**: backups before big changes, ripple edits from the end backwards, versioned exports never overwritten, no deletions without your OK.
- **Proof, not promises**: every rule that applies is ticked with a time, frame or measurement before you see anything.
- **Respects the first minute**: subject on screen within 10 s, answer started by 1:30.
- **Checks the real thing**: verifies on full-quality media and in the exported file, not just proxies; diffs the timeline before every session and render so your own manual edits are never undone.

---

## 12. Repository layout

```text
.
├── .claude-plugin/
│   ├── plugin.json            # Claude Code plugin manifest (+ icon.png)
│   └── marketplace.json       # lets you /plugin marketplace add this repo
├── agents/                    # director + 22 specialist subagents (generated)
├── commands/                  # /edit-episode, /new-episode, /tools-check, /init-config
├── skills/travel-vlog-editor/
│   ├── SKILL.md               # the Director: setup, hard rules, flow, story principles
│   ├── assets/vlog.config.example.yaml
│   └── references/            # loaded only when a role needs them
│       ├── agents.md               role descriptions
│       ├── story-method.md         story brief, structure, loops, story review
│       ├── dialogue-and-joins.md   bite list, radio cut, scene joins, script
│       ├── hook-and-sequences.md   hook trailer and sequence library
│       ├── motion-graphics.md      titles, cards, captions, maps
│       ├── shorts-and-reels.md     vertical stories
│       ├── quality-gates.md        proof, QA, regression, privacy, render gate
│       ├── learning-loop.md        how lessons become rules
│       ├── working-modes.md        Solo, Crew, Studio and token budget
│       ├── editing-lessons.md      craft rules learned from real feedback
│       ├── score-and-sound.md      score, sound design, voice-over
│       ├── color-and-delivery.md   grading, 4K, pre-render checklist
│       ├── effects-toolkit.md      effects and how to build them in Resolve
│       ├── resolve-automation.md   episode setup, proxies, scripting notes
│       ├── local-tools.md          Whisper, ComfyUI, thumbmaker, Tools keeper
│       └── thumbnails.md           thumbnail theory and checklist
├── tools/                     # local tools kit + installers + healthcheck
│   ├── whisper/  thumbnails/  comfyui/  graphics/
│   └── install.bat  install.sh  healthcheck.py  TOOLS.md.template
├── app/                       # standalone vlog-agent app (Claude Agent SDK)
├── docs/local-llm.md          # running on Ollama / LM Studio
├── examples/iceland/          # worked example for a road-trip series
├── .github/                   # Copilot instructions, vlog-director agent, CI
├── scripts/                   # build_agents.py, validate_skills.py, package_skills.sh
└── AGENTS.md  CHANGELOG.md  CONTRIBUTING.md  LICENSE
```

---

## 13. Customising

- **Your style**: put your look, theme track, motifs and signature sounds in `vlog.config.yaml`. Add your own lessons to `references/editing-lessons.md`.
- **A role**: edit its entry in `scripts/build_agents.py` (job, tools, model, references), then run `python3 scripts/build_agents.py`.
- **A new tool**: add a subfolder in `tools/`, a check in `healthcheck.py`, a line in `TOOLS.md.template` and in `references/local-tools.md`.
- **Another kind of series** (daily vlogs, food, reviews): copy `examples/iceland` to `examples/<your-series>` and adapt the story patterns.
- **Models per role**: `model:` in the role table (`inherit`, `sonnet`, `opus`, `haiku`, or a full model ID).

---

## 14. Privacy and safety

- No personal data in this repo: names, paths, voices and channels are placeholders. `scripts/validate_skills.py` blocks absolute paths, home folders and known personal names in every file, and CI runs it on every push.
- Your `vlog.config.yaml`, tool environments, models, transcripts and logs are git-ignored.
- Footage, transcripts and thumbnails are processed by local tools on your computer. With the Claude backend, the text the agents read (transcripts, plans, file lists) is sent to Claude; with a local LLM nothing leaves your machine.
- The agents ask before deleting, downloading, rendering, generating paid content or uploading anything.
- Use only voices, music and images you own or are licensed to use. Check the licences of the local models before commercial use (see [tools/README.md](tools/README.md)).

---

## 15. FAQ and troubleshooting

**The agents say placeholders remain.** Run `/vlog-editor-agent:init-config` or fill in `vlog.config.yaml`; the error lists every key.

**Transcription is very slow.** Run `tools-check`: if `whisper` shows `cuda 0`, the GPU libraries are missing; re-run `tools/whisper/install.bat`. Close Resolve's Color page while transcribing, and leave `--en` off unless you need English.

**Whisper broke after a Python update.** Expected: venvs are tied to their Python. Re-run the install scripts; the Tools keeper does this for you and tells you.

**Resolve froze.** The agents stop sending commands and wait. Restart Resolve, reload the project (not "Untitled Project"), then continue. Keep NR, Halation and face refinement off on the edit timeline on a laptop GPU.

**Wrong footage shows up in the timeline.** A proxy is linked to the wrong clip. Ask the Pipeline engineer to verify proxy names; it relinks them.

**A title disappeared.** Text-behind-subject titles depend on a Magic Mask, which can be lost after a restart. The VFX artist checks them after restarts and before every render; re-click the mask points in the Color page (red marker).

**The picture jumps in brightness or colour.** Pieces of one continuous take were probably balanced separately. Give them one shared base grade, then match the scene to its hero shot.

**Skin looks orange or green.** Lower the look on face shots, then correct the first node by hand and check the skin line on the vectorscope. Don't add a second look on top.

**The music drowns the voice.** Ask the Sound designer to render voice and music separately and measure each line, then lower the music under the words.

**The agent said it was done, but it wasn't.** Ask for the compliance checklist. Every line needs a time, a frame or a measurement from the exported file ([quality gates](skills/travel-vlog-editor/references/quality-gates.md)).

**It uses too many tokens.** Say "Solo mode" for small changes and keep Studio mode for a new episode ([working modes](skills/travel-vlog-editor/references/working-modes.md)).

**It repeats a mistake.** Check that the lesson was logged and that you approved the rule ([learning loop](skills/travel-vlog-editor/references/learning-loop.md)).

**I changed something in Resolve myself. Is that a problem?** No. The next timeline comparison finds it, tells you what changed, and asks before touching that part.

**Is everything automatic?** No, and it isn't meant to be. Scripts handle the repeatable work. Creative grading, masks, keyframes and final judgement are done in Resolve itself, by you or by screen control with your permission.

**Can it upload to YouTube?** It prepares everything (titles, description, chapters, subtitles, thumbnails) and an upload checklist. It never publishes without your explicit go.

**Does it work without DaVinci Resolve Studio?** Partly. Planning, transcripts, beat sheets, music plans, graphics, thumbnails, subtitles and packaging don't need Resolve at all. You can also cut, grade and mix by hand in Resolve from the agents' plans. Studio is needed for external scripting (the automated timeline work) and for some effects used here, such as Magic Mask, Super Scale and noise reduction.

---

## 16. Contributing and licence

Pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and the checks in [AGENTS.md](AGENTS.md). Changes are listed in [CHANGELOG.md](CHANGELOG.md).

MIT licence: see [LICENSE](LICENSE). Local models and fonts used by `tools/` have their own licences.
