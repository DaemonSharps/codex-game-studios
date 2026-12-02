"""Find effective engine reference pages for a game using the installed plugin."""

import argparse
import sys
from pathlib import Path, PureWindowsPath


REFERENCES = Path(__file__).resolve().parents[2] / "resources" / "engine-reference"
ENGINES = ("godot", "unity", "unreal", "web")


def checked_path(root: Path, relative: Path) -> Path:
    path = root
    for part in relative.parts:
        path = path / part
        if path.is_symlink():
            raise ValueError(f"Unexpected symlink in engine references: {path}")
    return path


def effective_pages(project: Path, engine: str, page: str | None = None) -> list[Path]:
    project = project.resolve(strict=True)
    if not project.is_dir():
        raise ValueError(f"Expected a game project directory: {project}")
    if engine not in ENGINES:
        raise ValueError(f"Unsupported engine: {engine}")
    shared = REFERENCES / engine
    if not shared.is_dir():
        raise ValueError(f"Missing plugin reference directory: {shared}")
    local = checked_path(project, Path(".game-studios", "engine-reference", engine))
    if local.exists() and not local.is_dir():
        raise ValueError(f"Expected a directory: {local}")

    if page is not None:
        relative = Path(page.replace("\\", "/"))
        if (
            PureWindowsPath(page).anchor
            or ".." in relative.parts
            or relative.suffix != ".md"
            or any(c in page for c in "\r\n")
        ):
            raise ValueError(f"Expected a relative Markdown page within {engine}: {page!r}")
        override = checked_path(local, relative)
        selected = override if override.exists() else shared / relative
        if not selected.is_file():
            raise ValueError(f"Missing reference page for {engine}: {relative}")
        return [selected]

    pages = {}
    for directory in (shared, local):
        for path in directory.rglob("*"):
            if path.is_symlink():
                raise ValueError(f"Unexpected symlink in engine references: {path}")
            if path.suffix == ".md" and path.is_file():
                relative = path.relative_to(directory)
                if any(c in str(relative) for c in "\r\n"):
                    raise ValueError(f"Reference name contains a newline: {relative!r}")
                pages[relative] = path
    return [pages[name] for name in sorted(pages)]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, type=Path, help="Game project directory")
    parser.add_argument("engine", type=str.lower, choices=ENGINES)
    parser.add_argument("page", nargs="?", help="Relative page, e.g. modules/physics.md. Omit to list all pages.")
    args = parser.parse_args()
    # Emit one UTF-8 POSIX-style path per line for Git Bash and Unix consumers.
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    try:
        for path in effective_pages(args.project, args.engine, args.page):
            print(path.as_posix())
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
