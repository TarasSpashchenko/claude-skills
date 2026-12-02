#!/usr/bin/env python3
"""Create an iteration's run folders: one per test case and configuration, each with its own
copy of the input files and a task.md for the run subagent.

Usage: python3 setup_iteration.py <iteration-folder> <old-skill-snapshot-folder> [case,case,...]
Put <iteration-folder> outside the skill: everything in the skill folder ships with the plugin.
"""
import json
import shutil
import sys
from pathlib import Path

EVALS = Path(__file__).resolve().parent
SKILL = EVALS.parent

NO_QUESTIONS = ("Do not ask the user questions. If something is genuinely missing, make a reasonable "
                "assumption and state it in your final message.")
QUESTIONS_END_THE_RUN = ("Nobody will answer during this run. If the skill tells you to ask the user something "
                         "before you can go on, put the question in your final message and stop there. "
                         "Otherwise, where something is missing, make a reasonable assumption and state it.")

TASK = """# Test run: discussion-session skill

You are executing one test case for a skill. Follow the skill exactly as written.

- Skill: read `{skill}/SKILL.md` first, then the files it tells you to read, all from `{skill}`. Wherever the skill says `<skill>`, use `{skill}`. Do not invoke the Skill tool, and do not read any other copy of this skill.
- Work only inside `{outputs}`. The user's files are already there; relative paths in the user's message are relative to that folder.
- Wherever the skill says `~/.claude/discussion-notes/`, use `{outputs}/private/discussion-notes/` instead.
- The other participants (Codex, ChatGPT, Gemini CLI, opencode, pi or other sessions) are not actually running and will not reply. Never start them or any agent CLI, never start a background watcher or collector, and never wait for a reply. At the point where the skill would hand off to the user or start waiting, stop.
- {questions}
- Write your final message to the user, verbatim, to `{outputs}/response.md`.

## The user's message

{message}
"""


def old_cases():
    # evals.json is published, so it names fixtures by a placeholder instead of this machine's path.
    data = json.loads((EVALS / "evals.json").read_text().replace("<evals>", str(EVALS)))
    for entry in data["evals"]:
        yield {"name": entry["name"], "prompt": entry["prompt"], "fixtures": entry.get("files", []),
               "assertions": entry["assertions"], "questions": NO_QUESTIONS}


def new_cases():
    for folder in sorted(EVALS.iterdir()):
        if not (folder / "case.yaml").exists():
            continue
        text = (folder / "prompt.md").read_text()
        message = text.split("---", 2)[2].strip()
        message = message.rsplit("\n\nInput files:", 1)[0]
        assertions = [g.read_text().split("---", 2)[2].strip() for g in sorted((folder / "graders").glob("*.md"))]
        yield {"name": folder.name, "prompt": message, "files": folder / "files",
               "assertions": assertions, "questions": QUESTIONS_END_THE_RUN}


def place_old_fixtures(case, outputs):
    """Old cases name absolute fixture paths: a fixture with a private/ folder is the whole
    machine (copied to the outputs root), any other is one folder (copied as a subfolder)."""
    message = case["prompt"]
    for fixture in map(Path, case["fixtures"]):
        if (fixture / "private").exists():
            shutil.copytree(fixture, outputs, dirs_exist_ok=True)
            message = message.replace(str(fixture), str(outputs))
        else:
            shutil.copytree(fixture, outputs / fixture.name)
            message = message.replace(str(fixture), str(outputs / fixture.name))
    return message


def setup(root, old_skill, only=None):
    configs = {"new_skill": SKILL, "old_skill": old_skill}
    tasks = []
    for case in [*old_cases(), *new_cases()]:
        if only and case["name"] not in only:
            continue
        case_dir = root / case["name"]
        case_dir.mkdir(parents=True, exist_ok=True)
        (case_dir / "eval_metadata.json").write_text(json.dumps(
            {"eval_name": case["name"], "prompt": case["prompt"], "assertions": case["assertions"]}, indent=2))
        for config, skill in configs.items():
            run = case_dir / config / "run-1"
            outputs = run / "outputs"
            shutil.rmtree(run, ignore_errors=True)
            (outputs / "private" / "discussion-notes").mkdir(parents=True)
            if "files" in case:
                shutil.copytree(case["files"], outputs, dirs_exist_ok=True)
                message = case["prompt"]
            else:
                message = place_old_fixtures(case, outputs)
            (run / "task.md").write_text(TASK.format(skill=skill, outputs=outputs, questions=case["questions"],
                                                     message=message))
            tasks.append(str(run / "task.md"))
    (root / "tasks.txt").write_text("\n".join(tasks) + "\n")
    print(f"{len(tasks)} runs in {root}")


if __name__ == "__main__":
    only = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else None
    setup(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), only)
