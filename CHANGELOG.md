# Changelog

All notable changes to this project are documented here. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow [SemVer](https://semver.org/).

## [3.0.0] - 2026-12-28
Everything learned from editing more episodes with the team since v2.0.

### Added
- **Quality gates** (`references/quality-gates.md`): skill compliance gate with proof per rule, master checklist, eyes-before-render, regression check against the last approved version, privacy pass, final render gate.
- **Learning loop** (`references/learning-loop.md`): every mistake, correction and approved idea is logged and proposed as a rule.
- **Working modes** (`references/working-modes.md`): Solo, Crew and Studio, with a token budget and rules for unattended work and shared Resolve sessions.
- **Story method** (`references/story-method.md`): story brief, core four, first-minute gate, loop chain, reward map, but/therefore joins, removal test.
- **New roles**: Dialogue and script writer, Motion graphics designer, and Tools keeper (was a duty of the Pipeline engineer). The team is now a Director and 22 specialists.
- References: `dialogue-and-joins.md`, `hook-and-sequences.md`, `motion-graphics.md`, `shorts-and-reels.md`.
- Flow: sound-first script check, fine cut and picture lock, session review.
- Config: `learning.log_file` and `agent.mode`.

### Changed
- Default episode length is 6-9 minutes (was 12-15).
- The episode opens on its best real moment; the previous-episode recap is optional and at most 5 s.
- `shorts-editor` is now the Shorts and reels director: each Short is its own small story, 10-25 s by default.
- Resolve work is described as it really happens: by script, by screen control and by hand, with hand grades protected from later scripts.
- FAQ and troubleshooting rewritten for v3.0.
- Colour rules: balance, match, look, then small fixes; one base grade per continuous take; per-clip input colour space.
- Links point to `rishal-dev-labs/vlog-editor-agent`. The privacy check allows that organisation name and nothing else.

### Upgrading from 2.0
Existing `vlog.config.yaml` files keep working. Add `learning.log_file` and `agent.mode` if you want them, and set `edit.episode_length_minutes` to keep longer episodes.

## [2.0.0] - 2026-12-09
Renamed to **vlog-editor-agent** and moved to `devrishal-organisation/vlog-editor-agent`.

### Added
- Claude Code plugin with a `director` agent, 19 specialist subagents (`agents/`), commands (`/edit-episode`, `/new-episode`, `/tools-check`, `/init-config`) and a plugin icon. Roles are generated from one table (`scripts/build_agents.py`).
- Standalone terminal app (`app/`, `vlog-agent`) on the Claude Agent SDK, with terminal approvals, MCP config, spend cap and a dry run.
- Local LLM backends (Ollama 0.14+, LM Studio 0.4.1+, any Anthropic-compatible endpoint) with `docs/local-llm.md`.
- Local tools kit (`tools/`): faster-whisper transcription, thumbnail maker, ComfyUI install and model download, 4K info cards and story window, `healthcheck.py`, Windows and macOS/Linux installers, `TOOLS.md` template.
- New roles: Thumbnail designer; Tools keeper duties for the Pipeline engineer.
- New references: `editing-lessons.md`, `thumbnails.md`, `local-tools.md`.
- Hard rules: change approval list, timeline dumps and diffs, ripple from the end, removal-by-timestamp procedure, duplicate-dialogue scan, verify in the export, versioned exports.
- Pipeline: episode setup and wrap-up, GPU proxies, USB drop-out handling, many Resolve scripting notes.
- GitHub Copilot `vlog-director` custom agent.

### Changed
- `vlog.config.yaml`: new `episode_dir`, `archive_dir`, `tools`, `transcription`, `voice_over.recordings_dir` and `agent` sections; versioned `export_name`.
- README rewritten with diagrams.

## [1.0.0] - 2026-12-01
### Added
- `travel-vlog-editor` skill: 19-role agent team, story principles, hard rules, beat sheet format.
- References: agent roles, score and sound design, colour and delivery, effects toolkit, Resolve automation.
- `vlog.config.example.yaml` with placeholders for all personal paths and names.
- Iceland road-trip worked example.
- Claude Code plugin marketplace, Claude.ai skill zip release, AGENTS.md and GitHub Copilot support.
