"""Convert Claude Code Game Studios role prompts to native Codex subagents.

The converter intentionally translates identity and instructions, not execution
permissions. Codex custom agents inherit the parent's sandbox, approval policy,
MCP servers, and available skills, so Claude's tools/disallowedTools/isolation/
memory/maxTurns/skills fields cannot be copied as if they enforced the same
boundaries. Claude model labels are recorded for review but left unmapped because
there is no defensible one-to-one model equivalence.
"""

from __future__ import annotations

import json
import re
from pathlib import Path


_FIELD = re.compile(r"^([A-Za-z_][A-Za-z0-9_-]*):(?:\s*(.*))?$")
def _parse_frontmatter(text: str, path: Path) -> tuple[dict[str, str], str]:
    """Read the simple scalar YAML frontmatter used by upstream role files."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError(f"{path}: expected YAML frontmatter opening delimiter")

    closing = next((i for i, line in enumerate(lines[1:], start=1) if line.strip() == "---"), None)
    if closing is None:
        raise ValueError(f"{path}: missing YAML frontmatter closing delimiter")

    metadata: dict[str, str] = {}
    for line in lines[1:closing]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        match = _FIELD.match(line)
        if not match:
            # Fields not used for Codex may be compound YAML. Their original
            # meaning is documented in the generated migration note instead.
            continue
        key, raw_value = match.groups()
        value = (raw_value or "").strip()
        if value.startswith('"'):
            try:
                parsed = json.loads(value)
            except json.JSONDecodeError as error:
                raise ValueError(f"{path}: invalid quoted value for {key}: {error}") from error
            if not isinstance(parsed, str):
                continue
            value = parsed
        elif value.startswith("'") and value.endswith("'"):
            value = value[1:-1].replace("''", "'")
        else:
            value = re.sub(r"\s+#.*$", "", value).strip()
        metadata[key] = value

    body = "\n".join(lines[closing + 1 :]).strip()
    if not metadata.get("name"):
        raise ValueError(f"{path}: missing required role field `name`")
    if not metadata.get("description"):
        raise ValueError(f"{path}: missing required role field `description`")
    if not body:
        raise ValueError(f"{path}: role body is empty")
    return metadata, body


def _toml_string(value: str) -> str:
    """Encode a TOML basic string with JSON-compatible escapes."""
    return json.dumps(value, ensure_ascii=False)


def _toml_multiline(value: str) -> str:
    """Render readable TOML multiline basic string without changing its value."""
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return '\"\"\"\n' + escaped + '\"\"\"'


def _flow_list(value: str) -> list[str]:
    """Parse the simple inline YAML lists used for per-role skill names."""
    if not (value.startswith("[") and value.endswith("]")):
        return []
    return [item.strip().strip("\"'") for item in value[1:-1].split(",") if item.strip()]


def generate_roles(source_root: Path, destination_root: Path) -> int:
    """Generate `.codex/agents/*.toml` from `.claude/agents/*.md`.

    Args:
        source_root: Upstream repository root containing `.claude/agents/`.
        destination_root: Codex project root; generated files go under
            `.codex/agents/`.

    Returns:
        Number of role TOML files generated.

    Raises:
        FileNotFoundError: The source agent directory is absent or empty.
        ValueError: A source role is malformed, duplicates a name, or uses an
            unsafe Codex agent name.
    """
    source_dir = Path(source_root) / ".claude" / "agents"
    sources = sorted(source_dir.glob("*.md"))
    if not sources:
        raise FileNotFoundError(f"No role markdown files found under {source_dir}")

    output_dir = Path(destination_root) / ".codex" / "agents"
    output_dir.mkdir(parents=True, exist_ok=True)
    source_skill_dir = Path(source_root) / ".claude" / "skills"
    known_skills = {path.name for path in source_skill_dir.iterdir() if path.is_dir()} if source_skill_dir.is_dir() else set()
    seen_names: set[str] = set()

    for source in sources:
        metadata, body = _parse_frontmatter(source.read_text(encoding="utf-8"), source)
        name = metadata["name"]
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", name):
            raise ValueError(f"{source}: unsafe custom agent name {name!r}")
        if name in seen_names:
            raise ValueError(f"{source}: duplicate custom agent name {name!r}")
        seen_names.add(name)

        source_model = metadata.get("model", "inherit")
        source_skills = [skill for skill in _flow_list(metadata.get("skills", "")) if skill in known_skills]
        body = re.sub(
            r"(?<![\w/])/([a-z][a-z0-9-]*)(?![\w/-])",
            lambda match: "$" + match.group(1) if match.group(1) in known_skills else match.group(0),
            body,
        )
        migration_guidance = []
        if source_skills:
            names = ", ".join(f"`${skill}`" for skill in source_skills)
            migration_guidance.append(
                f"Upstream preloaded these project skills: {names}. Codex skills are inherited from the parent session; invoke the named skill when relevant and available."
            )
        source_disallowed = [tool.strip() for tool in metadata.get("disallowedTools", "").split(",") if tool.strip()]
        if source_disallowed:
            migration_guidance.append(
                "Upstream excluded these tools: " + ", ".join(source_disallowed) + ". This is retained as role guidance only; Codex custom-agent instructions do not enforce per-role tool denial. Avoid those tool actions unless the parent agent explicitly assigns them."
            )
        migrated_instructions = (
            body
            + "\n\n"
            + (" ".join(migration_guidance) + "\n\n" if migration_guidance else "")
            + "Codex port note: this custom agent inherits the parent session's "
            + "permissions, sandbox, MCP servers, and available skills. The "
            + "source Claude `tools`, `isolation`, `memory`, "
            + "`maxTurns`, and any unlisted `skills` metadata is not a Codex permission or "
            + "capability boundary. Its source model label `"
            + source_model
            + "` is retained in this file's comment and intentionally has no "
            + "automatic Codex model mapping; the role inherits the parent model."
        )

        toml = (
            f"# Converted from .claude/agents/{source.name}.\n"
            f"# Original Claude model label: {source_model}\n"
            f"name = {_toml_string(name)}\n"
            f"description = {_toml_string(metadata['description'])}\n"
            f"developer_instructions = {_toml_multiline(migrated_instructions)}\n"
        )
        (output_dir / f"{name}.toml").write_text(toml, encoding="utf-8", newline="\n")

    return len(sources)
