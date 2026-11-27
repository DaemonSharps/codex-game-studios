from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path

FRONTMATTER = re.compile(r"\A---\s*\r?\n(.*?)\r?\n---\s*\r?\n", re.DOTALL)
FIELD = re.compile(r"^([a-zA-Z0-9_-]+):\s*(.*)$", re.MULTILINE)
INJECTION = re.compile(r"(?m)^!`[^\n]*`\s*\n?")


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def _frontmatter(text: str, slug: str) -> tuple[str, str, str, str, bool]:
    match = FRONTMATTER.match(text)
    if not match:
        raise ValueError(f"{slug}: missing YAML frontmatter")
    fields = {m.group(1): m.group(2).strip() for m in FIELD.finditer(match.group(1))}
    name = _unquote(fields.get("name", ""))
    description = _unquote(fields.get("description", ""))
    if not description:
        raise ValueError(f"{slug}: missing description")
    # Claude-only invocation policy, tools, model and argument-hint are deliberately
    # not copied as Codex metadata. The hint is preserved in the body below.
    hint = _unquote(fields.get("argument-hint", ""))
    explicit_only = _unquote(fields.get("disable-model-invocation", "false")).lower() == "true"
    body = text[match.end():]
    return name or slug, description, hint, body, explicit_only


def _known_skill_names(source_root: Path) -> set[str]:
    return {p.parent.name for p in (source_root / ".claude" / "skills").glob("*/SKILL.md")}


def _clean_markdown(text: str) -> str:
    return "\n".join(line.rstrip() for line in text.splitlines()).rstrip() + "\n"


def _adapt_text(text: str, skills: set[str]) -> str:
    text = INJECTION.sub("", text)
    for name in sorted(skills, key=len, reverse=True):
        text = re.sub(rf"(?<![\w/.$-])/{re.escape(name)}(?![\w/.$-])", f"${name}", text)
    text = text.replace("$ARGUMENTS", "the arguments supplied to this skill")
    text = re.sub(r"(?<!\w)AskUserQuestion(?!\w)", "ask the user", text)
    text = text.replace("Claude follows", "Codex follows").replace("Claude's", "Codex's")
    text = text.replace("Anthropic's Agent Skills", "Agent Skills")
    text = text.replace("fresh Claude Code session", "fresh Codex session")
    text = text.replace("open a fresh Claude Code session", "start a fresh Codex session")
    text = text.replace("the `Agent` tool", "Codex subagent delegation")
    text = re.sub(r"\bsubagent_type:\s*", "Codex subagent role: ", text)
    text = text.replace("with the Skill tool", "by invoking that skill")

    # Source examples use Claude's Grep tool-call pseudo syntax. Convert the
    # common explicit form into executable ripgrep command examples.
    grep_line = re.compile(
        r'^(\s*)Grep pattern="([^"]*)"\s+(path|glob)="([^"]*)"'
        r'(?:\s+output_mode="([^"]+)")?(.*)$'
    )
    converted_lines = []
    for line in text.splitlines():
        match = grep_line.match(line)
        if not match:
            converted_lines.append(line)
            continue
        indent, pattern, target_kind, target, mode, suffix = match.groups()
        quote = lambda value: "'" + value.replace("'", "'\\''") + "'"
        options = ["rg", "-n" if mode != "count" else "-c"]
        if target_kind == "glob":
            options += ["-g", quote(target)]
            path_arg = "."
        else:
            path_arg = quote(target)
        options += ["--", quote(pattern), path_arg]
        command = " ".join(options)
        after = re.search(r"(?:^|\s)-A\s+(\d+)", suffix)
        before = re.search(r"(?:^|\s)-B\s+(\d+)", suffix)
        if after or before:
            flags = " ".join(f"-{key} {m.group(1)}" for key, m in (("A", after), ("B", before)) if m)
            command = command.replace(" -- ", f" {flags} -- ")
        converted_lines.append(indent + command)
    text = "\n".join(converted_lines)

    # Section-grep instructions that describe the former Grep tool are plain
    # search steps in Codex; use rg to locate headings, then read those ranges.
    text = re.sub(r"the Grep tool\s*\(pattern `\^#`, content mode\)", "`rg -n '^#' <file>`", text)
    text = re.sub(r"Grep tool with pattern `\^#` in content mode", "`rg -n '^#' <file>`", text)
    text = re.sub(
        r"Read (those|that) ranges? with offset\s+and\s+limit",
        lambda m: "read only those line ranges using available file-reading tools" if m.group(1).lower() == "those" else "read only that line range using available file-reading tools",
        text,
        flags=re.IGNORECASE,
    )

    # Convert direct references to upstream helper scripts to the portable CLI.
    text = re.sub(r"(?<![\w/])bash\s+\.claude/scripts/([A-Za-z0-9_.-]+\.sh)", r"python scripts/codex/studio.py helper \1", text)
    text = re.sub(r'bash\s+"\$\{CLAUDE_SKILL_DIR\}/../../hooks/yaml-helper\.sh"\s+', "python scripts/codex/studio.py helper yaml-helper.sh ", text)
    text = re.sub(r"(?<![\w/])bash\s+\.claude/hooks/yaml-helper\.sh\s+", "python scripts/codex/studio.py helper yaml-helper.sh ", text)
    return text


def _convert_body(body: str, slug: str, hint: str, skills: set[str]) -> str:
    injected: list[str] = []
    for match in INJECTION.finditer(body):
        keys = re.search(r"--keys\s+([A-Za-z0-9_.,-]+)", match.group(0))
        if keys:
            injected.extend(k for k in keys.group(1).split(",") if k)
    body = INJECTION.sub("", body)

    body = _adapt_text(body, skills)

    # Never leave the dynamic shell injection contract implicit. Read project config
    # as data through normal file tools, and do not execute commands built from input.
    instructions = [
        "## Codex invocation and environment",
        "",
        f"Invoke this workflow as `${slug}`. Treat any text following the skill name as its arguments" + (f" (expected form: `{hint}`)." if hint else "."),
        "Use the available file and shell tools in the current Codex session; Claude-only tool names and model routing are not requirements. Ask the user directly when a decision is required. For a named upstream role, use `.codex/agents/<role>.toml` when Codex exposes it as a native role; otherwise consult `.claude/agents/<role>.md` as the task brief for an available Codex subagent. If the role or subagent is unavailable, report it as unavailable; never claim independent review ran or silently offer solo review as a substitute. Read sections with `rg -n '^#' <file>` followed by focused line-range reads; old `Grep pattern=...` examples are translated to equivalent `rg` commands.",
        "",
    ]
    if injected:
        keys = ",".join(dict.fromkeys(injected))
        instructions += [
            f"Resolve these settings using the repository helper: `python scripts/codex/studio.py resolve-config --keys {keys}`. Pass each key as data; do not build or execute shell text from user arguments or configuration. If the helper is unavailable, read `project.local.yaml` then `project.yaml` and follow `.claude/docs/config-resolution.md` manually.",
            "",
        ]
    return "\n".join(instructions) + body.lstrip("\r\n")


def generate_skills(source_root: Path, destination_root: Path) -> int:
    source_root = source_root.resolve()
    destination_root = destination_root.resolve()
    skills_root = source_root / ".claude" / "skills"
    if not skills_root.is_dir():
        raise FileNotFoundError(f"No upstream skills directory: {skills_root}")
    sources = sorted(skills_root.glob("*/SKILL.md"))
    names = {p.parent.name for p in sources}
    if len(names) != len(sources):
        raise ValueError("Duplicate skill names in source")

    output_root = destination_root / ".agents" / "skills"
    output_root.mkdir(parents=True, exist_ok=True)
    for src in sources:
        slug = src.parent.name
        text = src.read_text(encoding="utf-8")
        name, description, hint, body, explicit_only = _frontmatter(text, slug)
        if name != slug:
            raise ValueError(f"{slug}: frontmatter name {name!r} does not match folder")
        out_dir = output_root / slug
        out_dir.mkdir(parents=True, exist_ok=True)
        alias = re.match(r"Old name of /([a-z0-9-]+)", description)
        if alias:
            target = alias.group(1)
            if target not in names:
                raise ValueError(f"{slug}: alias target {target!r} does not exist")
            converted = (
                f"## Compatibility alias\n\nThis legacy skill name forwards to `${target}`. "
                "Invoke the canonical skill and pass the arguments supplied here unchanged. "
                "Do not repeat the workflow or maintain a second copy of its instructions.\n"
            )
        else:
            converted = _convert_body(body, slug, hint, names)
        rendered = _clean_markdown(f"---\nname: {slug}\ndescription: {json.dumps(description, ensure_ascii=False)}\n---\n\n{converted.rstrip()}")
        (out_dir / "SKILL.md").write_text(rendered, encoding="utf-8", newline="\n")
        if explicit_only:
            agents_dir = out_dir / "agents"
            agents_dir.mkdir(exist_ok=True)
            (agents_dir / "openai.yaml").write_text(
                "policy:\n  allow_implicit_invocation: false\n",
                encoding="utf-8",
                newline="\n",
            )
        contract = src.parent / "CONTRACT.md"
        if contract.is_file():
            contract_target = out_dir / "CONTRACT.md"
            contract_target.write_text(
                _clean_markdown(_adapt_text(contract.read_text(encoding="utf-8"), names)),
                encoding="utf-8",
                newline="\n",
            )
        # Skill-local references are runtime dependencies; copy them beside the
        # generated skill so relative links work in Codex. Other .claude resources
        # remain in the retained upstream tree and are referenced by their paths.
        refs = src.parent / "references"
        if refs.is_dir():
            target_refs = out_dir / "references"
            for ref in refs.rglob("*"):
                relative = ref.relative_to(refs)
                target = target_refs / relative
                if ref.is_dir():
                    target.mkdir(parents=True, exist_ok=True)
                elif ref.suffix.lower() == ".md":
                    target.parent.mkdir(parents=True, exist_ok=True)
                    ref_text = ref.read_text(encoding="utf-8")
                    settings = []
                    for match in INJECTION.finditer(ref_text):
                        keys = re.search(r"--keys\s+([A-Za-z0-9_.,-]+)", match.group(0))
                        if keys:
                            settings.extend(k for k in keys.group(1).split(",") if k)
                    converted_ref = _adapt_text(ref_text, names)
                    if settings:
                        keys = ",".join(dict.fromkeys(settings))
                        converted_ref = (
                            f"Resolve these settings with `python scripts/codex/studio.py resolve-config --keys {keys}`. "
                            "If unavailable, use `.claude/docs/config-resolution.md` and read project.local.yaml then project.yaml manually.\n\n"
                            + converted_ref.lstrip()
                        )
                    target.write_text(_clean_markdown(converted_ref), encoding="utf-8", newline="\n")
                else:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(ref, target)
    return len(sources)


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert upstream Claude game-studio skills to Codex SKILL.md packages.")
    parser.add_argument("source_root", type=Path, help="Root of the cloned upstream repository")
    parser.add_argument("destination_root", type=Path, help="Root of the Codex output repository")
    args = parser.parse_args()
    count = generate_skills(args.source_root, args.destination_root)
    print(f"Generated {count} Codex skills under {args.destination_root.resolve() / '.agents' / 'skills'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
