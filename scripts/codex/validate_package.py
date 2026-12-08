"""Validate the four-skill Codex Game Studios package."""

from __future__ import annotations

import json
from pathlib import Path
import re
import struct
import sys
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
SKILL_NAMES = {"design-game", "create-game", "improve-game", "playtest"}
ENGINE_NAMES = {"web", "godot", "unity", "unreal"}


def validate_icon(root: Path, value: str, field: str) -> None:
    if not isinstance(value, str) or not value.startswith("./"):
        raise ValueError(f"{field} must be a relative ./ path")
    path = (root / value[2:]).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise ValueError(f"Missing or unsafe icon file for {field}: {value}")
    data = path.read_bytes()
    if path.suffix.lower() == ".png" and data.startswith(b"\x89PNG\r\n\x1a\n") and len(data) >= 24:
        width, height = struct.unpack(">II", data[16:24])
    elif path.suffix.lower() == ".svg":
        text = data.decode("utf-8", errors="replace")
        match = re.search(r"viewBox=[\"']\s*[-\d.]+\s+[-\d.]+\s+([\d.]+)\s+([\d.]+)", text)
        if match and float(match.group(1)) == float(match.group(2)) and float(match.group(1)) >= 48:
            return
        raise ValueError(f"{field} must reference a square SVG icon at least 48 by 48")
    else:
        raise ValueError(f"{field} must reference a valid PNG or square SVG icon")
    if width != height or width < 48:
        raise ValueError(f"{field} must reference a square icon at least 48 by 48")


def validate_listing(plugin: dict, marketplace: dict, root: Path) -> None:
    if plugin.get("name") != "codex-game-studios":
        raise ValueError("Invalid plugin name")
    if not isinstance(plugin.get("author"), dict) or plugin["author"].get("name") != "DaemonSharps":
        raise ValueError("author.name must be DaemonSharps")
    interface = plugin.get("interface")
    if not isinstance(interface, dict):
        raise ValueError("Missing plugin interface")
    for key in ("displayName", "shortDescription", "longDescription"):
        value = interface.get(key)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Missing interface.{key}")
    if len(interface["displayName"]) > 30 or len(interface["shortDescription"]) > 30:
        raise ValueError("Plugin display and short descriptions must be 30 characters or fewer")
    if interface.get("developerName") != "DaemonSharps" or interface.get("category") != "Developer Tools":
        raise ValueError("Invalid plugin developer or category")
    capabilities = interface.get("capabilities")
    if not isinstance(capabilities, list) or len(capabilities) != 4 or any(
        not isinstance(item, str) or not item.strip() or len(item) > 120 for item in capabilities
    ):
        raise ValueError("Listing must contain four non-empty user-facing capabilities")
    prompts = interface.get("defaultPrompt")
    if not isinstance(prompts, list) or not 1 <= len(prompts) <= 3 or any(
        not isinstance(prompt, str) or not prompt.strip() or len(prompt) > 128 or "@" in prompt or "\n" in prompt
        for prompt in prompts
    ):
        raise ValueError("interface.defaultPrompt must contain one to three prompts of 128 characters or fewer")
    if len(set(prompts)) != len(prompts):
        raise ValueError("interface.defaultPrompt prompts must be unique")
    for field, expected in (
        ("websiteURL", "https://github.com/DaemonSharps/codex-game-studios"),
        ("supportURL", "https://github.com/DaemonSharps/codex-game-studios/issues"),
    ):
        value = interface.get(field)
        parsed = urlparse(value) if isinstance(value, str) else None
        if not parsed or parsed.scheme != "https" or parsed.netloc != "github.com" or value != expected:
            raise ValueError(f"interface.{field} must link to {expected}")
    for field in ("brandColor", "brandColorDark"):
        if not isinstance(interface.get(field), str) or not re.fullmatch(r"#[0-9A-Fa-f]{6}", interface[field]):
            raise ValueError(f"interface.{field} must be a six-digit hex color")
    for field in ("composerIcon", "logo"):
        validate_icon(root, interface.get(field), field)
    plugins = marketplace.get("plugins", [])
    if not any(item.get("name") == plugin["name"] and item.get("source") == {"source": "local", "path": "./"} for item in plugins):
        raise ValueError("The marketplace must reference the local plugin package")


def validate_skill_links(document: Path, root: Path) -> None:
    text = document.read_text(encoding="utf-8-sig")
    for target in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", text):
        if "://" in target or target.startswith("mailto:"):
            continue
        resolved = (document.parent / target).resolve()
        if not resolved.is_relative_to(root.resolve()) or not resolved.exists():
            raise ValueError(f"Broken local skill link in {document}: {target}")


def validate_package(root: Path) -> int:
    plugin = json.loads((root / ".codex-plugin/plugin.json").read_text(encoding="utf-8-sig"))
    marketplace = json.loads((root / ".agents/plugins/marketplace.json").read_text(encoding="utf-8-sig"))
    validate_listing(plugin, marketplace, root)
    if plugin.get("skills") != "./skills/":
        raise ValueError("Plugin must package skills from ./skills/")
    if (root / ".agents/skills").exists():
        raise ValueError("Hidden legacy skill locations must not ship")
    skill_root = root / "skills"
    actual = {p.name for p in skill_root.iterdir() if p.is_dir()}
    if actual != SKILL_NAMES:
        raise ValueError(f"Expected exactly {sorted(SKILL_NAMES)} under skills/, found {sorted(actual)}")
    for name in sorted(SKILL_NAMES):
        document = skill_root / name / "SKILL.md"
        if not document.is_file():
            raise ValueError(f"Missing {document}")
        text = document.read_text(encoding="utf-8-sig")
        match = re.match(r"^---\s*\nname:\s*([a-z0-9-]+)\s*\ndescription:\s*(.+?)\s*\n---\s*\n", text, re.S)
        if not match or match.group(1) != name:
            raise ValueError(f"Invalid skill frontmatter: {document}")
        validate_skill_links(document, root)
    onboarding = plugin.get("extensions", {}).get("com.openai", {}).get("onboardingSkill")
    if onboarding != "./skills/create-game/SKILL.md":
        raise ValueError("Onboarding must point to create-game")
    engine_root = root / "resources/studio/engines"
    engines = {p.name for p in engine_root.iterdir() if p.is_dir()}
    if engines != ENGINE_NAMES:
        raise ValueError(f"Expected Web, Godot, Unity, and Unreal resources; found {sorted(engines)}")
    for engine in ENGINE_NAMES - {"web"}:
        if not (engine_root / engine / "game-workflows.md").is_file():
            raise ValueError(f"Missing {engine} game workflow")
    specs = list((root / "resources/studio/studio-tests/skills").rglob("*.md"))
    if len(specs) != 4:
        raise ValueError(f"Expected four behavior specs, found {len(specs)}")
    if (root / "resources/project-templates/codex-hooks.json").exists() or (root / "scripts/codex/hooks.py").exists():
        raise ValueError("Project hooks must not ship in the four-skill package")
    for obsolete in ("resolve-config", "studio_config.py", "yaml-helper.sh"):
        for path in (root / "scripts/codex", root / "resources/studio"):
            if any(obsolete in item.name for item in path.rglob("*")):
                raise ValueError(f"Obsolete package configuration artifact found: {obsolete}")
    return len(actual)


def main() -> None:
    count = validate_package(ROOT)
    plugin = json.loads((ROOT / ".codex-plugin/plugin.json").read_text(encoding="utf-8-sig"))
    print(f"Local package checks passed for {plugin['name']} {plugin.get('version')}: exactly {count} skills and four engines.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, ValueError) as error:
        sys.exit(str(error))
