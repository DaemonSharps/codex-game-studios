"""Initialize a game project with the installed Game Studios plugin."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import tempfile


PACKAGE = Path(__file__).resolve().parents[2]
PROJECT_FILES = (
    "project.yaml",
    "design/AGENTS.md",
    "design/registry/entities.yaml",
    "docs/AGENTS.md",
    "docs/COLLABORATIVE-DESIGN-PRINCIPLE.md",
    "docs/architecture/tr-registry.yaml",
    "docs/registry/architecture.yaml",
    "production/.gdignore",
    "production/session-state/.gitkeep",
    "src/AGENTS.md",
)
PROJECT_TEMPLATES = {
    "AGENTS.md": Path("resources/project-templates/AGENTS.md"),
    ".codex/config.toml": Path("resources/project-templates/codex-config.toml"),
}
OPTIONAL_HOOKS = {
    ".codex/hooks.json": Path("resources/project-templates/codex-hooks.json"),
    "scripts/codex/hooks.py": Path("scripts/codex/hooks.py"),
}
PLAYWRIGHT_CONFIGS = tuple(f"playwright.config.{extension}" for extension in ("ts", "js", "mts", "mjs", "cts", "cjs"))
COMPONENT_FILES = {
    "architecture-registry": {
        "docs/registry/architecture.yaml": "docs/registry/architecture.yaml",
    },
    "godot-parse-check": {
        ".game-studios/scripts/godot-parse-check.gd": "resources/studio/scripts/godot-parse-check.gd",
    },
    "web-playwright": {
        "playwright.config.ts": "resources/studio/engines/web/scaffold/playwright.config.ts",
        ".game-studios/scripts/page-shot.sh": "resources/studio/scripts/page-shot.sh",
    },
}


def package_files(package: Path, with_hooks: bool, component: str | None = None) -> dict[str, Path]:
    if component is not None:
        if with_hooks:
            raise ValueError("Project hooks and a first-use component must be set up separately.")
        try:
            files = COMPONENT_FILES[component]
        except KeyError as error:
            raise ValueError(f"Unknown project component: {component}") from error
        return {relative: package / source for relative, source in files.items()}

    files = PROJECT_FILES
    sources = {relative: package / relative for relative in files}
    sources.update({relative: package / template for relative, template in PROJECT_TEMPLATES.items()})
    if with_hooks:
        sources.update({relative: package / template for relative, template in OPTIONAL_HOOKS.items()})
    return sources


def create_project_file(path: Path, content: bytes) -> bool:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".cgs-", delete=False) as stream:
            temporary_path = Path(stream.name)
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        try:
            if os.name == "nt":
                # Windows rename is atomic and refuses an existing destination.
                os.rename(temporary_path, path)
            else:
                # A hard link publishes the complete temp file without replacing a path.
                os.link(temporary_path, path)
        except FileExistsError:
            return False
        if path.suffix == ".sh":
            try:
                path.chmod(0o755)
            except OSError:
                pass
    except FileExistsError:
        return False
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
    return True


def setup(
    project: Path,
    package: Path,
    *,
    apply: bool,
    with_hooks: bool = False,
    component: str | None = None,
) -> None:
    files = {}
    sources = package_files(package, with_hooks, component)
    if component == "web-playwright" and any(os.path.lexists(project / name) for name in PLAYWRIGHT_CONFIGS):
        sources.pop("playwright.config.ts")
    for relative, source in sorted(sources.items()):
        path = project / relative
        if os.path.lexists(path):
            continue
        if path.parent.resolve() != path.parent:
            raise ValueError(f"Project directory resolves through a link: {path.parent}")
        files[path] = source.read_bytes()

    print(f"{len(files)} new project files.")
    if not apply:
        for path in files:
            print(f"Add: {path.relative_to(project).as_posix()}")
        print("Preview complete. Pass --apply to set up this project.")
        return

    for path, content in files.items():
        create_project_file(path, content)
    print("Game Studios project files are ready.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, type=Path, help="Existing game project root")
    parser.add_argument("--apply", action="store_true", help="Create the planned project files")
    parser.add_argument("--with-hooks", action="store_true", help="Include the optional project hooks")
    parser.add_argument(
        "--component",
        choices=sorted(COMPONENT_FILES),
        help="Create project-local files when a workflow first needs them",
    )
    options = parser.parse_args()
    try:
        if options.component and options.with_hooks:
            parser.error("--component and --with-hooks must be run separately")
        project = options.project.resolve(strict=True)
        if not project.is_dir():
            raise ValueError("Choose an existing game project directory.")
        setup(
            project,
            PACKAGE,
            apply=options.apply,
            with_hooks=options.with_hooks,
            component=options.component,
        )
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"{error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
