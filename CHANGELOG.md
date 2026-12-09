# Changelog

All notable changes to this project are documented here. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow [SemVer](https://semver.org/).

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
