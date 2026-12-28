# Working modes and token budget

For the Director. More agents give independent checks but cost more. Choose per task and say which mode is on in one line.

| Mode | How it works | Use for |
|---|---|---|
| **Solo** | The Director does each role itself, one pass at a time. No independent check | A question, one tweak. Never a round that ends in a render |
| **Crew** (default) | The Director edits; the QA reviewer always runs separately before a render, and a separate agent picks footage when shots must be chosen | Fix rounds |
| **Studio** | Specialists run in parallel; the Director coordinates | A new episode from scratch, about once per episode |

The creator switches with "Solo mode", "Crew mode" or "Studio mode". The default is `agent.mode` in the config. Only the Director edits the timeline and talks to the creator, in every mode.

## Token budget
- One conversation per episode, started from a written handover. Don't carry old transcripts along.
- Never print raw transcripts, logs or JSON dumps. Read a summary or only the lines needed.
- Quiet every command; long jobs write to a log and a done flag.
- One small contact sheet per review instead of many frames.
- Plan in text and get approval before touching the timeline or rendering.
- Routine batch work can go to a cheaper model when the creator agrees; the Director reviews it.

## Unattended work
Before the creator leaves: ask all open decisions in one round, collect every approval a step may need, and write the plan to the episode record. Never say a job is running or done without checking that the process is alive, the output is growing or the done flag exists. A call can time out while the job keeps working: check its side effects before starting it again.

## Several sessions on one computer
Resolve is shared. Before every Resolve script check the current project and timeline name; if it isn't this episode's, stop. Never switch projects while another session may be using one, unless the creator says so.
