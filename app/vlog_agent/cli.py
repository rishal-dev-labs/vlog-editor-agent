"""vlog-agent: run the vlog post-production Director and its specialist team from a terminal.

  vlog-agent edit 6 --project "<PROJECT_DIR>"               # Claude
  vlog-agent edit 6 --project . --backend ollama --model qwen3-coder
  vlog-agent tools-check --project .
  vlog-agent edit 6 --project . --dry-run                    # show the setup, start nothing
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import pathlib
import subprocess
import sys

from . import __version__, config
from .backends import Backend

REPO_MARKERS = ("agents", "skills/travel-vlog-editor/SKILL.md", ".claude-plugin/plugin.json")
AUTO_ALLOW = ["Read", "Glob", "Grep", "Agent", "Task", "Skill", "WebSearch", "WebFetch", "TodoWrite"]

DIRECTOR_APPEND = """
You are the Director of the vlog post-production team (plugin vlog-editor-agent). Load the travel-vlog-editor
skill and follow it exactly: section 0 first, then the flow in section 2 with the plugin's specialist subagents.
You talk to the creator through this terminal: ask questions in plain text and wait for the reply. Stop for
approval at the beat sheet and before every render; every timeline change goes through a numbered change
approval list. The project config is vlog.config.yaml in the working directory.
"""


def plugin_root(arg: str | None) -> pathlib.Path:
    cands = [arg, os.environ.get("VLOG_AGENT_HOME"), pathlib.Path(__file__).resolve().parents[2]]
    for c in cands:
        if c and all((pathlib.Path(c) / m).exists() for m in REPO_MARKERS):
            return pathlib.Path(c).resolve()
    raise SystemExit("Can't find the vlog-editor-agent repo (agents/, skills/). Pass --plugin-dir or set VLOG_AGENT_HOME.")


def summarise(tool: str, data: dict) -> str:
    for k in ("command", "file_path", "path", "pattern", "url", "description", "prompt"):
        if k in data:
            v = str(data[k]).replace("\n", " ")
            return f"{k}: {v[:240]}"
    return json.dumps(data)[:240]


def make_permission_handler(always: set[str]):
    from claude_agent_sdk.types import PermissionResultAllow, PermissionResultDeny

    async def ask(tool_name, input_data, context):
        if tool_name in always:
            return PermissionResultAllow(updated_input=input_data)
        print(f"\n  ? allow {tool_name}  ({summarise(tool_name, input_data)})")
        ans = (await asyncio.to_thread(input, "    [y]es / [n]o / [a]lways for this tool > ")).strip().lower()
        if ans.startswith("a"):
            always.add(tool_name)
            return PermissionResultAllow(updated_input=input_data)
        if ans.startswith("y"):
            return PermissionResultAllow(updated_input=input_data)
        reason = (await asyncio.to_thread(input, "    why not (sent to the agent, optional) > ")).strip()
        return PermissionResultDeny(message=reason or "The creator declined this action.")

    return ask


def build_options(args, cfg: dict, root: pathlib.Path):
    from claude_agent_sdk import ClaudeAgentOptions

    agent_cfg = cfg.get("agent") or {}
    backend = Backend(
        name=args.backend or agent_cfg.get("backend", "claude"),
        model=args.model or agent_cfg.get("model"),
        base_url=args.base_url or agent_cfg.get("base_url"),
    )
    mcp = args.mcp_config or agent_cfg.get("mcp_config")
    budget = args.budget if args.budget is not None else agent_cfg.get("max_budget_usd")
    opts = ClaudeAgentOptions(
        cwd=str(args.project),
        plugins=[{"type": "local", "path": str(root)}],
        system_prompt={"type": "preset", "preset": "claude_code", "append": DIRECTOR_APPEND},
        setting_sources=["project"],
        allowed_tools=list(AUTO_ALLOW),
        disallowed_tools=["AskUserQuestion"],
        add_dirs=[d for d in config.folders(cfg) if pathlib.Path(d).exists()],
        env=backend.env(),
        model=None if backend.name == "claude" and not args.model else (args.model or backend.model),
        max_budget_usd=budget,
        mcp_servers=mcp or {},
    )
    return opts, backend


async def chat(opts, first_prompt: str):
    from claude_agent_sdk import AssistantMessage, ClaudeSDKClient, ResultMessage, TextBlock, ToolUseBlock

    async with ClaudeSDKClient(options=opts) as client:
        prompt = first_prompt
        while True:
            await client.query(prompt)
            async for msg in client.receive_response():
                if isinstance(msg, AssistantMessage):
                    inner = getattr(msg, "parent_tool_use_id", None)
                    for b in msg.content:
                        if isinstance(b, TextBlock) and not inner:
                            print(b.text)
                        elif isinstance(b, ToolUseBlock):
                            if b.name in ("Agent", "Task"):
                                print(f"  -> agent {b.input.get('subagent_type', '?')}: {b.input.get('description', '')}")
                            elif not inner:
                                print(f"  . {b.name} {summarise(b.name, b.input)[:120]}")
                elif isinstance(msg, ResultMessage):
                    cost = f"  (${msg.total_cost_usd:.2f})" if msg.total_cost_usd else ""
                    print(f"\n[turn done{cost}]")
            try:
                prompt = (await asyncio.to_thread(input, "\nyou> ")).strip()
            except EOFError:
                return
            if prompt.lower() in ("exit", "quit", "/exit"):
                return
            if not prompt:
                prompt = "continue"


def cmd_tools_check(args, cfg, root):
    tools_dir = (cfg.get("tools") or {}).get("dir") or str(root / "tools")
    hc = pathlib.Path(tools_dir) / "healthcheck.py"
    if not hc.exists():
        hc = root / "tools" / "healthcheck.py"
    return subprocess.call([sys.executable, str(hc), "--tools-dir", tools_dir] + args.tools)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="vlog-agent", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", action="version", version=__version__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("edit", help="start or continue an episode as the Director")
    e.add_argument("episode")
    e.add_argument("task", nargs="*", help='optional instruction, e.g. "apply my feedback list"')
    t = sub.add_parser("tools-check", help="health-check the local tools")
    t.add_argument("tools", nargs="*")
    for p in (e, t):
        p.add_argument("--project", type=pathlib.Path, default=pathlib.Path.cwd(), help="folder with vlog.config.yaml")
        p.add_argument("--plugin-dir", help="path of the vlog-editor-agent repo")
    e.add_argument("--backend", choices=["claude", "ollama", "lmstudio", "custom"])
    e.add_argument("--model", help="model name (required for local backends)")
    e.add_argument("--base-url", help="Anthropic-compatible endpoint for --backend custom")
    e.add_argument("--mcp-config", help="path to an .mcp.json with your Resolve / voice MCP servers")
    e.add_argument("--budget", type=float, help="stop when the run's estimated spend reaches this many USD")
    e.add_argument("--dry-run", action="store_true", help="print the setup and exit")
    args = ap.parse_args(argv)

    args.project = args.project.resolve()
    root = plugin_root(args.plugin_dir)
    try:
        cfg = config.load(args.project)
    except config.ConfigError as err:
        print(err, file=sys.stderr)
        return 2

    if args.cmd == "tools-check":
        return cmd_tools_check(args, cfg, root)

    opts, backend = build_options(args, cfg, root)
    first = f"/vlog-editor-agent:edit-episode {args.episode} {' '.join(args.task)}".strip()
    if args.dry_run:
        print(json.dumps({
            "plugin": str(root), "project": str(args.project), "backend": backend.describe(),
            "first_prompt": first, "add_dirs": opts.add_dirs, "env": {k: v for k, v in opts.env.items() if "TOKEN" not in k},
            "auto_allowed_tools": opts.allowed_tools, "mcp": opts.mcp_servers, "budget_usd": opts.max_budget_usd,
        }, indent=1))
        return 0
    opts.can_use_tool = make_permission_handler(set())
    print(f"vlog-agent {__version__}: episode {args.episode}, {backend.describe()}. Type 'exit' to stop.\n")
    asyncio.run(chat(opts, first))
    return 0
