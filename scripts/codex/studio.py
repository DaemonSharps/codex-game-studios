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


LAUNCHER = Path("scripts/codex/studio.py")
LAUNCHER_ROOT = Path(__file__).resolve().parents[2]
RUNTIME = Path(".codex/game-studios")
PLUGIN_NAME = "codex-game-studios"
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


def is_studio_package(path: Path) -> bool:
    try:
        manifest = json.loads((path / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return (
        isinstance(manifest, dict)
        and manifest.get("name") == PLUGIN_NAME
        and (path / RUNTIME / YAML_HELPER).is_file()
        and (path / LAUNCHER).is_file()
    )


def select_package(explicit: Path | None) -> Path:
    if explicit is None and is_studio_package(LAUNCHER_ROOT):
        return LAUNCHER_ROOT
    configured = explicit or os.environ.get("STUDIO_PACKAGE_ROOT")
    if configured:
        selected = Path(configured).expanduser().resolve()
        if is_studio_package(selected):
            return selected
        raise RuntimeError(f"Game Studios package not found at {selected}. Choose an installed package with --package.")
    raise RuntimeError("Choose a Game Studios package with --package or run the launcher from the installed package.")


def resource_path(runtime: Path, relative: Path) -> Path:
    if relative.anchor or ".." in relative.parts:
        raise RuntimeError(f"Expected a relative studio resource path: {relative}")
    path = (runtime / relative).resolve()
    if not path.is_relative_to(runtime) or not path.exists():
        raise RuntimeError(f"Studio resource is missing or outside the package: {relative}")
    return path


def run_script(project: Path, package: Path, relative: Path, arguments: list[str]) -> int:
    script = resource_path((package / RUNTIME).resolve(), relative)
    if not script.is_file():
        raise RuntimeError(f"Expected a studio helper file: {relative}")
    env = {
        **os.environ,
        "STUDIO_PYTHON": sys.executable,
        "STUDIO_PROJECT_ROOT": project.as_posix(),
        "STUDIO_PACKAGE_ROOT": package.as_posix(),
    }
    return subprocess.run([find_bash(), script.as_posix(), *arguments], cwd=project, env=env).returncode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, help="Game project directory (defaults to the current directory)")
    parser.add_argument("--package", type=Path, help="Explicit package for a project-local launcher")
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
        project = (options.project or Path.cwd()).expanduser().resolve()
        if not project.is_dir():
            raise RuntimeError(f"Expected a game project directory: {project}")
        package = select_package(options.package)
        if package != LAUNCHER_ROOT:
            # Run the selected package's implementation, including its Python modules.
            args = [options.command]
            if options.command == "path":
                args.append(str(options.resource))
            elif options.command == "resolve-config":
                if options.keys:
                    args.extend(["--keys", options.keys])
                if options.system:
                    args.append(options.system)
            else:
                args.extend([options.name, *options.arguments])
            return subprocess.run(
                [sys.executable, "-B", str(package / LAUNCHER), "--project", str(project), *args],
                cwd=project,
            ).returncode
        runtime = (package / RUNTIME).resolve()
        if options.command == "path":
            sys.stdout.reconfigure(encoding="utf-8", newline="\n")
            print(resource_path(runtime, options.resource).as_posix())
            return 0

        if options.command == "resolve-config":
            from studio_config import resolve_config

            keys = [key.strip() for key in options.keys.split(",") if key.strip()] if options.keys else None
            sys.stdout.reconfigure(encoding="utf-8", newline="\n")
            print(resolve_config(project, keys=keys, system=options.system))
            return 0

        if options.name == YAML_HELPER.name:
            if not options.arguments or options.arguments[0] not in YAML_LOOKUPS:
                parser.error("yaml-helper.sh requires a supported configuration lookup")
            return run_script(project, package, YAML_HELPER, options.arguments)

        if not re.fullmatch(r"[a-z][a-z0-9-]*\.sh", options.name):
            parser.error("helper name must be an .sh filename in .codex/game-studios/scripts/")
        return run_script(project, package, Path("scripts") / options.name, options.arguments)
    except (OSError, RuntimeError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
