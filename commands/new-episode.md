---
description: Set up a new episode (folders, Resolve project, used-clip copies, GPU proxies) and log its footage
argument-hint: <episode number>
---

Set up episode **$ARGUMENTS** for the travel-vlog-editor team:

1. Load the `travel-vlog-editor` skill and its `vlog.config.yaml` (ask for any missing value).
2. Run the `tools-keeper` agent, then the `pipeline-engineer` agent for the **Episode setup** steps in `references/resolve-automation.md`. Ask the creator before creating the Resolve project and before any copy job.
3. Run the `footage-logger` agent (and `drone-specialist` if there is drone footage) to inventory and transcribe the footage locally.
4. Report the clip log, transcript status and best moments, then ask the creator what they remember, why the day mattered and what its emotional centre is before the story work starts.
