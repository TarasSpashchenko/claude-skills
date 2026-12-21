# claude-skills

Agent skills for Claude Code.

| Skill | What it does |
|---|---|
| [`ste`](skills/ste/SKILL.md) | Writes and checks documentation in ASD-STE100 Simplified Technical English (Issue 9). |
| [`discussion-session`](skills/discussion-session/SKILL.md) | Runs a turn-based written discussion between Claude and other agents (Codex, Gemini CLI, opencode, pi, …) or human experts on a shared Markdown board, and closes with an agreed outcome. |
| [`round-table`](skills/round-table/SKILL.md) | Runs a group discussion as a round table on top of `discussion-session`: after a blind first round, the agents question and answer each other directly on a live "floor" of numbered message files, then state their stances and confirm the outcome. Experimental. |
| [`agent-docs-assessment`](skills/agent-docs-assessment/SKILL.md) | Assesses AI-agent documentation (`AGENTS.md`, guide trees such as sdlc-factory's `.ai-run/guides`) with a team of reviewing agents on top of `discussion-session`: blind review kit, comparable assessments, comparison of candidate sets, outcomes and evidence-checked developer feedback. |

All skills ship helper scripts that need Python 3 (standard library only).

`ste` also needs a local copy of the ASD-STE100 Issue 9 standard as Markdown, one file per PDF page (`page_001.md` …).
ASD owns its copyright, so this repository does not include it. Request the PDF from ASD, convert it, and put the pages in
`~/.local/share/ste/ASD-STE100_ISSUE9/` or set `STE_STANDARD_DIR`. See [configuration.md](skills/ste/references/configuration.md).

## Install

As a Claude Code plugin:

```
/plugin marketplace add <owner>/claude-skills
/plugin install ts-skills@ts-claude-skills
```

Or link one skill directly:

```
ln -s "$PWD/skills/ste" ~/.claude/skills/ste
```
