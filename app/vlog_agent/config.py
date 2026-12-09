"""Load vlog.config.yaml and refuse to start while <PLACEHOLDER> values remain."""
from __future__ import annotations

import pathlib
import re

import yaml

PLACEHOLDER = re.compile(r"<[A-Z][A-Z0-9_]*>")


class ConfigError(Exception):
    pass


def find_placeholders(node, path="") -> list[str]:
    found = []
    if isinstance(node, dict):
        for k, v in node.items():
            found += find_placeholders(v, f"{path}.{k}" if path else str(k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            found += find_placeholders(v, f"{path}[{i}]")
    elif isinstance(node, str) and PLACEHOLDER.search(node):
        found.append(f"{path}: {node}")
    return found


def load(project: pathlib.Path) -> dict:
    p = project / "vlog.config.yaml"
    if not p.exists():
        raise ConfigError(
            f"No vlog.config.yaml in {project}. Copy skills/travel-vlog-editor/assets/vlog.config.example.yaml "
            "there and fill it in, or run Claude Code with /vlog-editor-agent:init-config."
        )
    cfg = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    left = find_placeholders(cfg)
    if left:
        raise ConfigError("vlog.config.yaml still has placeholders:\n  " + "\n  ".join(left))
    return cfg


def folders(cfg: dict) -> list[str]:
    """Folders the agent may need to read or write (added with add_dirs)."""
    out = []
    for key in ("working_dir", "export_dir", "archive_dir", "proxy_dir", "lut_dir", "sfx_library"):
        if isinstance(cfg.get(key), str):
            out.append(cfg[key])
    out += [d for d in cfg.get("music_dirs", []) or [] if isinstance(d, str)]
    tools = (cfg.get("tools") or {}).get("dir")
    if tools:
        out.append(tools)
    for v in (cfg.get("footage") or {}).values():
        if isinstance(v, str) and "{N}" in v:
            out.append(v.split("{N}")[0].rstrip("/\\").rsplit("/", 1)[0])
        elif isinstance(v, str):
            out.append(v)
    ep = cfg.get("episode_dir")
    if isinstance(ep, str):
        out.append(ep.split("{N}")[0].rsplit("/", 1)[0] if "{N}" in ep else ep)
    return sorted({pathlib.Path(o).as_posix() for o in out if o})
