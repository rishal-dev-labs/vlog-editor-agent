"""Model backends. Claude (default) or a local LLM behind an Anthropic-compatible endpoint.

Ollama (0.14+) and LM Studio (0.4.1+) both serve the Anthropic Messages API, so Claude Code (and this
SDK app, which runs Claude Code underneath) can use them by changing the base URL. Every model alias
the agents use (opus, sonnet, haiku, inherit) is mapped to the one local model you choose.
"""
from __future__ import annotations

from dataclasses import dataclass

DEFAULT_URLS = {
    "ollama": "http://localhost:11434",
    "lmstudio": "http://localhost:1234",
}


@dataclass
class Backend:
    name: str = "claude"
    model: str | None = None
    base_url: str | None = None
    token: str | None = None

    def env(self) -> dict[str, str]:
        if self.name == "claude":
            return {}
        if not self.model:
            raise SystemExit(f"--model is required with the {self.name} backend (e.g. qwen3-coder, gpt-oss:20b).")
        url = self.base_url or DEFAULT_URLS.get(self.name)
        if not url:
            raise SystemExit("--base-url is required with the custom backend.")
        return {
            "ANTHROPIC_BASE_URL": url,
            "ANTHROPIC_AUTH_TOKEN": self.token or self.name,  # local servers accept any non-empty token
            "ANTHROPIC_API_KEY": "",                           # make sure no cloud key is used by mistake
            "ANTHROPIC_MODEL": self.model,
            "ANTHROPIC_DEFAULT_OPUS_MODEL": self.model,
            "ANTHROPIC_DEFAULT_SONNET_MODEL": self.model,
            "ANTHROPIC_DEFAULT_HAIKU_MODEL": self.model,
            "CLAUDE_CODE_SUBAGENT_MODEL": self.model,
            # Local models run one request at a time on a small GPU: keep the team small.
            "CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS": "1",
            "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
        }

    def describe(self) -> str:
        if self.name == "claude":
            return "Claude (Anthropic API key or your Claude login)"
        return f"{self.name} at {self.base_url or DEFAULT_URLS.get(self.name)} with model {self.model}"
