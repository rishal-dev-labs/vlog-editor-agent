# vlog-agent (standalone app)

A terminal app that runs the same Director and specialist agents as the Claude Code plugin, built on the [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview). Use it when you want the team without opening Claude Code, or to run it on a local model.

```bash
git clone https://github.com/devrishal-organisation/vlog-editor-agent
cd vlog-editor-agent
python -m venv .venv && .venv/Scripts/activate      # macOS/Linux: source .venv/bin/activate
pip install -e app

vlog-agent edit 6 --project "<PROJECT_DIR>"                       # Claude
vlog-agent edit 6 --project . --backend ollama --model qwen3-coder     # local model
vlog-agent edit 6 --project . "apply my feedback list"                 # with a task
vlog-agent tools-check --project .
vlog-agent edit 6 --project . --dry-run                                # show the setup only
```

- The app loads this repo as a plugin, so the agents, skill and commands are the same files Claude Code uses.
- It asks you in the terminal before any command, file write or MCP action (`y`, `n` or `a` = always for this tool). Reading, searching, web lookups and starting subagents are allowed without asking.
- Add your DaVinci Resolve and voice MCP servers with `--mcp-config path/to/.mcp.json` (or `agent.mcp_config` in `vlog.config.yaml`).
- `--budget 5` stops a Claude run at about $5 of estimated spend.
- Sign-in: an `ANTHROPIC_API_KEY`, or your existing Claude Code login.

Local models: see [../docs/local-llm.md](../docs/local-llm.md).
