"""Validate the marketplace entry, Codex skills and project hook template."""

import json
from pathlib import Path
import re
import sys

try:
    from .hooks import HOOK_ACTIONS
except ImportError:  # Running the validator as a script from the package root.
    from hooks import HOOK_ACTIONS


ROOT = Path(__file__).resolve().parents[2]


def validate_skills(directory: Path) -> int:
    entries = sorted(directory.glob("*/SKILL.md"))
    if not entries:
        raise ValueError(f"No skills found in {directory}")
    nested = [entry for entry in directory.rglob("SKILL.md") if entry.parent.parent != directory]
    if nested:
        raise ValueError(f"Skills must be direct children of {directory}: {nested[0]}")
    for entry in entries:
        text = entry.read_text(encoding="utf-8")
        header = re.match(r"\A---\n(.*?)\n---\n(.*)\Z", text, re.DOTALL)
        if not header or not header[2].strip():
            raise ValueError(f"Missing skill header or instructions in {entry}")
        fields = dict(re.findall(r"^([\w-]+):[ \t]+(.+)$", header[1], re.MULTILINE))
        name = fields.get("name", "").strip().strip("\"'")
        description = fields.get("description", "").strip().strip("\"'")
        if name != entry.parent.name or not description:
            raise ValueError(f"Invalid skill name or description in {entry}")
        validate_skill_links(entry)
        metadata = entry.parent / "agents/openai.yaml"
        if metadata.is_file():
            validate_skill_metadata(metadata)
    return len(entries)


def validate_skill_links(path: Path) -> None:
    """Ensure local Markdown links in a skill resolve from its directory."""
    text = path.read_text(encoding="utf-8")
    for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
        target = target.strip().split("#", 1)[0]
        if not target or re.match(r"^[a-z][a-z0-9+.-]*:", target, re.IGNORECASE):
            continue
        if target.startswith(("/", "\\")):
            continue
        destination = (path.parent / target).resolve()
        try:
            destination.relative_to(ROOT.resolve())
        except ValueError as error:
            raise ValueError(f"Skill link escapes the package in {path}: {target}") from error
        if not destination.exists():
            raise ValueError(f"Broken local skill link in {path}: {target}")


def validate_skill_metadata(path: Path) -> None:
    """Check supported Codex skill metadata without requiring a YAML package."""
    lines = path.read_text(encoding="utf-8").splitlines()
    top_level = {match.group(1) for line in lines if (match := re.match(r"^([a-z][a-z0-9_-]*):\s*", line))}
    if not top_level <= {"interface", "policy"} or "interface" not in top_level:
        raise ValueError(f"Invalid Codex skill metadata sections in {path}")
    sections: dict[str, dict[str, str]] = {section: {} for section in top_level}
    current: str | None = None
    for line in lines:
        if match := re.match(r"^([a-z][a-z0-9_-]*):\s*$", line):
            current = match.group(1)
            continue
        if match := re.match(r"^  ([a-z][a-z0-9_-]*):\s*(.*?)\s*$", line):
            if current is None:
                raise ValueError(f"Metadata field is outside a section in {path}")
            key, value = match.groups()
            if key in sections[current]:
                raise ValueError(f"Duplicate {current}.{key} in {path}")
            sections[current][key] = value.strip().strip("\"'")
    interface = sections["interface"]
    if not {"display_name", "short_description"} <= interface.keys():
        raise ValueError(f"Missing interface.display_name or interface.short_description in {path}")
    if not {"display_name", "short_description"} >= interface.keys():
        raise ValueError(f"Unsupported interface field in {path}")
    if "policy" in sections:
        policy = sections["policy"]
        if set(policy) != {"allow_implicit_invocation"} or policy["allow_implicit_invocation"] not in {"true", "false"}:
            raise ValueError(f"policy must contain only allow_implicit_invocation: true|false in {path}")


def validate_package_commands(skills: Path) -> None:
    context = ROOT / "resources/package-context.md"
    if not context.is_file():
        raise ValueError(f"Missing package context: {context}")
    launcher = '"<studio-package>/scripts/codex/studio.py" --project "<game-root>"'
    copied_launcher = re.compile(r"\bpython(?:3)?\s+['\"]?scripts/codex/studio\.py\b")
    for folder, pattern in ((skills, "*.md"), (ROOT / "resources/studio", "*.md")):
        for document in sorted(folder.rglob(pattern)):
            for number, line in enumerate(document.read_text(encoding="utf-8").splitlines(), start=1):
                if copied_launcher.search(line) or (
                    "<studio-package>/scripts/codex/studio.py" in line and launcher not in line
                ):
                    raise ValueError(f"Use the active package and pass the game root in {document}:{number}")


def validate_hooks(path: Path) -> int:
    hooks = json.loads(path.read_text(encoding="utf-8")).get("hooks")
    if not isinstance(hooks, dict) or hooks.keys() != HOOK_ACTIONS.keys():
        raise ValueError(f"Expected the supported project hook events in {path}")
    for event, action in HOOK_ACTIONS.items():
        handlers = [handler for group in hooks[event] for handler in group["hooks"]]
        for field in ("command", "commandWindows"):
            if not any(
                handler.get("type") == "command"
                and re.search(rf'scripts[/\\]codex[/\\]hooks\.py" {action}$', handler.get(field, ""))
                for handler in handlers
            ):
                raise ValueError(f"Expected {event} to call the {action} handler using {field}")
    return len(HOOK_ACTIONS)


def validate_skill_locations(root: Path) -> None:
    if (root / ".agents/skills").exists():
        raise ValueError("Plugin skills must be packaged under skills/, not .agents/skills/")


def main() -> None:
    marketplace = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text(encoding="utf-8"))
    plugin = json.loads((ROOT / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
    if not any(item["name"] == plugin["name"] and item["source"] == {"source": "local", "path": "./"}
               for item in marketplace["plugins"]):
        raise ValueError("The marketplace must reference the plugin package")
    skills = ROOT / plugin["skills"]
    onboarding = ROOT / plugin["extensions"]["com.openai"]["onboardingSkill"]
    if onboarding.name != "SKILL.md" or onboarding.parent.parent != skills or not onboarding.is_file():
        raise ValueError(f"Invalid onboarding skill path: {onboarding}")
    skill_count = validate_skills(skills)
    validate_package_commands(skills)
    hook_count = validate_hooks(ROOT / "resources/project-templates/codex-hooks.json")
    if (ROOT / ".codex").exists():
        raise ValueError("The plugin package must not contain a root .codex directory")
    validate_skill_locations(ROOT)
    print(f"Verified {plugin['name']} {plugin['version']}: {skill_count} skills, {hook_count} hook events.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, ValueError) as error:
        sys.exit(str(error))
