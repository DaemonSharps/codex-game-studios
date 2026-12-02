"""Locate Game Studios resources and run helpers for this game."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
RUNTIME = Path(".codex/game-studios")
PLUGIN_NAME = "codex-game-studios"
FIRST_SHARED_VERSION = (0, 2, 1)
YAML_HELPER = Path("hooks/yaml-helper.sh")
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


def runtime_root() -> Path:
    if (ROOT / RUNTIME / YAML_HELPER).is_file():
        try:
            manifest = json.loads((ROOT / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            manifest = {}
        if isinstance(manifest, dict) and manifest.get("name") == PLUGIN_NAME:
            return (ROOT / RUNTIME).resolve()
    profile = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    cache = profile / "plugins" / "cache" / PLUGIN_NAME / PLUGIN_NAME
    versions = []
    if cache.is_dir():
        for package in cache.iterdir():
            match = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", package.name)
            if not match:
                continue
            version = tuple(map(int, match.groups()))
            runtime = package / RUNTIME
            if version >= FIRST_SHARED_VERSION and (runtime / YAML_HELPER).is_file():
                versions.append((version, runtime))
    if not versions:
        raise RuntimeError("Install Codex Game Studios 0.2.1 or later in this Codex profile.")
    return max(versions, key=lambda entry: entry[0])[1].resolve()


def resource_path(runtime: Path, relative: Path) -> Path:
    if relative.anchor or ".." in relative.parts:
        raise RuntimeError(f"Expected a relative studio resource path: {relative}")
    path = (runtime / relative).resolve()
    if not path.is_relative_to(runtime) or not path.exists():
        raise RuntimeError(f"Studio resource is missing or outside the package: {relative}")
    return path


def run_script(runtime: Path, relative: Path, arguments: list[str]) -> int:
    script = resource_path(runtime, relative)
    if not script.is_file():
        raise RuntimeError(f"Expected a studio helper file: {relative}")
    env = {**os.environ, "STUDIO_PYTHON": sys.executable, "STUDIO_PROJECT_ROOT": ROOT.as_posix()}
    return subprocess.run([find_bash(), script.as_posix(), *arguments], cwd=ROOT, env=env).returncode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    config = commands.add_parser("resolve-config", help="Print the effective studio configuration block")
    config.add_argument("system", nargs="?")
    config.add_argument("--keys", help="Comma-separated configuration keys")
    helper = commands.add_parser("helper", help="Run a named studio helper script")
    helper.add_argument("name")
    helper.add_argument("arguments", nargs=argparse.REMAINDER)
    path = commands.add_parser("path", help="Print the path of a resource in the studio package")
    path.add_argument("resource", nargs="?", type=Path, default=Path("."))
    options = parser.parse_args()

    try:
        runtime = runtime_root()
        if options.command == "path":
            sys.stdout.reconfigure(encoding="utf-8", newline="\n")
            print(resource_path(runtime, options.resource).as_posix())
            return 0

        if options.command == "resolve-config":
            arguments = ["resolve_config"]
            if options.keys:
                arguments.extend(["--keys", options.keys])
            if options.system:
                arguments.append(options.system)
            return run_script(runtime, YAML_HELPER, arguments)

        if options.name == YAML_HELPER.name:
            if not options.arguments or options.arguments[0] not in YAML_LOOKUPS:
                parser.error("yaml-helper.sh requires a supported configuration lookup")
            return run_script(runtime, YAML_HELPER, options.arguments)

        if not re.fullmatch(r"[a-z][a-z0-9-]*\.sh", options.name):
            parser.error("helper name must be an .sh filename in .codex/game-studios/scripts/")
        return run_script(runtime, Path("scripts") / options.name, options.arguments)
    except (OSError, RuntimeError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
