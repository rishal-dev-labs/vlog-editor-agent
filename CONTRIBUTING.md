# Contributing

Thanks for helping improve the vlog editor agent.

1. Fork the repo and create a branch.
2. Change what you need:
   - Director workflow and rules: `skills/travel-vlog-editor/SKILL.md` (under 500 lines) and `references/`.
   - Specialist roles: the `ROLES` table in `scripts/build_agents.py`, then run `python3 scripts/build_agents.py`.
   - Local tools: `tools/` (one subfolder per tool, a line in `TOOLS.md.template`, `references/local-tools.md` and `healthcheck.py`).
   - Standalone app: `app/` (add a test in `app/tests`).
3. Keep personal data out: `<PLACEHOLDERS>` for names, folders, drives, voices and channels.
4. Run the checks:
   ```bash
   python3 scripts/build_agents.py --check
   python3 scripts/validate_skills.py
   python -m pytest app/tests
   claude plugin validate .        # if you have Claude Code
   ```
5. Add a line to `CHANGELOG.md` and open a pull request saying what changed and why.

New worked examples go in `examples/<series-name>/` with a `README.md` and a placeholder `vlog.config.yaml`.
