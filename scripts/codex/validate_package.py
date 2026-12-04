"""Validate the marketplace entry, native skill packages and Codex role definitions."""

import json
from pathlib import Path
import re
import sys
import tomllib

from hooks import HOOK_ACTIONS


ROOT = Path(__file__).resolve().parents[2]


def validate_skills(directory: Path) -> int:
    entries = sorted(directory.glob("*/SKILL.md"))
    if not entries:
        raise ValueError(f"No skills found in {directory}")
    for entry in entries:
        text = entry.read_text(encoding="utf-8")
        header = re.match(r"\A---\n(.*?)\n---\n(.*)\Z", text, re.DOTALL)
        if not header or not header[2].strip():
            raise ValueError(f"Missing skill header or instructions in {entry}")
        fields = dict(re.findall(r"^([\w-]+):[ \t]+(.+)$", header[1], re.MULTILINE))
        if fields.get("name") != entry.parent.name or not fields.get("description", "").strip():
            raise ValueError(f"Invalid skill name or description in {entry}")
    return len(entries)


def validate_package_commands(skills: Path) -> None:
    context = ROOT / "resources/package-context.md"
    if not context.is_file():
        raise ValueError(f"Missing package context: {context}")
    launcher = '"<studio-package>/scripts/codex/studio.py" --project "<game-root>"'
    copied_launcher = re.compile(r"\bpython(?:3)?\s+['\"]?scripts/codex/studio\.py\b")
    for folder, pattern in ((skills, "*.md"), (ROOT / ".codex/game-studios", "*.md"), (ROOT / ".codex/agents", "*.toml")):
        for document in sorted(folder.rglob(pattern)):
            for number, line in enumerate(document.read_text(encoding="utf-8").splitlines(), start=1):
                if copied_launcher.search(line) or (
                    "<studio-package>/scripts/codex/studio.py" in line and launcher not in line
                ):
                    raise ValueError(f"Use the active package and pass the game root in {document}:{number}")


def validate_roles(directory: Path) -> int:
    entries = sorted(directory.glob("*.toml"))
    if not entries:
        raise ValueError(f"No custom agents found in {directory}")
    for entry in entries:
        with entry.open("rb") as stream:
            role = tomllib.load(stream)
        if role.get("name") != entry.stem:
            raise ValueError(f"Role name must match the filename in {entry}")
        for key in ("description", "developer_instructions"):
            if not isinstance(role.get(key), str) or not role[key].strip():
                raise ValueError(f"Missing {key} in {entry}")
    return len(entries)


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
    role_count = validate_roles(ROOT / ".codex/agents")
    hook_count = validate_hooks(ROOT / ".codex/hooks.json")
    print(f"Verified {plugin['name']} {plugin['version']}: {skill_count} skills, {role_count} roles, {hook_count} hook events.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, ValueError) as error:
        sys.exit(str(error))
