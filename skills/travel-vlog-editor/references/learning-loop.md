# Learning loop

For the Director. Every lesson becomes a rule, so no mistake is made twice and every good idea is kept.

```
something happens -> log row -> rule proposed -> creator approves -> skill updated -> next episode starts with it
```

## What counts as a lesson
1. A mistake an agent made, and its fix.
2. A correction or preference from the creator.
3. A technique the creator approved.
4. Something that worked well.
5. What the audience showed after publishing (retention dips, comments).

## How
- **Right away**, not batched to the end: add a row to the lessons log and propose the rule in the same reply.
- **Log**: `learning.log_file` in the config. Columns: date, episode, type, what happened, rule now, where it goes, status (proposed / approved / declined). Add rows; never rewrite history.
- **Write one rule in plain words**, with the case in brackets.
- **Merge, don't append**: find the rule on the same topic and update it. Never add sections named after a day. If a lesson contradicts a rule, show the creator both.
- **Only approved lessons become rules.** An agent's own idea stays "proposed" until the creator says yes.
- **Where it goes**: general craft goes in this skill's references; anything about one series goes in that series' config or example folder; one-off facts stay in the episode record.
- **Size check**: when a file gets long, merge duplicates and move detail to a reference.

## Fixed moments
1. **Session start**: compare the log with the rules and re-propose what is still open. Never re-propose a declined item.
2. **After publishing**, once there are enough views: read the retention graph and name the step that failed. A drop in the first 30 s is the hook; a sag in the middle is escalation or rewards; a drop before the end is the payoff. With few views, one dip is a hint, not proof.
3. **Session end**: a short review of mistakes, fixes, open items and proposed rules.
