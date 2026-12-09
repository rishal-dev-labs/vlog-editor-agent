# Running the agent on a local LLM

The agent team normally thinks with Claude. You can swap the "brain" for a model on your own machine, because **Ollama (v0.14.0 and later)** and **LM Studio (0.4.1 and later)** both serve the Anthropic Messages API that Claude Code and the Claude Agent SDK speak. Nothing in the agents changes: only the address they send requests to.

```mermaid
flowchart LR
    U[You] --> A["Claude Code or vlog-agent app<br/>Director + specialist agents"]
    A -- "ANTHROPIC_BASE_URL" --> B{Backend}
    B -->|default| C[Claude API]
    B -->|localhost:11434| D[Ollama]
    B -->|localhost:1234| E[LM Studio]
    D --> M[(Local model<br/>e.g. qwen3-coder, gpt-oss:20b)]
    E --> M
    A --> T["Local tools<br/>Whisper, ComfyUI, ffmpeg"]
    A --> R[DaVinci Resolve MCP]
```

## Be realistic first

| | Claude | Local model |
|---|---|---|
| Story, beat sheet, judgement | Strong | Noticeably weaker; expect more back-and-forth |
| Tool calling across 20 agents | Reliable | Depends heavily on the model; small models lose track |
| Cost | Pay per use / plan | Free after hardware |
| Privacy | Prompts go to Anthropic | Everything stays on your machine |
| GPU | None needed locally | A capable model needs roughly 16-24 GB of VRAM (or fast unified memory) |

On a laptop GPU with about 6 GB (a typical gaming laptop), a local model that is good at agent work will not fit alongside DaVinci Resolve, Whisper or ComfyUI. Options:
- Keep Claude as the brain and the **media tools** local (the default setup in this repo).
- Run the local model on another, bigger machine on your network and point `base_url` at it.
- Use the local model only for light, text-only jobs (subtitles, packaging) and Claude for the rest, by running those jobs in a separate session.

Never run a local LLM on the same GPU while Resolve is rendering or Whisper/ComfyUI are working.

## Ollama

```bash
# 1. Install Ollama (0.14.0+) from https://ollama.com, then pull a model with good tool calling
ollama pull qwen3-coder          # or gpt-oss:20b; pick what fits your memory

# 2a. Claude Code with the plugin
#     Windows PowerShell:
$env:ANTHROPIC_AUTH_TOKEN="ollama"; $env:ANTHROPIC_BASE_URL="http://localhost:11434"; $env:ANTHROPIC_API_KEY=""
claude --model qwen3-coder
#     macOS/Linux:
ANTHROPIC_AUTH_TOKEN=ollama ANTHROPIC_BASE_URL=http://localhost:11434 ANTHROPIC_API_KEY="" claude --model qwen3-coder

# 2b. Or the standalone app (sets all of this for you)
vlog-agent edit 6 --project . --backend ollama --model qwen3-coder
```

The agents ask for model aliases (`inherit`, `sonnet`). The app maps every alias to your model with `ANTHROPIC_DEFAULT_OPUS_MODEL`, `ANTHROPIC_DEFAULT_SONNET_MODEL`, `ANTHROPIC_DEFAULT_HAIKU_MODEL` and `CLAUDE_CODE_SUBAGENT_MODEL`. In Claude Code, set those four yourself to the same model name. The app also limits the team to one subagent at a time (`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS=1`), because a local server usually answers one request at a time.

Give the model a large context window (the skill and agent prompts are long). In Ollama set `num_ctx` to 32k or more for your model (for example with a Modelfile), or the agent will forget its rules.

## LM Studio

1. Install LM Studio 0.4.1+ and load a model with tool-calling support.
2. Start the local server (Developer tab), default `http://localhost:1234`.
3. `vlog-agent edit 6 --project . --backend lmstudio --model <model id shown in LM Studio>`

## Anything else (llama.cpp, vLLM, a remote box)

If the server speaks the Anthropic Messages API: `--backend custom --base-url http://host:port --model <name>`. If it only speaks the OpenAI API, put a translating proxy such as LiteLLM in front and point `--base-url` at the proxy.

## Troubleshooting
- **Claude Code hangs on the first prompt**: test the model directly against `/v1/messages` with curl; raise the context size; try another model. Small models often fail at tool calls.
- **"model not found"**: the name must match exactly what `ollama list` or LM Studio shows.
- **Out of memory**: close Resolve/ComfyUI, pick a smaller quantisation, or use a machine with more VRAM.
- **It still uses Claude**: check that `ANTHROPIC_API_KEY` is empty and `ANTHROPIC_BASE_URL` is set in the same terminal (`vlog-agent ... --dry-run` prints the environment it will use).
