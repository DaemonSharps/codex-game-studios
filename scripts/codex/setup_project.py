"""Install the marketplace plugin's supporting files into a game project."""

from __future__ import annotations

import argparse
from contextlib import contextmanager, nullcontext, suppress
from dataclasses import dataclass
import hashlib
import json
import os
import re
import stat
import subprocess
from pathlib import Path
import tempfile
import tomllib


PACKAGE = Path(__file__).resolve().parents[2]
PLUGIN = "codex-game-studios"
PLUGIN_CACHE = Path("plugins/cache") / PLUGIN / PLUGIN
ROLES = Path(".codex/agents")
STATE = ".codex/game-studios-runtime.json"
RUNTIME = ".codex/game-studios"
SHARED_DIRECTORIES = (
    f"{RUNTIME}/docs",
    f"{RUNTIME}/engines",
    f"{RUNTIME}/genres",
    f"{RUNTIME}/hooks",
    f"{RUNTIME}/rules",
    f"{RUNTIME}/scripts",
    f"{RUNTIME}/studio-tests",
)
OPTIONAL_HOOKS = {".codex/hooks.json", "scripts/codex/hooks.py"}
SEED_FILES = (
    "project.yaml", "AGENTS.md", "design/AGENTS.md", "design/registry/entities.yaml",
    "docs/AGENTS.md", "docs/architecture/tr-registry.yaml", "docs/registry/architecture.yaml",
    "production/.gdignore", "production/session-state/.gitkeep", "src/AGENTS.md",
    f"{RUNTIME}/docs/technical-preferences.md",
    f"{RUNTIME}/studio-tests/catalog.yaml",
)
PROJECT_FILES = {
    "scripts/codex/studio.py", "docs/COLLABORATIVE-DESIGN-PRINCIPLE.md",
    # Godot loads from res://; existing Web scaffolds call this browser locator.
    f"{RUNTIME}/scripts/godot-parse-check.gd",
    f"{RUNTIME}/scripts/page-shot.sh",
}


def digest(content: bytes) -> str:
    try:
        content.decode("utf-8")
    except UnicodeDecodeError:
        pass
    else:
        content = content.replace(b"\r\n", b"\n")
    return hashlib.sha256(content).hexdigest()


@dataclass(frozen=True)
class File:
    relative: str
    content: bytes
    managed: bool

    @property
    def digest(self) -> str:
        return digest(self.content)


def package_files(package: Path, with_hooks: bool) -> list[File]:
    managed = PROJECT_FILES.copy()
    if with_hooks:
        managed.update(OPTIONAL_HOOKS)
    sources = {relative: package / relative for relative in set(SEED_FILES) | managed}
    sources[".codex/game-studios-LICENSE"] = package / "LICENSE"
    managed.add(".codex/game-studios-LICENSE")

    return [File(relative, source.read_bytes(), relative in managed) for relative, source in sorted(sources.items())]


def shared_files(package: Path) -> set[str]:
    # Scope cleanup to assets that the old setup copied and the package still ships.
    resources = {
        source.relative_to(package).as_posix()
        for directory in SHARED_DIRECTORIES
        for source in (package / directory).rglob("*")
        if source.is_file() and "__pycache__" not in source.parts
    }
    return resources | {
        role.relative_to(package).as_posix() for role in (package / ROLES).glob("*.toml") if role.is_file()
    }


def is_project_link(path: Path) -> bool:
    if path.is_symlink():
        return True
    if os.name == "nt":
        with suppress(FileNotFoundError):
            return path.lstat().st_reparse_tag == stat.IO_REPARSE_TAG_MOUNT_POINT
    return False


def codex_profile(package: Path) -> Path:
    if location := os.environ.get("CODEX_HOME"):
        return Path(location).expanduser().resolve()
    depth = len(PLUGIN_CACHE.parts)
    if len(package.parents) > depth:
        profile = package.parents[depth]
        if package.parent == profile / PLUGIN_CACHE:
            return profile
    return (Path.home() / ".codex").resolve()


def profile_role_target(link: Path, cache: Path) -> Path | None:
    if is_project_link(link):
        destination = link.resolve()
        if destination.is_relative_to(cache) and destination.relative_to(cache).parts[1:] == ROLES.parts:
            return destination
    elif not link.exists():
        return None
    raise ValueError(f"Existing profile role path belongs to another installation: {link}")


def role_name_at(path: Path) -> str | None:
    try:
        name = tomllib.loads(path.read_text(encoding="utf-8")).get("name")
    except (FileNotFoundError, ValueError):
        return None
    if isinstance(name, str):
        return name.strip() or None
    return None


def personal_role_names(profile: Path, studio_link: Path) -> set[str]:
    names = set()
    config = profile / "config.toml"
    if config.is_file():
        declared = tomllib.loads(config.read_text(encoding="utf-8")).get("agents", {})
        if isinstance(declared, dict):
            for name, declaration in declared.items():
                if isinstance(declaration, dict):
                    source = declaration.get("config_file")
                    if isinstance(source, str):
                        name = role_name_at(profile / Path(source).expanduser()) or name
                    names.add(name)

    visited = set()
    for folder, directories, filenames in os.walk(studio_link.parent, followlinks=True):
        directory = Path(folder)
        canonical = directory.resolve()
        if canonical in visited:
            directories.clear()
            continue
        visited.add(canonical)
        directories[:] = [name for name in directories if directory / name != studio_link]
        for filename in filenames:
            if Path(filename).suffix != ".toml":
                continue
            if name := role_name_at(directory / filename):
                names.add(name)
    return names


@dataclass(frozen=True)
class ProfileRoles:
    link: Path
    cache: Path
    previous: Path | None
    target: Path
    count: int


def profile_roles(profile: Path, package: Path) -> ProfileRoles:
    metadata = json.loads((package / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
    version = metadata.get("version") if isinstance(metadata, dict) else None
    if not isinstance(version, str) or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:[+-][A-Za-z0-9.-]+)?", version):
        raise ValueError("Invalid Game Studios plugin version.")
    cache = (profile / PLUGIN_CACHE).resolve()
    target = (cache / version / ROLES).resolve()
    names = {role.stem for role in target.glob("*.toml") if role.is_file()}
    if not names:
        raise ValueError(f"Install Game Studios {version} in this Codex profile first: {profile}")
    link = profile / "agents" / PLUGIN
    previous = profile_role_target(link, cache)
    conflicts = names & personal_role_names(profile, link)
    if conflicts:
        raise ValueError(f"Existing Codex profile roles have the same names: {', '.join(sorted(conflicts))}")
    return ProfileRoles(link, cache, previous, target, len(names))


def register_profile_roles(roles: ProfileRoles) -> None:
    if profile_role_target(roles.link, roles.cache) != roles.previous:
        raise RuntimeError(f"Profile role path changed during setup: {roles.link}")
    if roles.previous == roles.target:
        return
    roles.link.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".game-studios-roles-", dir=roles.link.parent.resolve().parent) as staging:
        replacement = Path(staging) / "new"
        if os.name != "nt":
            replacement.symlink_to(roles.target, target_is_directory=True)
            replacement.replace(roles.link)
            return

        # A Windows directory junction does not require developer mode or administrator rights.
        subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
             "$ErrorActionPreference = 'Stop'; "
             "New-Item -ItemType Junction -Path $env:CGS_ROLES_LINK -Target $env:CGS_ROLES_CACHE | Out-Null"],
            env={**os.environ, "CGS_ROLES_LINK": str(replacement), "CGS_ROLES_CACHE": str(roles.target)},
            check=True,
        )
        if roles.previous is None:
            replacement.rename(roles.link)
        else:
            backup = roles.link.rename(Path(staging) / "previous")
            try:
                replacement.rename(roles.link)
            except OSError:
                backup.rename(roles.link)
                raise


def target_path(project: Path, relative: str) -> Path:
    path = Path(relative)
    if path.anchor or not path.parts or any(part.lower() in {"..", ".git"} for part in path.parts):
        raise ValueError(f"Invalid project-relative path: {relative}")
    destination = project
    for part in path.parts:
        if destination.exists() and not destination.is_dir():
            raise ValueError(f"Expected a directory: {destination}")
        destination = destination / part
        if is_project_link(destination):
            raise ValueError(f"Project path contains a link: {relative}")
    if not destination.resolve().is_relative_to(project):
        raise ValueError(f"Project path must resolve inside the project: {relative}")
    return destination


def read_state(project: Path) -> dict[str, list[str]]:
    state = target_path(project, STATE)
    if not state.exists():
        return {}
    parsed = json.loads(state.read_text(encoding="utf-8"))
    if not isinstance(parsed, dict) or any(
        not isinstance(digests, list) or any(not isinstance(digest, str) for digest in digests)
        for digests in parsed.values()
    ):
        raise ValueError(f"Invalid studio runtime manifest: {STATE}")
    return parsed


def digest_at(path: Path) -> str | None:
    if not path.exists():
        return None
    if not path.is_file():
        raise ValueError(f"Expected a regular file: {path}")
    return digest(path.read_bytes())


@dataclass
class Plan:
    changes: list[tuple[File, str | None]]
    removals: list[tuple[str, str]]
    conflicts: list[str]
    preserved: set[str]
    state: dict[str, list[str]]


def plan(project: Path, files: list[File], installed: dict[str, list[str]], shared: set[str]) -> Plan:
    changes = []
    removals = []
    conflicts = []
    preserved = set()
    next_state = installed.copy()
    for file in files:
        current = digest_at(target_path(project, file.relative))
        previous = installed.get(file.relative, [])
        desired = file.digest
        if current == desired:
            if previous:
                next_state[file.relative] = [desired]
        elif current is None or current in previous:
            changes.append((file, current))
            next_state[file.relative] = [desired]
        elif file.managed:
            conflicts.append(file.relative)
        elif previous:
            preserved.add(file.relative)
    remaining = {file.relative for file in files}
    for relative in sorted(shared.intersection(installed).difference(remaining)):
        del next_state[relative]
        try:
            current = digest_at(target_path(project, relative))
        except ValueError:
            # A local replacement may be a symlink, junction or directory.
            preserved.add(relative)
            continue
        if current is None:
            continue
        if current in installed[relative]:
            removals.append((relative, current))
        else:
            preserved.add(relative)
    return Plan(changes, removals, conflicts, preserved, next_state)


def replace_file(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, name = tempfile.mkstemp(dir=path.parent)
    temporary = Path(name)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(content)
        if os.name != "nt":
            temporary.chmod(0o755 if path.suffix == ".sh" else 0o644)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def save_state(project: Path, state: dict[str, list[str]]) -> None:
    content = json.dumps(state, indent=2, sort_keys=True) + "\n"
    replace_file(target_path(project, STATE), content.encode("utf-8"))


@contextmanager
def setup_lock(root: Path):
    key = hashlib.sha256(os.fsencode(os.path.normcase(root))).hexdigest()
    lock = Path(tempfile.gettempdir()) / f"codex-game-studios-{key}.lock"
    with lock.open("a+b") as stream:
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            raise RuntimeError(f"Another Game Studios setup is already updating {root}.") from error
        # Closing the handle releases the lock, including on failure.
        yield


def setup(
    project: Path, files: list[File], apply: bool, *, package: Path = PACKAGE,
    roles: ProfileRoles | None = None,
) -> int:
    installed = read_state(project)
    result = plan(project, files, installed, shared_files(package) if installed else set())
    for relative in sorted(result.preserved):
        print(f"Keep project file (local changes): {relative}")
    additions = sum(current is None for _, current in result.changes)
    updates = len(result.changes) - additions
    print(f"{additions} new files, {updates} updates.")
    if result.removals:
        print(f"{len(result.removals)} obsolete project copies to remove.")
    if roles and roles.previous != roles.target:
        print(f"Register {roles.count} shared roles in the Codex profile: {roles.link} -> {roles.target}")
    if not apply:
        for file, current in result.changes:
            action = "Add" if current is None else "Update"
            print(f"{action}: {file.relative}")
        for relative, _ in result.removals:
            print(f"Remove: {relative}")
    if result.conflicts:
        for relative in result.conflicts:
            print(f"Conflict: {relative}")
        print("Resolve the listed paths and retry. Existing files were kept.")
        return 1
    if not apply:
        print("Preview complete. Pass --apply to set up this project.")
        return 0

    if roles:
        register_profile_roles(roles)
    if result.changes or result.state != installed:
        # Keep both versions acceptable until every copy completes. A retry can
        # recognize files already written by a partially completed setup.
        pending = installed.copy()
        for file, current in result.changes:
            pending[file.relative] = [digest for digest in (current, file.digest) if digest is not None]
        if pending != installed:
            save_state(project, pending)
        for file, current in result.changes:
            target = target_path(project, file.relative)
            if digest_at(target) != current:
                raise RuntimeError(f"File changed during setup: {file.relative}")
            replace_file(target, file.content)
        for relative, current in result.removals:
            target = target_path(project, relative)
            if digest_at(target) != current:
                raise RuntimeError(f"File changed during setup: {relative}")
            target.unlink()
        if any(Path(relative).parent == ROLES for relative, _ in result.removals):
            with suppress(OSError):
                (project / ROLES).rmdir()
        if result.state != pending:
            save_state(project, result.state)
    print("Game Studios runtime is ready. Open a new Codex session to load roles.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, type=Path, help="Existing game project root")
    parser.add_argument("--apply", action="store_true", help="Write the previewed changes")
    parser.add_argument("--with-hooks", action="store_true", help="Include the optional project hooks")
    options = parser.parse_args()
    try:
        project = options.project.resolve(strict=True)
        if not project.is_dir():
            raise ValueError("Choose an existing game project directory.")
        profile = codex_profile(PACKAGE)
        with setup_lock(profile) if options.apply else nullcontext():
            with setup_lock(project) if options.apply else nullcontext():
                hooks = options.with_hooks or bool(OPTIONAL_HOOKS.intersection(read_state(project)))
                roles = profile_roles(profile, PACKAGE)
                return setup(project, package_files(PACKAGE, hooks), apply=options.apply, roles=roles)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
