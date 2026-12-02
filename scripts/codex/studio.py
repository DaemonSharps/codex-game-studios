"""Run the game studio helpers from a Codex shell on Windows or Unix."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
RUNTIME = ROOT / ".codex" / "game-studios"
HELPERS = RUNTIME / "scripts"
YAML_HELPER = RUNTIME / "hooks" / "yaml-helper.sh"
YAML_LOOKUPS = {
    "resolve_config",
    "resolve_setting",
    "get_yaml_key",
    "get_effective_yaml_key",
    "validate_yaml_enum",
    "validate_enum_value",
    "is_locally_overridable",
}


def find_bash() -> str:
    if os.name != "nt":
        bash = shutil.which("bash")
        if bash:
            return bash
        raise RuntimeError("Install Bash and put it on PATH.")

    candidates = []
    git = shutil.which("git")
    if git:
        candidates.extend(parent / "bin" / "bash.exe" for parent in Path(git).parents)
    for variable in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
        location = os.environ.get(variable)
        if location:
            programs = Path(location) / "Programs" if variable == "LOCALAPPDATA" else Path(location)
            candidates.append(programs / "Git" / "bin" / "bash.exe")
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)
    raise RuntimeError("Install Git for Windows with Git Bash and put git.exe on PATH.")


def run_script(script: Path, arguments: list[str]) -> int:
    if not script.is_file():
        raise RuntimeError(f"Studio helper is missing: {script.relative_to(ROOT)}")
    if not script.resolve().is_relative_to(ROOT.resolve()):
        raise RuntimeError("The studio helper must resolve inside the checkout.")
    # A repo-relative POSIX path works in Git Bash and Unix Bash alike.
    relative_path = script.relative_to(ROOT).as_posix()
    env = {**os.environ, "STUDIO_PYTHON": sys.executable}
    return subprocess.run([find_bash(), relative_path, *arguments], cwd=ROOT, env=env).returncode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    config = commands.add_parser("resolve-config", help="Print the effective studio configuration block")
    config.add_argument("system", nargs="?")
    config.add_argument("--keys", help="Comma-separated configuration keys")
    helper = commands.add_parser("helper", help="Run a named studio helper script")
    helper.add_argument("name")
    helper.add_argument("arguments", nargs=argparse.REMAINDER)
    options = parser.parse_args()

    try:
        if options.command == "resolve-config":
            arguments = ["resolve_config"]
            if options.keys:
                arguments.extend(["--keys", options.keys])
            if options.system:
                arguments.append(options.system)
            return run_script(YAML_HELPER, arguments)

        if options.name == YAML_HELPER.name:
            if not options.arguments or options.arguments[0] not in YAML_LOOKUPS:
                parser.error("yaml-helper.sh requires a supported configuration lookup")
            return run_script(YAML_HELPER, options.arguments)

        if not re.fullmatch(r"[a-z][a-z0-9-]*\.sh", options.name):
            parser.error("helper name must be an .sh filename in .codex/game-studios/scripts/")
        return run_script(HELPERS / options.name, options.arguments)
    except (OSError, RuntimeError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
