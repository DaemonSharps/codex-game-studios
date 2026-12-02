"""Install the marketplace plugin's supporting files into a game project."""

from __future__ import annotations

import argparse
import errno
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
OLD_REFERENCES = Path("docs/engine-reference")
PROJECT_REFERENCES = Path(".game-studios/engine-reference")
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


def project_tree(directory: Path):
    for base, directories, files in os.walk(directory):
        links = [name for name in directories if is_project_link(Path(base) / name)]
        directories[:] = [name for name in directories if name not in links]
        yield Path(base), directories, files + links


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


@dataclass(frozen=True)
class PreviousRelease:
    roots: tuple[Path, ...]
    # Old path -> (published digest, destination to review for customizations).
    retired_seeds: dict[str, tuple[str, str]]
    defaults: dict[str, str]
    signatures: set[str]


def release_signature(relative: str, checksum: str) -> str:
    # Bind the original project-relative pathname AND its normalized content
    # hash, so a modified local manifest cannot select arbitrary files to erase.
    return hashlib.sha256(f"{relative}\0{checksum}".encode("utf-8")).hexdigest()


def read_v01_index() -> dict:
    path = Path(__file__).with_name("v0.1-release.json")
    return json.loads(path.read_text(encoding="utf-8"))


def previous_release(installed: dict[str, list[str]]) -> PreviousRelease:
    # v0.1 tracked managed files but omitted customizable defaults. Recover the
    # actual installation paths from its manifest and match its published hashes.
    empty = PreviousRelease((), {}, {}, set())
    markers = [
        relative for relative in installed
        if Path(relative).parts[1:] == ("docs", "config-resolution.md")
    ]
    if not markers:
        return empty
    index = read_v01_index()
    signatures = set(index["managed_signatures"])
    roots = [
        Path(relative).parent.parent for relative in markers
        if index["runtime_marker"] in installed[relative]
        and release_signature(relative, index["runtime_marker"]) in signatures
    ]
    if len(roots) != 1:
        return empty
    runtime = roots[0]
    preferences = (runtime / "docs/technical-preferences.md").as_posix()
    retired = {preferences: (index["preferences"], CUSTOMIZABLE_REFERENCE)}
    tests = Path("studio-tests")
    for relative, hashes in installed.items():
        path = Path(relative)
        if (
            path.parent == tests and index["test_instructions"] in hashes
            and release_signature(relative, index["test_instructions"]) in signatures
        ):
            for directory, checksum in index["instructions"].items():
                source = (Path(directory) / path.name).as_posix()
                destination = (Path(directory) / "AGENTS.md").as_posix()
                retired[source] = (checksum, destination)
            break
    return PreviousRelease((runtime, tests), retired, index["defaults"], signatures)


@dataclass(frozen=True)
class ReferenceMove:
    source: str
    destination: str
    content: bytes


@dataclass
class Plan:
    changes: list[tuple[File, str | None]]
    removals: dict[str, str]
    directories: set[Path]
    conflicts: list[str]
    preserved: set[str]
    state: dict[str, list[str]]
    moves: list[ReferenceMove]


def migrate_reference_plan(project: Path, installed: dict[str, list[str]], legacy: PreviousRelease, result: Plan) -> None:
    if not installed:
        return
    tracked = {relative for relative in installed if Path(relative).is_relative_to(OLD_REFERENCES)}
    index = json.loads(Path(__file__).with_name("v0.2-engine-reference.json").read_text(encoding="utf-8"))
    native_install = any(
        checksum in installed.get(relative, []) for relative, checksum in index["runtime_marker"].items()
    )
    if not (legacy.roots or native_install or tracked):
        return
    old_defaults = {
        relative: checksum for relative, checksum in read_v01_index()["defaults"].items()
        if Path(relative).is_relative_to(OLD_REFERENCES)
    }
    native_defaults = {**old_defaults, **index["changed_defaults"]}
    owned = {
        relative for relative in tracked if relative in native_defaults
        and native_defaults[relative] in installed[relative]
    }
    if not (legacy.roots or native_install or owned):
        return

    # v0.1 did not record its reference seeds. v0.2 recorded seeds it
    # installed, but could inherit untouched defaults from an upgrade.
    for relative, native_digest in native_defaults.items():
        result.state.pop(relative, None)
        result.preserved.discard(relative)
        source = target_path(project, relative)
        for parent in Path(relative).parents:
            if parent.is_relative_to(OLD_REFERENCES):
                result.directories.add(parent)
        if not source.exists():
            continue
        if not source.is_file():
            result.conflicts.append(relative)
            continue
        content = source.read_bytes()
        checksum = digest(content)
        if checksum in (old_defaults.get(relative), native_digest):
            result.removals[relative] = checksum
        elif legacy.roots or relative in owned:
            suffix = Path(relative).relative_to(OLD_REFERENCES)
            destination = (PROJECT_REFERENCES / suffix).as_posix()
            target = target_path(project, destination)
            if target.exists() and (not target.is_file() or target.read_bytes() != content):
                result.conflicts.append(f"{relative} -> {destination}")
            else:
                result.moves.append(ReferenceMove(relative, destination, content))
        else:
            result.preserved.add(relative)

    old_root = target_path(project, OLD_REFERENCES.as_posix())
    for base, _, names in project_tree(old_root):
        for name in names:
            relative = (base / name).relative_to(project).as_posix()
            if relative not in native_defaults:
                result.preserved.add(relative)
    for relative in SEED_FILES:
        if Path(relative).name == "AGENTS.md" and relative not in result.state:
            path = target_path(project, relative)
            if path.is_file() and b"docs/engine-reference" in path.read_bytes():
                result.preserved.add(relative)


def plan(project: Path, files: list[File], installed: dict[str, list[str]], legacy: PreviousRelease) -> Plan:
    changes = []
    removals = {}
    conflicts = []
    preserved = set()
    next_state = installed.copy()
    for file in files:
        current = digest_at(target_path(project, file.relative))
        previous = installed.get(file.relative, [])
        default = legacy.defaults.get(file.relative)
        desired = file.digest
        if current == desired:
            if previous:
                next_state[file.relative] = [desired]
        elif current is None or current in previous or current == default:
            changes.append((file, current))
            next_state[file.relative] = [desired]
        elif file.managed:
            conflicts.append(file.relative)
        elif previous or default:
            preserved.add(file.relative)

    retired = {}
    for relative, hashes in installed.items():
        if any(Path(relative).is_relative_to(root) for root in legacy.roots):
            approved = [value for value in hashes if release_signature(relative, value) in legacy.signatures]
            if approved:
                retired[relative] = approved
    retired.update({relative: [checksum] for relative, (checksum, _) in legacy.retired_seeds.items()})
    directories = set()
    for relative, hashes in retired.items():
        for parent in Path(relative).parents:
            if any(parent.is_relative_to(root) for root in legacy.roots):
                directories.add(parent)
        current = digest_at(target_path(project, relative))
        if current is not None:
            if current in hashes:
                removals[relative] = current
            else:
                preserved.add(relative)
        next_state.pop(relative, None)

    # A previous runtime may share its directories with an unrelated tool or
    # with a game's own additions. Display leftovers and never recurse to delete.
    for root in legacy.roots:
        directory = target_path(project, root.as_posix())
        for base, subdirs, names in project_tree(directory):
            base_relative = base.relative_to(project)
            if not names and not subdirs and base_relative not in directories:
                preserved.add(f"{base_relative.as_posix()}/")
            for name in names:
                relative = (base / name).relative_to(project).as_posix()
                if relative not in removals:
                    preserved.add(relative)
    desired_paths = {file.relative for file in files}
    preserved.update(installed.keys() - retired.keys() - desired_paths)
    result = Plan(changes, removals, directories, conflicts, preserved, next_state, [])
    migrate_reference_plan(project, installed, legacy, result)
    return result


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


def relocate_reference(project: Path, move: ReferenceMove) -> None:
    source = target_path(project, move.source)
    destination = target_path(project, move.destination)
    if source.read_bytes() != move.content:
        raise RuntimeError(f"File changed during setup: {move.source}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not destination.exists():
        descriptor, name = tempfile.mkstemp(dir=destination.parent)
        temporary = Path(name)
        try:
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(move.content)
            if os.name == "nt":
                # Windows rename is atomic and refuses to replace an existing file.
                os.rename(temporary, destination)
            else:
                temporary.chmod(source.stat().st_mode & 0o777)
                try:
                    os.link(temporary, destination)
                except OSError as error:
                    if error.errno not in {errno.EOPNOTSUPP, errno.EPERM, errno.ENOSYS, errno.EACCES}:
                        raise
                    # Some removable media do not support hard links. Exclusive
                    # creation still preserves both an existing override and the
                    # original. A partial write can never trigger source removal.
                    with destination.open("xb") as output:
                        output.write(move.content)
        except FileExistsError:
            pass
        finally:
            temporary.unlink(missing_ok=True)
    source = target_path(project, move.source)
    destination = target_path(project, move.destination)
    if destination.read_bytes() != move.content or source.read_bytes() != move.content:
        raise RuntimeError(f"Reference changed during setup: {move.source} -> {move.destination}")
    source.unlink()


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
    legacy = previous_release(installed)
    result = plan(project, files, installed, legacy)
    for relative in sorted(result.preserved):
        if relative in legacy.retired_seeds:
            _, destination = legacy.retired_seeds[relative]
            print(f"Keep project file: {relative} (merge local instructions or preferences into {destination})")
        elif relative in SEED_FILES and Path(relative).name == "AGENTS.md":
            guide = target_path(project, relative)
            if guide.is_file() and b"docs/engine-reference" in guide.read_bytes():
                print(f"Keep project instructions: {relative} (update engine reference paths using $setup-engine reference)")
            else:
                print(f"Keep project instructions: {relative}")
        else:
            print(f"Keep project file (review local customizations): {relative}")
    additions = sum(current is None for _, current in result.changes)
    updates = len(result.changes) - additions
    print(f"{additions} new files, {updates} updates, {len(result.removals)} obsolete distribution files to remove.")
    for move in result.moves:
        print(f"Move project reference: {move.source} -> {move.destination}")
    if not apply:
        for file, current in result.changes:
            action = "Add" if current is None else "Update"
            print(f"{action}: {file.relative}")
        for relative in sorted(result.removals):
            print(f"Remove: {relative}")
    if result.conflicts:
        for relative in result.conflicts:
            print(f"Conflict: {relative}")
        print("Resolve the listed paths and retry. Existing files were kept.")
        return 1
    if not apply:
        print("Preview complete. Pass --apply to set up this project.")
        return 0

    if result.changes or result.removals or result.moves or result.state != installed:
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
        for move in result.moves:
            relocate_reference(project, move)
        for relative, checksum in result.removals.items():
            target = target_path(project, relative)
            if digest_at(target) != checksum:
                raise RuntimeError(f"File changed during setup: {relative}")
            target.unlink()
        for directory in sorted(result.directories, key=lambda path: len(path.parts), reverse=True):
            target = target_path(project, directory.as_posix())
            if target.is_dir() and not any(target.iterdir()):
                target.rmdir()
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
