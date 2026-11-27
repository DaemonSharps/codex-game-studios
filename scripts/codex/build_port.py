"""Generate and check the Codex definitions derived from the upstream studio."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import tempfile
import tomllib

from port_roles import generate_roles
from port_skills import generate_skills


ROOT = Path(__file__).resolve().parents[2]
SKILLS = Path(".agents/skills")
ROLES = Path(".codex/agents")


def generate(source: Path, destination: Path) -> tuple[int, int]:
    skill_count = generate_skills(source, destination)
    role_count = generate_roles(source, destination)

    entries = list((destination / SKILLS).glob("*/SKILL.md"))
    if len(entries) != skill_count:
        raise ValueError(f"Expected {skill_count} generated skills, found {len(entries)}")
    for entry in entries:
        text = entry.read_text(encoding="utf-8")
        _, header, _ = text.split("---", 2)
        fields = {line.split(":", 1)[0] for line in header.splitlines() if ":" in line}
        if not {"name", "description"}.issubset(fields):
            raise ValueError(f"Missing skill fields in {entry}")

    roles = sorted((destination / ROLES).glob("*.toml"))
    if len(roles) != role_count:
        raise ValueError(f"Expected {role_count} generated roles, found {len(roles)}")
    for entry in roles:
        with entry.open("rb") as stream:
            role = tomllib.load(stream)
        if role.get("name") != entry.stem or not role.get("description") or not role.get("developer_instructions"):
            raise ValueError(f"Invalid Codex role: {entry}")
    return skill_count, role_count


def generated_files(root: Path) -> dict[Path, bytes]:
    result = {}
    for directory in (SKILLS, ROLES):
        for path in (root / directory).rglob("*"):
            if not path.is_file():
                continue
            content = path.read_bytes()
            try:
                content.decode("utf-8")
            except UnicodeDecodeError:
                pass
            else:
                # Git can check out text with either platform's newline convention.
                content = content.replace(b"\r\n", b"\n")
            result[path.relative_to(root)] = content
    return result


def check(source: Path, output: Path) -> tuple[int, int]:
    with tempfile.TemporaryDirectory(prefix="codex-game-studios-") as directory:
        scratch = Path(directory)
        counts = generate(source, scratch)
        expected = generated_files(scratch)
    actual = generated_files(output)
    differences = sorted(path for path, content in expected.items() if actual.get(path) != content)
    if differences:
        raise ValueError("Regenerate these Codex definitions: " + ", ".join(path.as_posix() for path in differences))

    with (output / ".codex" / "hooks.json").open(encoding="utf-8") as stream:
        config = json.load(stream)
    if not isinstance(config.get("hooks"), dict):
        raise ValueError("Expected a hooks object in .codex/hooks.json")
    return counts


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path, default=ROOT)
    parser.add_argument("--check", action="store_true", help="Compare generated files without editing the checkout")
    options = parser.parse_args()

    try:
        action = check if options.check else generate
        skills, roles = action(options.source.resolve(), options.output.resolve())
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    label = "Verified" if options.check else "Generated"
    print(f"{label} {skills} Codex skills and {roles} custom agents.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
