"""Install the marketplace plugin's supporting files into a game project."""

from __future__ import annotations

import argparse
from contextlib import contextmanager
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import tempfile


PACKAGE = Path(__file__).resolve().parents[2]
STATE = ".codex/game-studios-runtime.json"
MANAGED_DIRECTORIES = (
    ".claude/agents", ".claude/docs", ".claude/engines", ".claude/genres",
    ".claude/hooks", ".claude/rules", ".claude/scripts", ".claude/skills",
    ".codex/agents", "studio-tests",
)
SEED_FILES = (
    "project.yaml", "CLAUDE.md", "design/CLAUDE.md", "design/registry/entities.yaml",
    "docs/CLAUDE.md", "docs/architecture/tr-registry.yaml", "docs/registry/architecture.yaml",
    "production/.gdignore", "production/session-state/.gitkeep", "src/CLAUDE.md",
)
CUSTOMIZABLE_REFERENCE = ".claude/docs/technical-preferences.md"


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
        managed.update({".codex/hooks.json", "scripts/codex/hooks.py"})
    for directory in MANAGED_DIRECTORIES + ("docs/engine-reference",):
        root = package / directory
        if not root.is_dir():
            raise ValueError(f"Missing package directory: {directory}")
        for source in root.rglob("*"):
            if source.is_file() and "__pycache__" not in source.parts:
                relative = source.relative_to(package).as_posix()
                sources[relative] = source
                if directory in MANAGED_DIRECTORIES and relative != CUSTOMIZABLE_REFERENCE:
                    managed.add(relative)
    for relative in set(SEED_FILES) | managed:
        sources[relative] = package / relative
    sources[".codex/game-studios-LICENSE"] = package / "LICENSE"
    managed.add(".codex/game-studios-LICENSE")

    return [File(relative, source.read_bytes(), relative in managed) for relative, source in sorted(sources.items())]


def target_path(project: Path, relative: str) -> Path:
    destination = project / relative
    if destination.is_symlink() or not destination.resolve().is_relative_to(project):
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
    if path.exists():
        return digest(path.read_bytes())
    return None


def plan(project: Path, files: list[File], installed: dict[str, list[str]]) -> tuple[list[tuple[File, str | None]], list[str], dict[str, list[str]]]:
    changes = []
    conflicts = []
    next_state = installed.copy()
    for file in files:
        current = digest_at(target_path(project, file.relative))
        previous = installed.get(file.relative, [])
        desired = file.digest
        if current == desired:
            if previous:
                next_state[file.relative] = [desired]
        elif current is None or (file.managed and current in previous):
            changes.append((file, current))
            if file.managed:
                next_state[file.relative] = [desired]
        elif file.managed:
            conflicts.append(file.relative)
    return changes, conflicts, next_state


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
    changes, conflicts, next_state = plan(project, files, installed)
    if conflicts:
        for relative in conflicts:
            print(f"Conflict: {relative}")
        print("Resolve the listed paths and retry. Existing files were kept.")
        return 1

    additions = sum(current is None for _, current in changes)
    print(f"{additions} new files, {len(changes) - additions} managed updates.")
    if not apply:
        print("Preview complete. Pass --apply to set up this project.")
        return 0

    if changes or next_state != installed:
        # Keep both versions acceptable until every copy completes. A retry can
        # recognize files already written by a partially completed setup.
        pending = installed.copy()
        for file, current in changes:
            if file.managed:
                pending[file.relative] = [digest for digest in (current, file.digest) if digest is not None]
        if pending != installed:
            save_state(project, pending)
        for file, current in changes:
            target = target_path(project, file.relative)
            if digest_at(target) != current:
                raise RuntimeError(f"File changed during setup: {file.relative}")
            replace_file(target, file.content)
        if next_state != pending:
            save_state(project, next_state)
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
        files = package_files(PACKAGE, options.with_hooks)
        if options.apply:
            with project_lock(project):
                return setup(project, files, apply=True)
        return setup(project, files, apply=False)
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
