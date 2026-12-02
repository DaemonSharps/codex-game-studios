"""Initialize a game project with the installed Game Studios plugin."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import subprocess


PACKAGE = Path(__file__).resolve().parents[2]
PLUGIN = "codex-game-studios"
PLUGIN_CACHE = Path("plugins/cache") / PLUGIN / PLUGIN
RUNTIME = ".codex/game-studios"
PROJECT_FILES = (
    ".codex/config.toml",
    "project.yaml",
    "AGENTS.md",
    "design/AGENTS.md",
    "design/registry/entities.yaml",
    "docs/AGENTS.md",
    "docs/COLLABORATIVE-DESIGN-PRINCIPLE.md",
    "docs/architecture/tr-registry.yaml",
    "docs/registry/architecture.yaml",
    "production/.gdignore",
    "production/session-state/.gitkeep",
    "scripts/codex/studio.py",
    "src/AGENTS.md",
    f"{RUNTIME}/docs/technical-preferences.md",
    # Godot and Playwright load these directly from the game.
    f"{RUNTIME}/scripts/godot-parse-check.gd",
    f"{RUNTIME}/scripts/page-shot.sh",
    f"{RUNTIME}/studio-tests/catalog.yaml",
)
OPTIONAL_HOOKS = (".codex/hooks.json", "scripts/codex/hooks.py")


def package_files(package: Path, with_hooks: bool) -> dict[str, Path]:
    files = PROJECT_FILES + (OPTIONAL_HOOKS if with_hooks else ())
    sources = {relative: package / relative for relative in files}
    sources[".codex/game-studios-LICENSE"] = package / "LICENSE"
    return sources


def codex_profile(package: Path) -> Path:
    if location := os.environ.get("CODEX_HOME"):
        return Path(location).expanduser().resolve()
    depth = len(PLUGIN_CACHE.parts)
    if len(package.parents) > depth:
        profile = package.parents[depth]
        if package.parent == profile / PLUGIN_CACHE:
            return profile
    return (Path.home() / ".codex").resolve()


def cached_roles(profile: Path, package: Path) -> Path:
    manifest = json.loads((package / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
    version = manifest.get("version") if isinstance(manifest, dict) else None
    if not isinstance(version, str) or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:[+-][A-Za-z0-9.-]+)?", version):
        raise ValueError("Invalid Game Studios plugin version.")
    roles = profile / PLUGIN_CACHE / version / ".codex/agents"
    if not roles.is_dir():
        raise ValueError(f"Install Game Studios {version} in this Codex profile first: {profile}")
    return roles


def create_role_link(link: Path, roles: Path) -> None:
    link.parent.mkdir(parents=True, exist_ok=True)
    if os.name == "nt":
        # Directory junctions work without Windows developer mode.
        subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
             "$ErrorActionPreference = 'Stop'; "
             "New-Item -ItemType Junction -Path $env:CGS_ROLES_LINK -Target $env:CGS_ROLES_CACHE | Out-Null"],
            env={**os.environ, "CGS_ROLES_LINK": str(link), "CGS_ROLES_CACHE": str(roles)},
            check=True,
        )
    else:
        try:
            link.symlink_to(roles, target_is_directory=True)
        except FileExistsError:
            pass


def create_project_file(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        stream = path.open("xb")
    except FileExistsError:
        return
    with stream:
        stream.write(content)
        if os.name != "nt" and path.suffix == ".sh":
            os.fchmod(stream.fileno(), 0o755)


def setup(project: Path, package: Path, profile: Path, *, apply: bool, with_hooks: bool = False) -> None:
    files = {}
    for relative, source in sorted(package_files(package, with_hooks).items()):
        path = project / relative
        if os.path.lexists(path):
            continue
        if path.parent.resolve() != path.parent:
            raise ValueError(f"Project directory resolves through a link: {path.parent}")
        files[path] = source.read_bytes()

    link = profile / "agents" / PLUGIN
    roles = None if os.path.lexists(link) else cached_roles(profile, package)
    print(f"{len(files)} new project files.")
    if roles is not None:
        print(f"Link cached roles: {link} -> {roles}")
    else:
        print(f"Keep existing profile role path: {link}")
    if not apply:
        for path in files:
            print(f"Add: {path.relative_to(project).as_posix()}")
        print("Preview complete. Pass --apply to set up this project.")
        return

    for path, content in files.items():
        create_project_file(path, content)
    if roles is not None and not os.path.lexists(link):
        create_role_link(link, roles)
    print("Game Studios is ready. Open a new Codex session to load roles.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, type=Path, help="Existing game project root")
    parser.add_argument("--apply", action="store_true", help="Create the planned files and role link")
    parser.add_argument("--with-hooks", action="store_true", help="Include the optional project hooks")
    options = parser.parse_args()
    try:
        project = options.project.resolve(strict=True)
        if not project.is_dir():
            raise ValueError("Choose an existing game project directory.")
        setup(project, PACKAGE, codex_profile(PACKAGE), apply=options.apply, with_hooks=options.with_hooks)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        parser.exit(1, f"{error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
