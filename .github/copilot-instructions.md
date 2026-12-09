# Copilot instructions

This repository is a vlog post-production agent team for DaVinci Resolve: a Director (`skills/travel-vlog-editor/SKILL.md`), specialist roles (`agents/*.md`), local media tools (`tools/`) and a standalone app (`app/`). Follow [AGENTS.md](../AGENTS.md).

When asked to edit, score, grade, review or package a vlog episode, use the `vlog-director` custom agent, or load `skills/travel-vlog-editor/SKILL.md` and follow it. Require a filled-in `vlog.config.yaml` before starting.

When changing this repo: edit roles in `scripts/build_agents.py` (not `agents/*.md` directly), run `python3 scripts/build_agents.py` and `python3 scripts/validate_skills.py`, and keep every personal value a `<PLACEHOLDER>`.
