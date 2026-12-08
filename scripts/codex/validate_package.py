"""Validate the marketplace entry, Codex skills and project hook template."""

import json
from pathlib import Path
import re
import struct
import sys
from urllib.parse import urlparse

try:
    from .hooks import HOOK_ACTIONS
except ImportError:  # Running the validator as a script from the package root.
    from hooks import HOOK_ACTIONS


ROOT = Path(__file__).resolve().parents[2]
APPROVED_CAPABILITIES = [
    "Prototype browser games",
    "Plan game systems",
    "Implement game features",
    "Review code and test evidence",
    "Prepare game releases",
]
APPROVED_DEFAULT_PROMPTS = [
    "Help me turn my game idea into a playable browser prototype.",
    "I want to start making a game. Help me choose an engine and set up the project.",
    "Review this game project and suggest the next step.",
]


def _required_text(mapping: dict, key: str, label: str, limit: int) -> str:
    value = mapping.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Missing required {label}")
    if len(value) > limit:
        raise ValueError(f"{label} must be {limit} characters or fewer")
    return value


def _contrast_ratio(first: str, second: str) -> float:
    def luminance(color: str) -> float:
        channels = [int(color[index:index + 2], 16) / 255 for index in (1, 3, 5)]
        linear = [channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4
                  for channel in channels]
        return sum(weight * channel for weight, channel in zip((0.2126, 0.7152, 0.0722), linear))

    values = sorted((luminance(first), luminance(second)), reverse=True)
    return (values[0] + 0.05) / (values[1] + 0.05)


def _validate_icon(root: Path, value: str, field: str) -> None:
    if not isinstance(value, str) or not value.startswith("./"):
        raise ValueError(f"{field} must be a relative ./ path")
    path = (root / value[2:]).resolve()
    try:
        path.relative_to(root.resolve())
    except ValueError as error:
        raise ValueError(f"{field} escapes the package") from error
    if not path.is_file():
        raise ValueError(f"Missing icon file for {field}: {value}")
    data = path.read_bytes()
    suffix = path.suffix.lower()
    if suffix == ".png" and data.startswith(b"\x89PNG\r\n\x1a\n") and len(data) >= 24:
        width, height = struct.unpack(">II", data[16:24])
    elif suffix == ".svg":
        text = data.decode("utf-8", errors="replace")
        view_box = re.search(r"viewBox=[\"']\s*[-\d.]+\s+[-\d.]+\s+([\d.]+)\s+([\d.]+)", text)
        if not view_box or float(view_box.group(1)) != float(view_box.group(2)) or float(view_box.group(1)) < 48:
            raise ValueError(f"{field} must be a square icon at least 48 by 48 pixels")
        return
    else:
        raise ValueError(f"{field} must reference a valid PNG or square SVG icon")
    if width != height or width < 48:
        raise ValueError(f"{field} must be a square icon at least 48 by 48 pixels")


def validate_listing(plugin: dict, marketplace: dict, root: Path) -> None:
    """Validate the approved Codex listing fields and their packaged assets."""
    author = plugin.get("author")
    if not isinstance(author, dict) or author.get("name") != "DaemonSharps":
        raise ValueError("author.name must be DaemonSharps")
    interface = plugin.get("interface")
    if not isinstance(interface, dict):
        raise ValueError("Missing required interface listing")
    _required_text(interface, "displayName", "displayName", 30)
    _required_text(interface, "shortDescription", "shortDescription", 30)
    _required_text(interface, "longDescription", "longDescription", 4000)
    if interface.get("developerName") != "DaemonSharps":
        raise ValueError("interface.developerName must be DaemonSharps")
    if interface.get("category") != "Developer Tools":
        raise ValueError("interface.category must be Developer Tools")
    capabilities = interface.get("capabilities")
    if not isinstance(capabilities, list) or not 1 <= len(capabilities) <= 20 or any(
        not isinstance(item, str) or not item.strip() or len(item) > 120 for item in capabilities
    ):
        raise ValueError("interface.capabilities must contain 1 to 20 non-empty labels of 120 characters or fewer")
    if capabilities != APPROVED_CAPABILITIES:
        raise ValueError("interface.capabilities must match the five approved listing capabilities")
    for field, expected in (
        ("websiteURL", "https://github.com/DaemonSharps/codex-game-studios"),
        ("supportURL", "https://github.com/DaemonSharps/codex-game-studios/issues"),
    ):
        value = _required_text(interface, field, field, 1024)
        parsed = urlparse(value)
        if parsed.scheme != "https" or parsed.netloc != "github.com" or value != expected:
            raise ValueError(f"interface.{field} must link to {expected}")
    for field in ("privacyPolicyURL", "termsOfServiceURL"):
        if field in interface:
            value = interface[field]
            parsed = urlparse(value) if isinstance(value, str) else None
            if not parsed or parsed.scheme != "https" or len(value) > 1024:
                raise ValueError(f"interface.{field} must be a valid HTTPS URL of 1024 characters or fewer")
    prompts = interface.get("defaultPrompt")
    if not isinstance(prompts, list) or not 1 <= len(prompts) <= 3 or any(
        not isinstance(prompt, str) or not prompt.strip() or len(prompt) > 128 or "@" in prompt or "\n" in prompt
        for prompt in prompts
    ) or len(set(prompts)) != len(prompts):
        raise ValueError("interface.defaultPrompt must contain 1 to 3 unique prompts of 128 characters or fewer")
    if prompts != APPROVED_DEFAULT_PROMPTS:
        raise ValueError("interface.defaultPrompt must match the three approved listing prompts")
    for field, background in (("brandColor", "#FFFFFF"), ("brandColorDark", "#212121")):
        color = interface.get(field)
        if not isinstance(color, str) or not re.fullmatch(r"#[0-9A-Fa-f]{6}", color):
            raise ValueError(f"interface.{field} must be a six-digit hex color")
        if _contrast_ratio(color, background) < 2:
            raise ValueError(f"interface.{field} has insufficient contrast against {background}")
    _validate_icon(root, interface.get("composerIcon"), "interface.composerIcon")
    _validate_icon(root, interface.get("logo"), "interface.logo")
    entries = [item for item in marketplace.get("plugins", []) if item.get("name") == plugin.get("name")]
    if not entries or any(item.get("category") != "Developer Tools" for item in entries):
        raise ValueError("The marketplace plugin category must be Developer Tools")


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
    validate_listing(plugin, marketplace, ROOT)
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
    print(
        f"Local package checks passed for {plugin['name']} {plugin['version']}: "
        f"{skill_count} skills, {hook_count} hook events. Public catalog approval is separate."
    )


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, ValueError) as error:
        sys.exit(str(error))
