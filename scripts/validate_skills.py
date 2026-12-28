#!/usr/bin/env python3
"""Validate skills, agents, plugin manifests and the repo's privacy rules.

Checks
- every skills/*/SKILL.md against the Agent Skills spec (frontmatter, name, length, links)
- every agents/*.md has name/description frontmatter and every role in references/agents.md has an agent file
- .claude-plugin/*.json parse and agree on the version
- no absolute paths, home folders or personal names anywhere (use <PLACEHOLDERS>)
"""
import json, re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
errors = []
fail = errors.append
TEXT = {".md", ".yaml", ".yml", ".json", ".py", ".bat", ".sh", ".txt", ".toml", ".template"}

def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    return m.group(1) if m else None

# Skills
for skill_md in sorted(ROOT.glob("skills/*/SKILL.md")):
    d = skill_md.parent; text = skill_md.read_text(encoding="utf-8"); fm = frontmatter(text)
    if fm is None: fail(f"{skill_md}: missing YAML frontmatter"); continue
    name = re.search(r"^name:\s*\"?([^\"\n]+)\"?\s*$", fm, re.M); desc = re.search(r"^description:\s*(.+)$", fm, re.M)
    if not name: fail(f"{skill_md}: missing name")
    elif name.group(1) != d.name: fail(f"{skill_md}: name '{name.group(1)}' must match folder '{d.name}'")
    elif not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name.group(1)) or len(name.group(1)) > 64:
        fail(f"{skill_md}: name must be lowercase-hyphenated, <= 64 chars")
    if not desc: fail(f"{skill_md}: missing description")
    elif len(desc.group(1)) > 1024: fail(f"{skill_md}: description > 1024 chars")
    if len(text.splitlines()) > 500: fail(f"{skill_md}: keep SKILL.md under 500 lines")
    for md in [skill_md] + sorted(d.glob("references/*.md")):
        for link in re.findall(r"\]\(([^)#]+)\)", md.read_text(encoding="utf-8")):
            if not link.startswith("http") and not (md.parent / link).exists():
                fail(f"{md.relative_to(ROOT)}: broken link {link}")

# Agents
agent_names = set()
for a in sorted(ROOT.glob("agents/*.md")):
    fm = frontmatter(a.read_text(encoding="utf-8"))
    if fm is None: fail(f"{a.relative_to(ROOT)}: missing frontmatter"); continue
    n = re.search(r"^name:\s*(\S+)", fm, re.M)
    if not n or n.group(1) != a.stem: fail(f"{a.relative_to(ROOT)}: name must equal file name")
    if not re.search(r"^description:\s*\S", fm, re.M): fail(f"{a.relative_to(ROOT)}: missing description")
    agent_names.add(a.stem)
roles = ROOT / "skills/travel-vlog-editor/references/agents.md"
if roles.exists() and agent_names:
    for n in re.findall(r"\(`([a-z-]+)`", roles.read_text(encoding="utf-8")):
        if n not in agent_names: fail(f"references/agents.md lists `{n}` but agents/{n}.md does not exist")

# Plugin manifests
versions = {}
for jf in ROOT.glob(".claude-plugin/*.json"):
    try: j = json.loads(jf.read_text(encoding="utf-8"))
    except Exception as e: fail(f"{jf.name}: invalid JSON ({e})"); continue
    versions[jf.name] = j.get("version") or j.get("metadata", {}).get("version")
skill_v = re.search(r'version:\s*"([^"]+)"', (ROOT / "skills/travel-vlog-editor/SKILL.md").read_text(encoding="utf-8"))
if skill_v: versions["SKILL.md"] = skill_v.group(1)
if len(set(versions.values())) > 1: fail(f"versions disagree: {versions}")

# Privacy: absolute paths, home folders, personal names
path_pat = re.compile(r"(?<![\w<{%$])([A-Za-z]:[\\/](?!/)|/Users/[^<\s]|/home/(?!runner)[^<\s]|/mnt/user-data)")
name_pat = re.compile(r"\b(rishal|devri|tanu|dvrishal|dhaaga)\b", re.I)
REPO_OWNER = "rishal-dev-labs"  # the public GitHub organisation in install links is not personal data
SKIP = {"validate_skills.py"}
for f in ROOT.rglob("*"):
    if not f.is_file() or ".git" in f.parts or f.name in SKIP or "venv" in f.parts or "env" in f.parts: continue
    if f.suffix not in TEXT: continue
    for i, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if path_pat.search(line): fail(f"{f.relative_to(ROOT)}:{i}: absolute path; use a <PLACEHOLDER> or a relative path")
        if name_pat.search(line.replace(REPO_OWNER, "")): fail(f"{f.relative_to(ROOT)}:{i}: personal name; use <CREATOR_NAME> / <CO_CREATOR_NAME>")

if errors:
    print("\n".join(errors)); sys.exit(1)
print(f"All checks passed ({len(agent_names)} agents, versions {sorted(set(versions.values()))}).")
