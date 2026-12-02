#!/usr/bin/env python3
"""Grade the eval runs of the ste skill. Writes grading.json into each run folder.

Most assertions are checked with code; the few that need judgment are passed in
with --judgment as JSON: {"<case>/<config>": {"<assertion number>": [passed, "evidence"]}}.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

STE = Path(__file__).resolve().parent.parent / "scripts" / "ste.py"
BANNED_RUNBOOK = ["ensure", "should", "allow", "allows", "provide", "provides", "via", "verify",
                  "once", "currently", "prior"]


def ste_errors(path: Path, *options: str) -> tuple[int, str]:
    result = subprocess.run([sys.executable, str(STE), "check", str(path), "--no-config", *options],
                            capture_output=True, text=True)
    errors = [line for line in result.stdout.splitlines() if ": error " in line]
    return len(errors), "; ".join(errors[:5]) or result.stdout.splitlines()[-1]


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def runbook(outputs: Path) -> list[tuple[bool, str]]:
    doc = outputs / "rotate-api-key.md"
    text = read(doc)
    if not text:
        return [(False, "rotate-api-key.md missing")] * 3
    count, detail = ste_errors(doc, "--kind", "procedural")
    steps = re.findall(r"^\s*\d+[.)]\s+(.*)$", text, re.M)
    keys = [r"admin console", r"secret/payments/api-key", r"kubectl", r"/health", r"revoke"]
    positions = [next((i for i, s in enumerate(steps) if re.search(k, s, re.I)), -1) for k in keys]
    ordered = all(p >= 0 for p in positions) and positions == sorted(positions)
    banned = [w for w in BANNED_RUNBOOK if re.search(rf"\b{w}\b", text, re.I)]
    return [(count == 0, f"{count} errors: {detail}"),
            (ordered and len(steps) >= 5, f"{len(steps)} numbered steps, positions {positions}"),
            (not banned, f"banned words found: {banned}" if banned else "none of the words")]


def release_notes(outputs: Path) -> list[tuple[bool, str]]:
    doc = outputs / "release-notes.md"
    text = read(doc)
    count, detail = ste_errors(doc)
    facts = ["2.4.0", "2026-11-02", "30", "CSV", "Export", "/api/v1/orders", "/api/v2/orders",
             "2027-01-01", "cache"]
    missing = [fact for fact in facts if fact.lower() not in text.lower()]
    login = bool(re.search(r"log ?in", text, re.I))
    violations = [name for name, pattern in [
        ("semicolon", r";"), ("contraction", r"\b\w+n't\b|\b\w+'(re|ve|ll|d|m)\b"),
        ("e.g.", r"\be\.g\."), ("he/she", r"\b(he|she)\b"), ("allows", r"\ballows?\b"),
        ("via", r"\bvia\b"), ("should", r"\bshould\b")] if re.search(pattern, text, re.I)]
    answer = read(outputs / "answer.md")
    return [(count == 0, f"{count} errors: {detail}"),
            (not missing and login, f"missing facts: {missing}, login mentioned: {login}"),
            (not violations, f"violations: {violations}" if violations else "none"),
            (len(answer) > 80, f"answer.md has {len(answer)} characters")]


def provide(outputs: Path) -> list[tuple[bool, str]]:
    answer = read(outputs / "answer.md")
    not_approved = bool(re.search(r"not (an )?approved|is not in|lowercase", answer, re.I))
    alternatives = bool(re.search(r"\b(give|gives|supply|supplies)\b", answer, re.I))
    return [(not_approved, "states not approved" if not_approved else "no statement found"),
            (alternatives, "names GIVE/SUPPLY" if alternatives else "no alternative named"),
            (None, "judgment")]


GRADERS = {"write-procedure-runbook": runbook, "check-and-fix-release-notes": release_notes,
           "word-approval-provide": provide}


def main() -> None:
    iteration = Path(sys.argv[1])
    judgment = json.loads(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[2] == "--judgment" else {}
    for case, grader in GRADERS.items():
        metadata = json.loads((iteration / case / "eval_metadata.json").read_text())
        for config in ("with_skill", "without_skill"):
            run = iteration / case / config
            results = grader(run / "outputs")
            for number, verdict in judgment.get(f"{case}/{config}", {}).items():
                results[int(number) - 1] = tuple(verdict)
            expectations = [{"text": text, "passed": bool(passed), "evidence": evidence}
                            for text, (passed, evidence) in zip(metadata["assertions"], results)]
            passed = sum(e["passed"] for e in expectations)
            grading = {"expectations": expectations,
                       "summary": {"passed": passed, "failed": len(expectations) - passed,
                                   "total": len(expectations),
                                   "pass_rate": round(passed / len(expectations), 2)}}
            (run / "grading.json").write_text(json.dumps(grading, indent=2))
            print(f"{case}/{config}: {passed}/{len(expectations)}")
            for e in expectations:
                print(f"   {'PASS' if e['passed'] else 'FAIL'} {e['evidence'][:150]}")


if __name__ == "__main__":
    main()
