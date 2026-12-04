"""Preview and install selected Game Studios roles into a game project."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
import os
import re
import sys
import tomllib

from setup_project import create_project_file


PACKAGE_ROOT = Path(__file__).resolve().parents[2]
ROLE_NAME = re.compile(r"[a-z][a-z0-9-]*\Z")


@dataclass(frozen=True)
class RolePlanEntry:
    """One selected role and the action a project setup would take."""

    name: str
    source: Path
    target: Path
    action: str


def _package_roles(plugin_root: Path) -> Path:
    package_root = plugin_root.resolve(strict=True)
    roles = package_root / ".codex" / "agents"
    if not roles.is_dir():
        raise ValueError(f"Studio role definitions are missing from the package: {roles}")
    resolved_roles = roles.resolve(strict=True)
    if not resolved_roles.is_relative_to(package_root):
        raise ValueError("The package role directory resolves outside the plugin root.")
    return resolved_roles


def available_role_names(plugin_root: Path = PACKAGE_ROOT) -> list[str]:
    """Return the packaged Studio role names in stable alphabetical order."""

    roles = _package_roles(plugin_root)
    names = []
    for path in sorted(roles.glob("*.toml")):
        if not ROLE_NAME.fullmatch(path.stem) or path.is_symlink():
            raise ValueError(f"Invalid packaged Studio role definition: {path.name}")
        names.append(path.stem)
    if not names:
        raise ValueError("The package contains no Studio role definitions.")
    return names


def _validate_role(source: Path, expected_name: str) -> bytes:
    if source.is_symlink():
        raise ValueError(f"The packaged role definition cannot be a symbolic link: {source.name}")
    try:
        contents = source.read_bytes()
        role = tomllib.loads(contents.decode("utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
        raise ValueError(f"Invalid packaged Studio role definition {source.name}: {error}") from error

    if role.get("name") != expected_name:
        raise ValueError(f"The role name in {source.name} must match its filename.")
    for field in ("description", "developer_instructions"):
        if not isinstance(role.get(field), str) or not role[field].strip():
            raise ValueError(f"The role definition {source.name} is missing {field}.")
    return contents


def _project_paths(project_root: Path) -> tuple[Path, Path]:
    project = project_root.resolve(strict=True)
    if not project.is_dir():
        raise ValueError("Choose an existing game project directory.")

    codex_directory = project / ".codex"
    roles_directory = codex_directory / "agents"
    for directory in (codex_directory, roles_directory):
        if directory.exists():
            if not directory.is_dir():
                raise ValueError(f"Project role directory is not a directory: {directory}")
            if not directory.resolve().is_relative_to(project):
                raise ValueError(f"Project role directory resolves outside the game: {directory}")
    return project, roles_directory


def plan_project_roles(
    plugin_root: Path,
    project_root: Path,
    role_names: list[str] | tuple[str, ...],
) -> list[RolePlanEntry]:
    """Validate selected roles and preview their project-local installation."""

    package_roles = _package_roles(plugin_root)
    _, roles_directory = _project_paths(project_root)

    selected = list(role_names)
    if len(set(selected)) != len(selected):
        raise ValueError("Each Studio role may be selected only once.")

    plan = []
    for name in selected:
        if not ROLE_NAME.fullmatch(name):
            raise ValueError(f"Invalid Studio role name: {name!r}")
        source = package_roles / f"{name}.toml"
        if not source.is_file():
            raise ValueError(f"Unknown packaged Studio role: {name}")
        contents = _validate_role(source, name)
        target = roles_directory / source.name
        if target.is_symlink():
            action = "conflict"
        elif not target.exists():
            action = "create"
        elif not target.is_file():
            action = "conflict"
        else:
            action = "keep" if target.read_bytes() == contents else "conflict"
        plan.append(RolePlanEntry(name=name, source=source, target=target, action=action))

    return plan


def install_project_roles(
    plugin_root: Path,
    project_root: Path,
    role_names: list[str] | tuple[str, ...],
    *,
    apply: bool = False,
) -> list[RolePlanEntry]:
    """Preview or create selected project roles without replacing user files.

    Setup callers can use ``apply=False`` for their preview and repeat the same
    call with ``apply=True`` after the user approves those project files.
    """

    plan = plan_project_roles(plugin_root, project_root, role_names)
    conflicts = [entry.name for entry in plan if entry.action == "conflict"]
    if conflicts and apply:
        joined = ", ".join(conflicts)
        raise ValueError(f"Existing project role files differ from the selected package roles: {joined}")
    if not apply:
        return plan

    if not plan:
        return plan
    project, roles_directory = _project_paths(project_root)
    roles_directory.mkdir(parents=True, exist_ok=True)
    if not roles_directory.resolve(strict=True).is_relative_to(project):
        raise ValueError("The project role directory resolves outside the game.")

    installed = []
    for entry in plan:
        if entry.action == "keep":
            installed.append(RolePlanEntry(entry.name, entry.source, entry.target, "kept"))
            continue
        contents = _validate_role(entry.source, entry.name)
        if create_project_file(entry.target, contents):
            action = "created"
        elif not entry.target.is_symlink() and entry.target.is_file() and entry.target.read_bytes() == contents:
            action = "kept"
        else:
            raise ValueError(f"The project role file changed during setup: {entry.name}")
        installed.append(RolePlanEntry(entry.name, entry.source, entry.target, action))
    return installed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    listing = commands.add_parser("list", help="List available Studio roles")
    listing.add_argument("--plugin-root", type=Path, default=PACKAGE_ROOT)

    install = commands.add_parser("install", help="Preview or install selected project roles")
    install.add_argument("--plugin-root", type=Path, default=PACKAGE_ROOT)
    install.add_argument("--project", type=Path, default=Path.cwd())
    install.add_argument("--roles", required=True, help="Comma-separated Studio role names")
    install.add_argument("--apply", action="store_true", help="Create the selected project role files")

    inspect = commands.add_parser("inspect", help="Locate project and profile definitions for selected roles")
    inspect.add_argument("--project", type=Path, default=Path.cwd())
    inspect.add_argument("--roles", required=True, help="Comma-separated Studio role names")

    options = parser.parse_args(argv)
    try:
        if options.command == "list":
            for name in available_role_names(options.plugin_root):
                print(name)
            return 0

        names = [name.strip() for name in options.roles.split(",") if name.strip()]
        if options.command == "inspect":
            if not names or not all(ROLE_NAME.fullmatch(name) for name in names):
                raise ValueError("Select one or more valid Studio role names.")
            _, project_roles = _project_paths(options.project)
            profile = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser()
            profile_roles = profile / "agents"
            legacy_roles = profile_roles / "codex-game-studios"
            if os.path.lexists(legacy_roles) and not legacy_roles.is_dir():
                print(f"Legacy profile role directory is unavailable: {legacy_roles}")
            for name in names:
                found = False
                for label, directory in (("Project", project_roles), ("Profile", profile_roles), ("Legacy profile", legacy_roles)):
                    definition = directory / f"{name}.toml"
                    if definition.is_file():
                        print(f"{label} role {name}: {definition.resolve()}")
                        found = True
                if not found:
                    print(f"No project or profile definition found for {name}.")
            return 0
        plan = install_project_roles(
            options.plugin_root,
            options.project,
            names,
            apply=options.apply,
        )
        if not plan:
            print("No Studio roles selected.")
            return 0
        for entry in plan:
            if entry.action == "conflict":
                print(f"Conflict: {entry.name} already has a different project definition.")
            elif entry.action in ("create", "created"):
                print(f"{'Create' if entry.action == 'create' else 'Created'} project role: {entry.name}")
            else:
                print(f"Keep existing project role: {entry.name}")
        if any(entry.action == "conflict" for entry in plan):
            return 1
        if not options.apply:
            print("Preview complete. Pass --apply after approving these project role files.")
        return 0
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
