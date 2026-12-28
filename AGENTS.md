# AGENTS.md

Instructions for AI coding agents (GitHub Copilot, Codex, Cursor, Gemini CLI and others) that use or change this repository.

## Using the agent team
- The Director's instructions are `skills/travel-vlog-editor/SKILL.md`. Read it first, then only the `references/*.md` the current step needs.
- Each specialist role is described in `agents/<role>.md` (frontmatter + instructions). If your tool can start sub-agents, start one per role with that file; otherwise do the role as a separate pass.
- The project must have a `vlog.config.yaml` (template: `skills/travel-vlog-editor/assets/vlog.config.example.yaml`). If it is missing or has `<PLACEHOLDER>` values, ask the user; never guess paths or names.
- Follow the Hard rules: never cut mid-sentence; beat sheet approval before building; a numbered change approval list before any timeline change; approval before every render; every rule ticked with proof before work is shown (`references/quality-gates.md`); never delete user files without permission.
- Pick a working mode: Solo, Crew (default) or Studio (`references/working-modes.md`). Log every lesson and propose it as a rule (`references/learning-loop.md`).
- Transcription, thumbnails, AI images and graphics run with the local tools in `tools.dir` (`references/local-tools.md`); run `tools/healthcheck.py` first.

## Changing this repo
- Roles live in `scripts/build_agents.py`. Edit them there, then run `python3 scripts/build_agents.py` to regenerate `agents/`. CI fails if `agents/` is out of date.
- Keep `SKILL.md` under 500 lines; put detail in `references/`.
- No personal data anywhere: names, drive letters, home folders, voice names, channel details and project paths must be `<PLACEHOLDERS>`. `scripts/validate_skills.py` checks this.
- Before a PR: `python3 scripts/build_agents.py --check`, `python3 scripts/validate_skills.py`, `python -m pytest app/tests`, and `claude plugin validate .` if Claude Code is installed.
