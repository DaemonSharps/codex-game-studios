"""Install the marketplace plugin's supporting files into a game project."""

from __future__ import annotations

import argparse
from contextlib import contextmanager, nullcontext
from dataclasses import dataclass
import hashlib
import json
import os
import stat
from pathlib import Path
import tempfile


PACKAGE = Path(__file__).resolve().parents[2]
STATE = ".codex/game-studios-runtime.json"
RUNTIME = ".codex/game-studios"
MANAGED_DIRECTORIES = (
    ".codex/agents",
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
)
CUSTOMIZABLE_REFERENCE = f"{RUNTIME}/docs/technical-preferences.md"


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
    sources = {}
    managed = {"scripts/codex/studio.py", "docs/COLLABORATIVE-DESIGN-PRINCIPLE.md"}
    if with_hooks:
        managed.update(OPTIONAL_HOOKS)
    for directory in MANAGED_DIRECTORIES:
        root = package / directory
        if not root.is_dir():
            raise ValueError(f"Missing package directory: {directory}")
        if directory == ".codex/agents":
            candidates = root.glob("*.toml")
        else:
            candidates = root.rglob("*")
        for source in candidates:
            if source.is_file() and "__pycache__" not in source.parts:
                relative = source.relative_to(package).as_posix()
                sources[relative] = source
                if relative != CUSTOMIZABLE_REFERENCE:
                    managed.add(relative)
    for relative in set(SEED_FILES) | managed:
        sources[relative] = package / relative
    sources[".codex/game-studios-LICENSE"] = package / "LICENSE"
    managed.add(".codex/game-studios-LICENSE")

    return [File(relative, source.read_bytes(), relative in managed) for relative, source in sorted(sources.items())]


def is_project_link(path: Path) -> bool:
    if path.is_symlink():
        return True
    if os.name == "nt" and path.exists():
        return path.lstat().st_reparse_tag == stat.IO_REPARSE_TAG_MOUNT_POINT
    return False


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
    conflicts: list[str]
    preserved: set[str]
    state: dict[str, list[str]]


def plan(project: Path, files: list[File], installed: dict[str, list[str]]) -> Plan:
    changes = []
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
    return Plan(changes, conflicts, preserved, next_state)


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
def project_lock(project: Path):
    key = hashlib.sha256(os.fsencode(os.path.normcase(project))).hexdigest()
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
            raise RuntimeError("Another Game Studios setup is running for this project.") from error
        # Closing the handle releases the lock, including on failure.
        yield


def setup(project: Path, files: list[File], apply: bool) -> int:
    installed = read_state(project)
    result = plan(project, files, installed)
    for relative in sorted(result.preserved):
        print(f"Keep project file (local changes): {relative}")
    additions = sum(current is None for _, current in result.changes)
    updates = len(result.changes) - additions
    print(f"{additions} new files, {updates} updates.")
    if not apply:
        for file, current in result.changes:
            action = "Add" if current is None else "Update"
            print(f"{action}: {file.relative}")
    if result.conflicts:
        for relative in result.conflicts:
            print(f"Conflict: {relative}")
        print("Resolve the listed paths and retry. Existing files were kept.")
        return 1
    if not apply:
        print("Preview complete. Pass --apply to set up this project.")
        return 0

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
        if result.state != pending:
            save_state(project, result.state)
    print("Game Studios runtime is ready. Open a new Codex session for project roles.")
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
        with project_lock(project) if options.apply else nullcontext():
            hooks = options.with_hooks or bool(OPTIONAL_HOOKS.intersection(read_state(project)))
            return setup(project, package_files(PACKAGE, hooks), apply=options.apply)
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
