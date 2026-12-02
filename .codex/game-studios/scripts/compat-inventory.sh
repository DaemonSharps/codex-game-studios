#!/usr/bin/env bash
# Inventory the Codex features used by installed skills and roles.
set -eu

root="$(cd "$(dirname "$0")/../../.." && pwd)"
# Prefer the interpreter already used by the Codex launcher.
python=${STUDIO_PYTHON:-python3}
if ! command -v "$python" >/dev/null; then python=python; fi
exec "$python" - "$root" "$@" <<'PY'
import argparse
from collections import Counter
from pathlib import Path
import re
import sys

parser = argparse.ArgumentParser(description="Inventory native studio workflows")
parser.add_argument("package", nargs="?", type=Path)
parser.add_argument("--root", type=Path, help="installed Game Studios plugin folder")
scope = parser.add_mutually_exclusive_group()
scope.add_argument("--agent")
scope.add_argument("--skill")
default_root = Path(sys.argv.pop(1))
args = parser.parse_args()
root = (args.root or args.package or default_root).resolve()
roles = root / ".codex/agents"
skills = root / ".agents/skills"
if not roles.is_dir() or not skills.is_dir():
    parser.error("pass --root with the installed plugin folder containing .agents/skills and .codex/agents")

def definitions(folder, name, pattern):
    entries = sorted(folder.glob(pattern))
    if name is None:
        return entries
    return [entry for entry in entries if (entry.parent.name if entry.name == "SKILL.md" else entry.stem) == name]

skill_entries = [] if args.agent else definitions(skills, args.skill, "*/SKILL.md")
agent_files = [] if args.skill else definitions(roles, args.agent, "*.toml")
skill_files = [path for entry in skill_entries for path in sorted(entry.parent.rglob("*.md"))]
files = skill_files + agent_files
print(f"FILES: skills={len(skill_entries)} skill_files={len(skill_files)} agents={len(agent_files)}")
if not files:
    print("NOT FOUND:", args.skill or args.agent or "definitions")
features = {
    "skills": re.compile(r"\$[a-z][a-z0-9-]+|\.agents/skills/"),
    "subagents": re.compile(r"\bsubagent\b|\.codex/agents/|\bspawn_agent\b"),
    "instructions": re.compile(r"\bAGENTS\.md\b"),
    "helpers": re.compile(r"scripts/codex/studio\.py"),
    "hooks": re.compile(r"\.codex/hooks\.json|scripts/codex/hooks\.py"),
}
counts = Counter()
for path in files:
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        for label, pattern in features.items():
            if pattern.search(line):
                counts[label] += 1
                print(f"FOUND: {label} {path.relative_to(root).as_posix()}:{number}")
for label in features:
    print(f"COUNT: {label}={counts[label]}")
PY
