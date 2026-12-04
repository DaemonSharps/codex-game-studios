"""Resolve Codex Game Studios project settings without a shell dependency."""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


LOCAL_SETTINGS = {
    "modes.review_mode",
    "modes.automation",
    "modes.automation_always_ask",
    "team.size",
    *(f"testing.strict.{kind}" for kind in ("logic", "integration", "visual", "ui", "config")),
    "performance.enforce",
    "features.session_state",
    "features.token_budget_warn_at",
    "features.read_guard",
    "features.read_guard_kb",
    "updates.check",
}
METADATA_KEYS = {"schema_version"}
METADATA_PREFIXES = ("framework.",)
LEGACY_FILES = {
    "modes.review_mode": "production/review-mode.txt",
    "project.stage": "production/stage.txt",
}
DEFAULTS = {
    "modes.automation": "collaborative",
    "modes.rigor": "minimal",
    "performance.enforce": "warn",
}
RIGOR = {
    "minimal": {
        "modes.workflow": "minimal",
        "docs.density": "terse",
        "qa.level": "minimal",
        "modes.story_granularity": "coarse",
        "modes.review_mode": "solo",
        "team.size": "individual",
    },
    "standard": {
        "modes.workflow": "standard",
        "docs.density": "balanced",
        "qa.level": "standard",
        "modes.story_granularity": "balanced",
        "modes.review_mode": "lean",
        "team.size": "individual",
    },
    "full": {
        "modes.workflow": "full",
        "docs.density": "thorough",
        "qa.level": "full",
        "modes.story_granularity": "fine",
        "modes.review_mode": "full",
        "team.size": "studio",
    },
}
ENUMS = {
    "modes.review_mode": "full|lean|solo",
    "modes.rigor": "minimal|standard|full",
    "modes.workflow": "minimal|standard|full",
    "modes.automation": "collaborative|guided|autonomous",
    "modes.story_granularity": "coarse|balanced|fine",
    "docs.density": "terse|balanced|thorough",
    "qa.level": "minimal|standard|full",
    "team.size": "individual|small|studio",
    "performance.enforce": "warn|block|off",
    "platform.cert_tier": "none|itch|steam|console",
    "accessibility.target": "none|standard|aaa",
    "engine.name": "Godot|Unity|Unreal|Web",
    "project.stage": "Concept|Systems Design|Technical Setup|Pre-Production|Production|Polish|Release",
    "project.goal": "jam|learn|hobby|portfolio|sell|early_access|publisher|mobile|other",
    "testing.strict": "true|false",
    **{f"testing.strict.{kind}": "true|false" for kind in ("logic", "integration", "visual", "ui", "config")},
    "features.session_state": "on|off",
    "features.read_guard": "on|off|true|false",
    "platform.online": "true|false",
    "workflow_overrides.edge_cases": "true|false",
    "workflow_overrides.tuning_knobs": "true|false",
    "workflow_overrides.art_bible_strict": "true|false",
    "updates.check": "true|false",
}
CONFIG_LABELS = (
    ("modes.rigor", "rigor"),
    ("modes.review_mode", "review_mode"),
    ("modes.automation", "automation"),
    ("modes.workflow", "workflow"),
    ("docs.density", "docs.density"),
    ("modes.story_granularity", "story_granularity"),
    ("qa.level", "qa.level"),
    ("team.size", "team.size"),
    ("project.stage", "project.stage"),
)
TEST_KINDS = ("logic", "integration", "visual", "ui", "config")
ALWAYS_ASK_KEY = "modes.automation_always_ask"
ALWAYS_ASK_DEFAULT = ["scope_changes", "file_deletions", "schema_changes"]
TESTING_LABEL = "testing.strict:"
DERIVED_KEYS = {"gate_level", "engine_values", "specialists", "review_gate", "input_methods", "perf_budgets", "engine_row"}
TECHNICAL_PREFERENCES = ".codex/game-studios/docs/technical-preferences.md"
RESERVED_ROOTS = {".codex", ".agents", ".game-studios", ".git", "production", "design", "docs", "studio-tests", "prototypes"}


@dataclass
class ParsedYaml:
    data: dict[str, Any] = field(default_factory=dict)
    leaf_lines: dict[str, int] = field(default_factory=dict)
    tab_lines: list[int] = field(default_factory=list)
    duplicates: list[tuple[str, list[tuple[int, str]]]] = field(default_factory=list)
    malformed_lines: list[int] = field(default_factory=list)


def _quote_end(value: str, start: int = 0) -> int | None:
    quote = value[start]
    index = start + 1
    while index < len(value):
        character = value[index]
        if quote == '"' and character == "\\":
            index += 2
        elif character == quote:
            if quote == '"' or value[index + 1:index + 2] != quote:
                return index
            index += 2
        else:
            index += 1
    return None


def _unquoted_characters(text: str, separators: str = "") -> Iterator[tuple[int, str]]:
    previous = ""
    index = 0
    while index < len(text):
        character = text[index]
        if character in ("'", '"') and (not previous or previous in separators):
            closing = _quote_end(text, index)
            if closing is None:
                return
            index = closing
        else:
            yield index, character
        if not character.isspace():
            previous = character
        index += 1


def _strip_comment(value: str) -> str:
    separators = "[{,:" if value.lstrip().startswith(("[", "{")) else ""
    for index, character in _unquoted_characters(value, separators):
        if character == "#" and (index == 0 or value[index - 1].isspace()):
            return value[:index].rstrip()
    return value.rstrip()


def _split_inline(value: str) -> list[str]:
    parts: list[str] = []
    start = 0
    depth = 0
    for index, character in _unquoted_characters(value, "[{,:"):
        if character in "[{":
            depth += 1
        elif character in "]}":
            depth -= 1
        elif character == "," and depth == 0:
            parts.append(value[start:index].strip())
            start = index + 1
    tail = value[start:].strip()
    if tail:
        parts.append(tail)
    return parts


def _merge_flow_mapping(
    target: dict[str, Any],
    updates: dict[str, Any],
    path: str,
    line: int,
    duplicates: dict[str, list[tuple[int, str]]] | None,
) -> None:
    for key, value in updates.items():
        if key.startswith("\x00line:"):
            continue
        child_path = f"{path}.{key}" if path else key
        line_key = f"\x00line:{key}"
        previous = target.get(key)
        if duplicates is not None and key in target:
            previous_line = int(target.get(line_key, line))
            previous_entry = (previous_line, "map" if isinstance(previous, dict) else "value")
            occurrences = duplicates.setdefault(child_path, [previous_entry])
            if previous_line < occurrences[0][0]:
                occurrences.insert(0, previous_entry)
            if previous_line == line or occurrences[-1][0] != line:
                occurrences.append((line, "map" if isinstance(value, dict) else "value"))
        if isinstance(value, dict):
            merged = previous if isinstance(previous, dict) else {}
            _merge_flow_mapping(merged, value, child_path, line, duplicates)
            target[key] = merged
        else:
            target[key] = value
        target[line_key] = line


def _scalar(value: str, *, path: str = "", line: int = 0, duplicates: dict[str, list[tuple[int, str]]] | None = None) -> Any:
    value = _strip_comment(value.strip())
    if value[:1] == "'" and value.endswith("'"):
        return value[1:-1].replace("''", "'")
    if value[:1] == '"' and value.endswith('"'):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return value[1:-1]
    if value.startswith("[") and value.endswith("]"):
        return [_scalar(part) for part in _split_inline(value[1:-1])]
    if value.startswith("{") and value.endswith("}"):
        result: dict[str, Any] = {}
        for part in _split_inline(value[1:-1]):
            pair = _key_value(part)
            if pair is None:
                continue
            key, item = pair
            child_path = f"{path}.{key}" if path else key
            parsed = _scalar(item, path=child_path, line=line, duplicates=duplicates)
            _merge_flow_mapping(result, {key: parsed}, path, line, duplicates)
        return result
    return value


def _key_value(text: str, *, separated: bool = False) -> tuple[str, str] | None:
    for index, character in _unquoted_characters(text):
        if character == "#" and (index == 0 or text[index - 1].isspace()):
            return None
        if character == ":":
            if separated and index + 1 < len(text) and not text[index + 1].isspace():
                continue
            key = text[:index].strip()
            if key and not any(mark in key for mark in "{}[]"):
                return str(_scalar(key)), text[index + 1 :].strip()
            return None
    return None


def _continue_quoted_value(value: str, lines: list[str], start: int, indent: int) -> tuple[str, int]:
    if not value.startswith(('"', "'")) or _quote_end(value) is not None:
        return value, start
    double_quoted = value.startswith('"')
    assembled = value.rstrip()
    blanks = 0
    for index in range(start, len(lines)):
        raw = lines[index]
        next_value = raw.strip()
        if not next_value:
            blanks += 1
            continue
        if len(raw) - len(raw.lstrip(" ")) <= indent:
            break
        trailing_slashes = len(assembled) - len(assembled.rstrip("\\"))
        if double_quoted and trailing_slashes % 2:
            assembled = assembled[:-1] + r"\n" * blanks
        elif blanks:
            assembled += (r"\n" if double_quoted else "\n") * blanks
        else:
            assembled += " "
        assembled += next_value
        if _quote_end(assembled) is not None:
            return assembled, index + 1
        blanks = 0
    return value, start


def _block_scalar(lines: list[str], parent_indent: int, style: str, marker: str, final_break: bool) -> str:
    explicit = marker.strip("+-")
    indent = parent_indent + int(explicit) if explicit else min(
        (len(line) - len(line.lstrip(" ")) for line in lines if line.strip()),
        default=parent_indent + 1,
    )
    content = [line[indent:] for line in lines]
    suffix = "\n" if final_break else ""
    value = "\n".join(content) + suffix
    occupied = [index for index, line in enumerate(content) if line]
    if style == ">" and occupied:
        first, last = occupied[0], occupied[-1]
        folded = ["\n" * first, content[first]]
        for before, after in zip(occupied, occupied[1:]):
            gap = after - before - 1
            more_indented = content[before].startswith((" ", "\t")) or content[after].startswith((" ", "\t"))
            breaks = gap + int(more_indented)
            folded.extend(("\n" * breaks if breaks else " ", content[after]))
        value = "".join(folded) + "\n" * (len(content) - last - 1) + suffix
    if "+" in marker:
        return value
    clipped = value.rstrip("\n")
    return clipped + ("\n" if clipped and value.endswith("\n") and "-" not in marker else "")


def _sequence_starts(lines: list[str], start: int, minimum_indent: int) -> bool:
    for index in range(start, len(lines)):
        candidate = lines[index]
        content = candidate.lstrip(" ")
        if not content.strip() or content.lstrip().startswith("#"):
            continue
        return len(candidate) - len(content) >= minimum_indent and (content == "-" or content.startswith("- "))
    return False


def _parse_yaml(text: str) -> ParsedYaml:
    """Read the project's mapping/scalar/sequence YAML subset and diagnostics."""
    result = ParsedYaml()
    text = text.removeprefix("\ufeff")
    lines = text.splitlines()
    duplicates: dict[str, list[tuple[int, str]]] = {}
    tab_lines: list[int] = []
    malformed: list[int] = []
    block: tuple[str, int, str, str] | None = None
    stack: list[tuple[int, dict[str, Any] | list[Any], str]] = [(-1, result.data, "")]
    index = 0

    while index < len(lines):
        raw = lines[index]
        line_number = index + 1
        index += 1
        stripped_spaces = raw.lstrip(" ")
        indent = len(raw) - len(stripped_spaces)
        if block is not None:
            path, parent_indent, style, marker = block
            if not stripped_spaces.strip() or indent > parent_indent:
                block_lines = [raw]
                while index < len(lines):
                    following = lines[index]
                    following_stripped = following.lstrip(" ")
                    following_indent = len(following) - len(following_stripped)
                    if following_stripped.strip() and following_indent <= parent_indent:
                        break
                    block_lines.append(following)
                    index += 1
                final_break = index < len(lines) or text.endswith(("\n", "\r"))
                _set_path(result.data, path, _block_scalar(block_lines, parent_indent, style, marker, final_break))
                block = None
                continue
            _set_path(result.data, path, "")
            block = None
            # Continue parsing the current line as a regular YAML entry.

        if not stripped_spaces.strip() or stripped_spaces.lstrip().startswith("#") or stripped_spaces == "---" or stripped_spaces == "...":
            continue

        lead = raw[: len(raw) - len(raw.lstrip(" \t"))]
        if "\t" in lead:
            tab_lines.append(line_number)
            continue

        sequence_item = stripped_spaces == "-" or stripped_spaces.startswith("- ")
        while len(stack) > 1 and stack[-1][0] >= indent:
            if sequence_item and stack[-1][0] == indent and isinstance(stack[-1][1], list):
                break
            stack.pop()
        parent_indent, parent, parent_path = stack[-1]
        content = stripped_spaces

        if sequence_item:
            if not isinstance(parent, list):
                # Empty mapping values can declare a sequence. Convert only an
                # empty mapping created for that same path, never a populated map.
                if parent_path:
                    current = _get_path(result.data, parent_path)
                    if isinstance(current, dict) and not current:
                        _set_path(result.data, parent_path, [])
                        parent = _get_path(result.data, parent_path)
                        stack[-1] = (parent_indent, parent, parent_path)
                if not isinstance(parent, list):
                    malformed.append(line_number)
                    continue
            item = content[1:].strip()
            if not item:
                child: Any = {}
                parent.append(child)
                stack.append((indent, child, f"{parent_path}[{len(parent)}]"))
                continue
            pair = _key_value(item, separated=True)
            if pair is not None:
                child = {pair[0]: _scalar(pair[1]) if pair[1] else {}}
                parent.append(child)
                stack.append((indent + 1, child, f"{parent_path}[{len(parent)}]"))
                if not pair[1]:
                    stack.append((indent + 2, child[pair[0]], f"{parent_path}[{len(parent)}].{pair[0]}"))
            else:
                parent.append(_scalar(item))
            continue

        pair = _key_value(content)
        if pair is None or not isinstance(parent, dict):
            malformed.append(line_number)
            continue
        key, value_text = pair
        path = f"{parent_path}.{key}" if parent_path else key
        value_text, index = _continue_quoted_value(value_text, lines, index, indent)
        parsed_value = _scalar(value_text, path=path, line=line_number, duplicates=duplicates)
        scalar_text = _strip_comment(value_text).strip()
        block_match = re.fullmatch(r"([|>])([1-9][+-]?|[+-][1-9]?|)", scalar_text)
        child_is_list = not scalar_text and _sequence_starts(lines, index, indent)
        existing = parent.get(key)
        if key in parent:
            kind = "map" if isinstance(parsed_value, dict) or (not scalar_text and not child_is_list) else "value"
            previous = duplicates.setdefault(path, [])
            if not previous:
                previous.append((int(parent.get(f"\x00line:{key}", line_number)), "map" if isinstance(existing, dict) else "value"))
            previous.append((line_number, kind))

        if scalar_text:
            if isinstance(parsed_value, dict):
                current = existing if isinstance(existing, dict) else {}
                _merge_flow_mapping(current, parsed_value, path, line_number, duplicates)
                parent[key] = current
            else:
                parent[key] = parsed_value
            parent[f"\x00line:{key}"] = line_number
            for leaf in _flatten_leaves(_remove_line_metadata(parsed_value), path):
                result.leaf_lines[leaf] = line_number
            if block_match:
                style, marker = block_match.groups()
                block = (path, indent, style, marker)
            continue

        # Repeated mapping blocks merge. A repeated list starts a new value.
        if child_is_list:
            child = []
            result.leaf_lines[path] = line_number
        else:
            child = existing if isinstance(existing, dict) else {}
        parent[key] = child
        parent[f"\x00line:{key}"] = line_number
        stack.append((indent, child, path))

    if block is not None:
        _set_path(result.data, block[0], "")

    result.data = _remove_line_metadata(result.data)
    result.tab_lines = tab_lines
    result.malformed_lines = malformed
    result.duplicates = [(path, occurrences) for path, occurrences in duplicates.items()]
    return result


def _set_path(root: dict[str, Any], dotted: str, value: Any) -> None:
    parts = dotted.split(".")
    current: Any = root
    for part in parts[:-1]:
        if not isinstance(current, dict):
            return
        current = current.setdefault(part, {})
    if isinstance(current, dict):
        current[parts[-1]] = value


def _get_path(root: Any, dotted: str) -> Any:
    current = root
    for part in dotted.split("."):
        if not isinstance(current, dict) or part not in current:
            return None
        current = current[part]
    return current


def _remove_line_metadata(node: Any) -> Any:
    if isinstance(node, dict):
        return {key: _remove_line_metadata(value) for key, value in node.items() if not key.startswith("\x00line:")}
    if isinstance(node, list):
        return [_remove_line_metadata(value) for value in node]
    return node


def _read_yaml(path: Path) -> ParsedYaml:
    try:
        return _parse_yaml(path.read_text(encoding="utf-8-sig", errors="replace"))
    except OSError:
        return ParsedYaml()


def _mapping(path: Path) -> dict[str, Any]:
    parsed = _read_yaml(path)
    return parsed.data


def _is_unset(value: Any) -> bool:
    return value is None or isinstance(value, (dict, list)) or str(value).strip() in ("", "null", "Null", "NULL", "~")


def _text(value: Any) -> str:
    if _is_unset(value):
        return ""
    if isinstance(value, bool):
        return str(value).lower()
    return str(value)


def _configured_array(project_data: dict[str, Any], local_data: dict[str, Any], key: str) -> list[str]:
    for data in (local_data, project_data):
        value = _get_path(data, key)
        if isinstance(value, list):
            items = [item for entry in value if (item := _text(entry))]
            if items:
                return items
    return []


def _legacy_value(project: Path, key: str) -> tuple[str, str]:
    relative = LEGACY_FILES.get(key)
    if not relative:
        return "", ""
    path = project / relative
    try:
        for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
            value = line.strip()
            if value:
                return value, relative
    except OSError:
        pass
    return "", ""


def _effective_value(project: Path, project_data: dict[str, Any], local_data: dict[str, Any], key: str) -> tuple[str, str]:
    # A local file is only an override layer when the base project config exists.
    value = _get_path(local_data, key) if key in LOCAL_SETTINGS and (project / "project.yaml").is_file() else None
    source = "project.local.yaml" if not _is_unset(value) else ""
    if source and key in ENUMS and _text(value) not in ENUMS[key].split("|"):
        value, source = None, ""
    if _is_unset(value):
        value = _get_path(project_data, key)
        source = "project.yaml" if not _is_unset(value) else ""
        if source and key in ENUMS and _text(value) not in ENUMS[key].split("|"):
            value, source = None, ""
    if _is_unset(value):
        value, source = _legacy_value(project, key)
        if source and key in ENUMS and value not in ENUMS[key].split("|"):
            value, source = "", ""
    if _is_unset(value):
        rigor_value = _text(_get_path(project_data, "modes.rigor"))
        if rigor_value not in RIGOR:
            rigor_value = DEFAULTS["modes.rigor"]
        value = RIGOR[rigor_value].get(key)
        source = f"rigor:{rigor_value}" if value is not None else ""
    if _is_unset(value):
        value = DEFAULTS.get(key)
        source = "default" if value is not None else ""
    return _text(value), source or "unset"


def _flatten_leaves(node: Any, prefix: str = "") -> list[str]:
    result: list[str] = []
    if isinstance(node, dict):
        for key, value in node.items():
            path = f"{prefix}.{key}" if prefix else key
            result.extend(_flatten_leaves(value, path))
    elif isinstance(node, list):
        if prefix:
            result.append(prefix)
    else:
        result.append(prefix)
    return result


def _flatten_config_scalars(node: Any, prefix: str = "") -> dict[str, str]:
    """Match write-guard's scalar-leaf view; sequences are outside that guard."""
    result: dict[str, str] = {}
    if isinstance(node, dict):
        for key, value in node.items():
            path = f"{prefix}.{key}" if prefix else key
            result.update(_flatten_config_scalars(value, path))
    elif not isinstance(node, list):
        result[prefix] = _text(node)
    return result


def _technical_preference(project: Path, label: str) -> str:
    path = project / TECHNICAL_PREFERENCES
    escaped = re.escape(label)
    field = re.compile(rf"\s*(?:[-*]\s+)?(?:\*\*{escaped}\*\*\s*:|\*\*{escaped}\s*:\*\*|{escaped}\s*:)\s*(.*)", re.IGNORECASE)
    try:
        for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
            match = field.fullmatch(line)
            if match and "TO BE CONFIGURED" not in match[1]:
                return match[1].strip()
    except OSError:
        pass
    return ""


def _array_text(values: list[Any]) -> str:
    rendered = []
    for item in values:
        value = _text(item)
        if value:
            rendered.append(f'"{value}"' if "," in value else value)
    return ", ".join(rendered)


def _diagnostics(project_path: Path, project_file: ParsedYaml, local_file: ParsedYaml) -> list[str]:
    notes: list[str] = []
    project_yaml = project_path / "project.yaml"
    local_yaml = project_path / "project.local.yaml"
    if not project_yaml.is_file():
        notes.append("project.yaml absent — defaults in use")
    elif not project_yaml.stat().st_size:
        notes.append("project.yaml is EMPTY — defaults in use; if you configured this project, the file did not survive")
    if local_yaml.is_file() and not project_yaml.is_file():
        notes.append("project.local.yaml exists but project.yaml is missing — run $start to create one. Local overrides require a base.")

    for filename, parsed, prefix in (("project.yaml", project_file, ""), ("project.local.yaml", local_file, "local: ")):
        if parsed.tab_lines:
            shown = ", ".join(str(line) for line in parsed.tab_lines[:5])
            if len(parsed.tab_lines) > 5:
                shown += f" (and {len(parsed.tab_lines) - 5} more)"
            note = f"line {shown}: indented with a TAB. YAML forbids tabs for indentation, so these lines are invisible to the config parser and their settings silently fall back to defaults. Replace leading tabs with spaces."
            notes.append(f"{prefix}{note}" if prefix else note)
        if parsed.malformed_lines:
            shown = ", ".join(str(line) for line in parsed.malformed_lines[:5])
            note = f"line {shown}: malformed YAML entry ignored"
            notes.append(f"{prefix}{note}" if prefix else note)
        duplicates: list[str] = []
        for key, occurrences in parsed.duplicates:
            lines = ", ".join(str(line) for line, _ in occurrences)
            if all(kind == "map" for _, kind in occurrences):
                duplicates.append(f"duplicate key `{key}` (lines {lines}): read here as one merged block, but other YAML tools keep only the last. Combine them into one.")
            else:
                duplicates.append(f"duplicate key `{key}` (lines {lines}): only the last one is used. Delete the others.")
        if duplicates:
            notes.append(f"{prefix}{';'.join(duplicates)}" if prefix else ";".join(duplicates))
        enum_errors = []
        for key, expected in ENUMS.items():
            value = _get_path(parsed.data, key)
            if _is_unset(value):
                continue
            actual = _text(value)
            if actual not in expected.split("|"):
                enum_errors.append(f"{key}: '{actual}' is not a valid value (expected: {expected})")
        if enum_errors:
            note = "; ".join(enum_errors)
            notes.append(f"{prefix}{note} — ignored, chain continued" if not prefix else f"{prefix}{note}")

    if local_yaml.is_file():
        locked = sorted(key for key in _flatten_leaves(local_file.data) if key not in LOCAL_SETTINGS and key not in METADATA_KEYS and not key.startswith(METADATA_PREFIXES))
        if locked:
            notes.append("local: not locally overridable, ignored — " + ", ".join(locked) + " (move to project.yaml or delete)")
    return notes


def _format_resolved(project: Path, project_data: dict[str, Any], local_data: dict[str, Any], keys: list[str] | None, system: str | None, notes: list[str]) -> str:
    restricted = keys is not None
    wanted = set(keys or [])
    if "stage" in wanted:
        wanted.add("project.stage")
    if "cert_tier" in wanted:
        wanted.add("platform.cert_tier")
    bare = restricted and len(keys or []) <= 2
    output: list[str] = []
    if restricted and not bare:
        output.append("=== Codex Game Studios Config (resolved: local->yaml->legacy->default; use as-is) ===")
    elif not restricted:
        output.append("=== Codex Game Studios Resolved Config ===")

    def wants(label: str) -> bool:
        return not restricted or label in wanted

    def resolve(label: str, path: str) -> None:
        if wants(label):
            value, source = _effective_value(project, project_data, local_data, path)
            output.append(f"{label}: {value or 'not set'} ({source})")

    for path, label in CONFIG_LABELS:
        resolve(label, path)

    if wants("automation_always_ask"):
        categories = _configured_array(project_data, local_data, ALWAYS_ASK_KEY)
        source = "configured" if categories else "default"
        output.append(f"automation_always_ask: {_array_text(categories or ALWAYS_ASK_DEFAULT)} ({source})")

    if wants("engine"):
        name, source = _project_engine(project, project_data)
        version, _ = _project_engine_version(project, project_data, name)
        if name:
            output.append(f"engine: {name}{' ' + version if version else ''} ({source})")
        else:
            output.append("engine: unset (fall back to .codex/game-studios/docs/technical-preferences.md)")

    if wants("testing.strict"):
        yaml_strict = _get_path(project_data, "testing.strict")
        if _text(yaml_strict) not in ("true", "false"):
            yaml_strict = ""
        strict_values: list[str] = []
        for kind in TEST_KINDS:
            value = _get_path(local_data, f"testing.strict.{kind}")
            if _text(value) not in ("true", "false"):
                value = _get_path(project_data, f"testing.strict.{kind}")
            if _text(value) not in ("true", "false"):
                value = yaml_strict
            strict_values.append(f"{kind}={_text(value) or 'unset'}")
        output.append(f"testing.strict: {' '.join(strict_values)} (unset = each skill applies its own default)")

    if wants("performance.enforce"):
        resolve("performance.enforce", "performance.enforce")

    if wants("cert_tier") or wants("platform.cert_tier"):
        value = _text(_get_path(project_data, "platform.cert_tier"))
        if value and value in ENUMS["platform.cert_tier"].split("|"):
            output.append(f"platform.cert_tier: {value} (project.yaml)")
        else:
            output.append("platform.cert_tier: (unset -- ask which platforms are in scope)")

    if wants("system_overrides"):
        overrides = _get_path(project_data, "workflow_overrides.system_overrides")
        if not isinstance(overrides, dict):
            overrides = {}
        pieces = [f"{name}={_text(value)}" for name, value in overrides.items() if not _is_unset(value)]
        output.append(f"system_overrides:{' ' + ' '.join(pieces) if pieces else ' none'}")
    if system:
        override = _text(_get_path(project_data, f"workflow_overrides.system_overrides.{system}"))
        if override:
            output.append(f"workflow[{system}]: {override} (system_overrides)")
        else:
            workflow, _ = _effective_value(project, project_data, local_data, "modes.workflow")
            output.append(f"workflow[{system}]: {workflow} (no override — project value)")

    if restricted:
        if wants("gate_level"):
            gate_values = []
            shorthand = _text(_get_path(project_data, "testing.strict"))
            if shorthand not in ("true", "false"):
                shorthand = ""
            for kind in TEST_KINDS:
                value = _get_path(local_data, f"testing.strict.{kind}")
                source = "project.local.yaml" if _text(value) in ("true", "false") else ""
                if not source:
                    value = _get_path(project_data, f"testing.strict.{kind}")
                    source = "project.yaml" if _text(value) in ("true", "false") else ""
                if not source and shorthand:
                    value, source = shorthand, "testing.strict"
                if _text(value) == "true":
                    gate_values.append(f"{kind}=blocking({source})")
                elif _text(value) == "false":
                    gate_values.append(f"{kind}=advisory({source})")
                elif kind == "config":
                    gate_values.append("config=advisory(default; $smoke-check: blocking)")
                else:
                    gate_values.append(f"{kind}=blocking(default)")
            output.append("gate_level:" + " ".join(gate_values))

        technical = project / ".codex/game-studios/docs/technical-preferences.md"
        if wants("engine_values") or wants("specialists"):
            engine_name, name_source = _project_engine(project, project_data)
            engine_version, version_source = _project_engine_version(project, project_data, engine_name)
            engine_language = _text(_get_path(project_data, "engine.language"))
            language_source = "project.yaml"
            if not engine_language:
                engine_language = _technical_preference(project, "Language")
                language_source = TECHNICAL_PREFERENCES
            if wants("engine_values"):
                def tag(value: str, source: str) -> str:
                    return f"{value}({source})" if value else "unset"
                output.append(f"engine_values: name={tag(engine_name, name_source)} version={tag(engine_version, version_source)} language={tag(engine_language, language_source)}")
            if wants("specialists"):
                primary = {"godot": "godot-specialist", "unity": "unity-specialist", "unreal": "unreal-specialist", "web": "lead-programmer"}.get(engine_name.lower(), "")
                primary_source = "engine.name"
                if not primary:
                    primary = _technical_preference(project, "Primary")
                    primary_source = str(technical.relative_to(project))
                specialists = _get_path(project_data, "specialists")
                if isinstance(specialists, dict):
                    specialist_source = "project.yaml"
                    code = _text(specialists.get("code"))
                    shader = _text(specialists.get("shader"))
                    ui = _text(specialists.get("ui"))
                    additional = specialists.get("additional", [])
                    additional = _array_text(additional) if isinstance(additional, list) else ""
                else:
                    specialist_source = str(technical.relative_to(project))
                    code = _technical_preference(project, "Language/Code Specialist")
                    shader = _technical_preference(project, "Shader Specialist")
                    ui = _technical_preference(project, "UI Specialist")
                    additional = _technical_preference(project, "Additional Specialists")
                    if not (code or shader or ui or additional):
                        specialist_source = "no specialists block"
                output.append(f"specialists: primary={primary + '(' + primary_source + ')' if primary else 'unset'} code={code or 'unset'} shader={shader or 'unset'} ui={ui or 'unset'} additional={additional or 'none'} ({specialist_source}; unset = skip that specialist)")

        if wants("review_gate"):
            review, source = _effective_value(project, project_data, local_data, "modes.review_mode")
            skill_gates, phase_gates = ("run", "run") if review == "full" else (("skip", "run") if review == "lean" else ("skip", "skip"))
            output.append(f"review_gate: skill-gates={skill_gates} phase-gates={phase_gates} (review_mode {review or 'solo'}, {source}; a --review flag overrides)")

        if wants("input_methods"):
            platform = _get_path(project_data, "platform")
            if isinstance(platform, dict):
                targets = platform.get("targets", [])
                targets = [str(item).lower() for item in targets] if isinstance(targets, list) else []
                methods = ["keyboard/mouse"] if any(item in ("pc", "web") for item in targets) else []
                gamepad = _text(platform.get("gamepad_support"))
                touch = _text(platform.get("touch_support"))
                if gamepad.lower() in ("full", "partial"):
                    methods.append("gamepad")
                if touch.lower() in ("full", "partial"):
                    methods.append("touch")
                primary_input = _text(platform.get("primary_input"))
                normalized = re.sub(r"\s+", "", primary_input.lower())
                if normalized in {"keyboard", "mouse", "keyboard/mouse", "mouse/keyboard", "keyboard+mouse", "mouse+keyboard", "keyboard&mouse", "mouse&keyboard", "keyboardandmouse", "mouseandkeyboard", "keyboard-mouse", "kbm", "kb/m", "kb+m", "m+kb", "mkb"}:
                    primary_method = "keyboard/mouse"
                elif normalized in {"gamepad", "controller", "gamecontroller", "joypad"}:
                    primary_method = "gamepad"
                elif normalized in {"touch", "touchscreen"}:
                    primary_method = "touch"
                else:
                    primary_method = primary_input.lower()
                if primary_method and primary_method not in methods:
                    methods.append(primary_method)
                output.append(f"input_methods: {', '.join(methods) or 'none'} (project.yaml platform; primary: {primary_input or 'unset'})")
            else:
                methods = _technical_preference(project, "Input Methods")
                primary_input = _technical_preference(project, "Primary Input")
                if methods:
                    output.append(f"input_methods: {methods} ({technical.relative_to(project)}; primary: {primary_input or 'unset'})")
                else:
                    output.append("input_methods: unset (no platform block in project.yaml, no Input Methods line)")

        if wants("perf_budgets"):
            names = ("target_framerate", "frame_budget_ms", "draw_call_limit", "memory_ceiling_mb")
            parts = [f"{name}={_text(_get_path(project_data, 'performance.' + name)) or 'unset'}" for name in names]
            output.append("perf_budgets: " + " ".join(parts) + " (project.yaml)")

        if wants("engine_row"):
            output.append(_engine_row(project, project_data))

    if bare:
        if notes:
            output.append("notes: " + "; ".join(notes))
    elif restricted:
        if notes:
            output.append("notes: " + "; ".join(notes))
        output.append("=== end ===")
    else:
        output.append("notes: " + ("; ".join(notes) if notes else "none"))
        output.append("Values above are fully resolved (local -> yaml -> legacy -> default). Use as-is.")
        output.append("An inline --review flag, if passed, overrides review_mode.")
        output.append("=== end Codex Game Studios config ===")
    return "\n".join(output)


def _legacy_engine_pin(project: Path) -> tuple[str, str]:
    parts = _technical_preference(project, "Engine").split()
    if not parts:
        return "", ""
    name = next((name for name in ENUMS["engine.name"].split("|") if name.casefold() == parts[0].casefold()), "")
    version = parts[-1] if len(parts) > 1 and parts[-1][:1].isdigit() else ""
    return name, version


def _project_engine(project: Path, project_data: dict[str, Any]) -> tuple[str, str]:
    configured = _text(_get_path(project_data, "engine.name")).strip()
    if configured in ENUMS["engine.name"].split("|"):
        return configured, "project.yaml"
    legacy, _ = _legacy_engine_pin(project)
    if legacy:
        return legacy, TECHNICAL_PREFERENCES
    return "", "unset"


def _project_engine_version(project: Path, project_data: dict[str, Any], name: str) -> tuple[str, str]:
    version = _text(_get_path(project_data, "engine.version"))
    if version:
        return version, "project.yaml"
    legacy_name, legacy_version = _legacy_engine_pin(project)
    if legacy_name == name and legacy_version:
        return legacy_version, TECHNICAL_PREFERENCES
    return "", "unset"


def _engine_table_row(engine_name: str) -> dict[str, str]:
    name = engine_name.casefold()
    if not name:
        return {}
    if name.startswith("unreal"):
        name = "unreal"
    table_path = Path(__file__).resolve().parents[2] / ".codex/game-studios/engines/engines.tsv"
    try:
        with table_path.open(encoding="utf-8-sig", newline="") as stream:
            return next((row for row in csv.DictReader(stream, delimiter="\t") if row["engine"].casefold() == name), {})
    except (OSError, KeyError):
        return {}


def _root_override(project: Path, value: str, *, code: bool) -> tuple[str, str]:
    if value.startswith("[") or not value:
        return "", ""
    if "\\" in value:
        return "", f"use / not \\ in '{value}'"
    if value.startswith(("/", "~")) or re.match(r"^[A-Za-z]:", value):
        return "", f"absolute path '{value}'"
    value = value.rstrip("/")
    while value.startswith("./"):
        value = value[2:]
    if value in ("", "."):
        return ".", ""
    parts = value.split("/")
    if ".." in parts:
        return "", f"'..' not allowed in '{value}'"
    if "." in parts or "" in parts:
        return "", f"'{value}' is not a plain folder path"
    denied = RESERVED_ROOTS | {"tests"} if code else RESERVED_ROOTS
    if parts[0].casefold() in denied:
        return "", f"framework folder '{parts[0]}'"
    current = project
    for part in parts:
        candidate = current / part
        try:
            names = [entry.name for entry in current.iterdir() if entry.is_dir()]
            if part not in names:
                actual = next((name for name in names if name.casefold() == part.casefold()), "")
                if actual:
                    return "", f"spelled '{actual}' on disk, not '{part}'"
                return "", f"no folder '{candidate.relative_to(project).as_posix()}'"
            if not candidate.resolve().is_relative_to(project):
                return "", f"path escapes project: {value}"
        except (OSError, RuntimeError) as error:
            return "", f"cannot check '{value}': {error}"
        current = candidate
    return value, ""


def _engine_root(project: Path, project_data: dict[str, Any], row: dict[str, str], engine_source: str, field: str) -> tuple[str, str, str]:
    key = f"engine.{field}"
    folder, error = _root_override(project, _text(_get_path(project_data, key)), code=field == "code_root")
    if error:
        return "", "invalid", f"{key}: {error}"
    if folder:
        return folder, key, ""
    fallback = row.get(field)
    if fallback and fallback != "-":
        return fallback, "engine.name" if engine_source == "project.yaml" else engine_source, ""
    if field == "code_root":
        detected = [path.name for path in project.iterdir() if path.name in ("src", "Assets", "Source") and path.is_dir()]
        if len(detected) == 1:
            return detected[0], "detected", ""
    return "", "unset", ""


def _engine_row(project: Path, project_data: dict[str, Any]) -> str:
    engine_name, engine_source = _project_engine(project, project_data)
    row = _engine_table_row(engine_name)
    engine_label = f"{engine_name}({engine_source})" if engine_name else "unset"
    if engine_name and not row:
        engine_label = f"{engine_name}({engine_source}; not in the table)"

    def root_result(field: str) -> str:
        folder, source, error = _engine_root(project, project_data, row, engine_source, field)
        return f"invalid({error})" if error else f"{folder}({source})" if folder else "unset"

    code = root_result("code_root")
    tests = root_result("test_root")
    asset = row.get("asset_root") or "-"
    commands = []
    for key in ("run", "build", "test", "smoke"):
        value = row.get(key) or "-"
        commands.append(f'{key}={value if value == "-" else json.dumps(value, ensure_ascii=False)}')
    return f"engine_row: engine={engine_label} code_root={code} test_root={tests} asset_root={asset} {' '.join(commands)} (.codex/game-studios/engines/engines.tsv; - = not in the table)"


def resolve_config(project: Path, keys: list[str] | None = None, system: str | None = None) -> str:
    """Return the resolved configuration block for a project directory."""
    project = Path(project).expanduser().resolve()
    project_yaml = project / "project.yaml"
    local_yaml = project / "project.local.yaml"
    project_file = _read_yaml(project_yaml)
    local_file = _read_yaml(local_yaml)
    notes = _diagnostics(project, project_file, local_file)
    local_data = local_file.data if project_yaml.is_file() else {}
    return _format_resolved(project, project_file.data, local_data, keys, system, notes)


def _write_tsv(*fields: str | int) -> None:
    escapes = str.maketrans({"\t": r"\t", "\r": r"\r", "\n": r"\n"})
    sys.stdout.write("\t".join(str(field).translate(escapes) for field in fields) + "\n")


def helper_main(argv: list[str]) -> int:
    """Compatibility entry point used by the legacy sourced shell helpers."""
    if not argv:
        return 2
    operation, *args = argv
    root = Path(os.environ.get("STUDIO_PROJECT_ROOT", Path.cwd())).resolve()
    if operation == "resolve_config":
        keys: list[str] | None = None
        system = None
        if args and args[0] == "--keys":
            if len(args) > 1:
                keys = [key.strip() for key in args[1].split(",") if key.strip()]
            args = args[2:]
        if args:
            system = args[0]
        sys.stdout.write(resolve_config(root, keys, system))
        return 0
    if operation in ("get_yaml_key", "get_yaml_array") and len(args) >= 2:
        data = _read_yaml(Path(args[0])).data
        value = _get_path(data, args[1])
        if operation == "get_yaml_array":
            if isinstance(value, list):
                sys.stdout.write("".join(_text(item) + "\n" for item in value))
        elif not isinstance(value, (dict, list)):
            sys.stdout.write(_text(value))
        return 0
    if operation in ("get_effective_yaml_key", "get_effective_yaml_array") and args:
        path = args[0]
        project_path = root / "project.yaml"
        local = _read_yaml(root / "project.local.yaml").data if path in LOCAL_SETTINGS and project_path.is_file() else {}
        project = _read_yaml(project_path).data
        if operation == "get_effective_yaml_array":
            sys.stdout.write("\n".join(_configured_array(project, local, path)))
            return 0
        value = _get_path(local, path)
        if _is_unset(value):
            value = _get_path(project, path)
        sys.stdout.write(_text(value))
        return 0
    if operation in ("project_engine", "resolve_code_root", "resolve_test_root") and len(args) == 1:
        project = Path(args[0]).resolve()
        data = _read_yaml(project / "project.yaml").data
        engine, source = _project_engine(project, data)
        if operation == "project_engine":
            sys.stdout.write(f"{engine}\t{source}")
        else:
            folder, origin, error = _engine_root(project, data, _engine_table_row(engine), source, operation.removeprefix("resolve_"))
            sys.stdout.write(f"{folder}\t{origin}" + (f"\t{error}" if error else ""))
        return 0
    if operation == "resolve_setting" and args:
        project_data = _read_yaml(root / "project.yaml").data
        local_data = _read_yaml(root / "project.local.yaml").data
        value, source = _effective_value(root, project_data, local_data, args[0])
        sys.stdout.write(f"{value}\t{source}")
        return 0
    if operation == "validate_enum_value" and len(args) >= 2:
        expected = ENUMS.get(args[0])
        if expected and args[1] not in expected.split("|"):
            sys.stderr.write(f"Invalid value '{args[1]}' for '{args[0]}'. Allowed: {expected}\n")
            return 1
        return 0
    if operation == "config_set_metadata" and args:
        key = args[0]
        allowed = ENUMS.get(key, "-")
        whitelist = "overridable" if key in LOCAL_SETTINGS else "locked"
        sys.stdout.write(f"{allowed}\t{whitelist}\n")
        return 0
    if operation == "config_set_keys":
        sys.stdout.write("".join(f"{key}\n" for key in (*ENUMS.keys(), *sorted(LOCAL_SETTINGS))))
        return 0
    if operation == "config_write_guard" and len(args) >= 2:
        target, candidate = args[:2]
        old = _read_yaml(root / target).data if candidate != target and (root / target).is_file() else {}
        parsed_new = _read_yaml(root / candidate)
        old_values = _flatten_config_scalars(old)
        new_values = _flatten_config_scalars(parsed_new.data)
        for key, value in new_values.items():
            changed = key not in old_values or old_values[key] != value
            line = parsed_new.leaf_lines.get(key, 0)
            allowed = ENUMS.get(key, "")
            if allowed and changed and value not in allowed.split("|"):
                _write_tsv("ENUM", target, key, value, allowed, line)
            if target == "project.local.yaml" and key not in LOCAL_SETTINGS and key not in METADATA_KEYS and not key.startswith(METADATA_PREFIXES) and key not in old_values:
                _write_tsv("NOT_LOCAL", target, key, line)
            if key == "modes.review_mode" and changed:
                _write_tsv("REVIEW_MODE", target, value, line)
        return 0
    if operation == "is_locally_overridable" and args:
        return 0 if args[0] in LOCAL_SETTINGS else 1
    if operation == "validate_local_yaml_base":
        if (root / "project.local.yaml").is_file() and not (root / "project.yaml").is_file():
            sys.stderr.write("project.local.yaml exists but project.yaml is missing — run $start to create one. Local overrides require a base.\n")
            return 1
        return 0
    if operation == "validate_local_scope" and args:
        parsed = _read_yaml(Path(args[0]))
        locked = sorted(key for key in _flatten_leaves(parsed.data) if key not in LOCAL_SETTINGS and key not in METADATA_KEYS and not key.startswith(METADATA_PREFIXES))
        if locked:
            for key in locked:
                sys.stderr.write(f"local: not locally overridable, ignored — `{key}` (move to project.yaml or delete)\n")
            return 1
        return 0
    if operation == "session_state_enabled":
        project = _read_yaml(root / "project.yaml").data
        local = _read_yaml(root / "project.local.yaml").data
        value = _get_path(local, "features.session_state") if (root / "project.yaml").is_file() else None
        if _is_unset(value):
            value = _get_path(project, "features.session_state")
        return 1 if _text(value).lower() == "off" else 0
    if operation == "is_always_ask_category" and args:
        project_path = root / "project.yaml"
        local = _read_yaml(root / "project.local.yaml").data if project_path.is_file() else {}
        categories = _configured_array(_read_yaml(project_path).data, local, ALWAYS_ASK_KEY)
        return 0 if args[0] in (categories or ALWAYS_ASK_DEFAULT) else 1
    if operation == "get_yaml_child_keys" and len(args) >= 2:
        value = _get_path(_read_yaml(Path(args[0])).data, args[1])
        if isinstance(value, dict):
            sys.stdout.write("".join(f"{key}\n" for key in value))
        return 0
    if operation == "get_yaml_default" and args:
        sys.stdout.write(_text(DEFAULTS.get(args[0])))
        return 0
    if operation == "get_legacy_key" and args:
        sys.stdout.write(_legacy_value(root, args[0])[0])
        return 0
    if operation == "validate_yaml_enum" and args:
        parsed = _read_yaml(Path(args[0]))
        errors: list[str] = []
        for key, expected in ENUMS.items():
            value = _get_path(parsed.data, key)
            if not _is_unset(value) and _text(value) not in expected.split("|"):
                errors.append(f"{key}: '{_text(value)}' is not a valid value (expected: {expected})")
        errors.extend(f"line {line}: indented with a TAB" for line in parsed.tab_lines)
        errors.extend(f"duplicate key `{key}` (lines {', '.join(str(line) for line, _ in entries)})" for key, entries in parsed.duplicates)
        if errors:
            sys.stderr.write("\n".join(errors) + "\n")
            return 1
        return 0
    return 2


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    if argv and argv[0] == "--helper":
        return helper_main(argv[1:])
    parser = argparse.ArgumentParser(description="Resolve Codex Game Studios project settings")
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--keys", help="Comma-separated setting labels")
    parser.add_argument("system", nargs="?")
    options = parser.parse_args(argv)
    keys = [key.strip() for key in options.keys.split(",") if key.strip()] if options.keys else None
    try:
        output = resolve_config(options.project, keys=keys, system=options.system)
    except OSError as error:
        parser.exit(1, f"{error}\n")
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
