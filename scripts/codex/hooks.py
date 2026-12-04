"""Offline, read-only project context and narrow Codex safety hook handlers."""

from __future__ import annotations

import json
import io
import ntpath
import posixpath
import shlex
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any


HOOK_ACTIONS = {
    "SessionStart": "session-start",
    "PreToolUse": "pre-tool-use",
    "PostToolUse": "post-tool-use",
}


def session_start_context(event: dict[str, Any]) -> str:
    """Summarize local Git state for the session without changing files."""
    cwd = event.get("cwd")
    if not isinstance(cwd, str) or not cwd:
        return "Game Studios context: Codex did not provide a working directory."
    root = Path(cwd)
    lines = ["Codex Game Studios project context."]

    try:
        branch = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD", "--show-toplevel"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=2,
            check=False,
        )
        if branch.returncode == 0 and branch.stdout.strip():
            branch_name, _, repository_root = branch.stdout.strip().partition("\n")
            lines.append(f"Branch: {branch_name}")
            status = subprocess.run(
                ["git", "--no-optional-locks", "status", "--short"],
                cwd=root,
                capture_output=True,
                text=True,
                timeout=2,
                check=False,
            )
            if status.returncode == 0:
                changes = [line for line in status.stdout.splitlines() if line.strip()]
                lines.append(f"Working tree: {len(changes)} changed path(s)." if changes else "Working tree: clean.")
        else:
            repository_root = ""
            lines.append("Git status: unavailable from the session working directory.")
    except (OSError, subprocess.TimeoutExpired):
        repository_root = ""
        lines.append("Git status: unavailable from the session working directory.")

    project_root = Path(repository_root) if repository_root else root
    if (root / "project.yaml").is_file() or (project_root / "project.yaml").is_file():
        lines.append("Project settings: project.yaml is present.")
    return "\n".join(lines)


def _segments(command: str) -> list[list[str]]:
    """Tokenize simple command segments and ignore echoed command examples."""
    result: list[list[str]] = []
    pieces: list[str] = []
    start = 0
    quote: str | None = None
    escaped = False
    index = 0
    while index < len(command):
        char = command[index]
        if escaped:
            escaped = False
            index += 1
            continue
        if char == "\\" and quote != "'":
            escaped = True
            index += 1
            continue
        if char in {"'", '"'}:
            if quote is None:
                quote = char
            elif quote == char:
                quote = None
            index += 1
            continue
        if quote is None and (char in ";|\n" or command.startswith("&&", index) or command.startswith("||", index)):
            pieces.append(command[start:index])
            if command.startswith(("&&", "||"), index):
                index += 2
            else:
                index += 1
            start = index
            continue
        index += 1
    pieces.append(command[start:])

    for segment in pieces:
        try:
            tokens = shlex.split(segment, posix=True)
        except ValueError:
            continue
        while tokens and tokens[0].lower() in {"command", "call"}:
            tokens.pop(0)
        if not tokens or tokens[0].lower() in {"echo", "printf", "write-output", "write-host"}:
            continue
        result.append(tokens)
    return result


def _git_subcommand(tokens: list[str]) -> tuple[str | None, list[str]]:
    try:
        index = next(i for i, token in enumerate(tokens) if token.lower() == "git")
    except StopIteration:
        return None, []
    args = tokens[index + 1 :]
    i = 0
    # Global options with separate values; -C is common in project scripts.
    while i < len(args):
        token = args[i].lower()
        if token in {"-c", "--git-dir", "--work-tree", "--namespace", "--exec-path"}:
            i += 2
        elif token.startswith("-") and token not in {"-", "--"}:
            i += 1
        else:
            break
    if i >= len(args):
        return None, []
    return args[i].lower(), args[i + 1 :]


def _has_short_flag(tokens: list[str], flag: str) -> bool:
    return any(token.startswith("-") and not token.startswith("--") and flag in token[1:] for token in tokens)


def _dangerous_command_reason(command: str) -> str | None:
    for tokens in _segments(command):
        first = tokens[0].lower()
        if first == "sudo":
            return "privileged command"
        if first == "chmod" and "777" in tokens[1:]:
            return "world-writable permissions"
        if first == "rm":
            options = tokens[1:]
            if "--" in options:
                options = options[: options.index("--")]
            has_recursive = "--recursive" in options or _has_short_flag(options, "r")
            has_force = "--force" in options or _has_short_flag(options, "f")
            if has_recursive and has_force:
                return "recursive forced removal"
        if first == "remove-item":
            if any(token.lower() in {"-recurse", "-r"} for token in tokens[1:]):
                return "recursive PowerShell removal"
        subcommand, args = _git_subcommand(tokens)
        lowered_args = [token.lower() for token in args]
        if subcommand == "push" and any(token == "--force" or token.startswith("--force=") for token in lowered_args):
            return "forced Git push"
        if subcommand == "push" and _has_short_flag(lowered_args, "f"):
            return "forced Git push"
        if subcommand == "reset" and "--hard" in lowered_args:
            return "hard Git reset"
        if subcommand == "clean" and ("--force" in lowered_args or _has_short_flag(lowered_args, "f")):
            return "forced Git clean"
    return None


def pre_tool_use_decision(event: dict[str, Any]) -> str | None:
    """Apply the command checks configured by Game Studios."""
    if event.get("hook_event_name") != "PreToolUse" or event.get("tool_name") != "Bash":
        return None
    tool_input = event.get("tool_input")
    command = tool_input.get("command") if isinstance(tool_input, dict) else None
    if not isinstance(command, str):
        return None
    reason = _dangerous_command_reason(command)
    return f"Blocked by the project safety rule: {reason}." if reason else None


def post_tool_use_reminder(event: dict[str, Any]) -> str | None:
    """Identify changes to project skills and subagent definitions."""
    if event.get("hook_event_name") != "PostToolUse" or event.get("tool_name") != "apply_patch":
        return None
    tool_input = event.get("tool_input")
    patch = tool_input.get("command") if isinstance(tool_input, dict) else None
    if not isinstance(patch, str):
        return None
    paths = re.findall(r"(?m)^\*\*\*\s+(?:(?:Add|Update|Delete)(?: File)?|Move to):\s+(.+?)\s*$", patch)
    cwd = event.get("cwd")
    directory = cwd if isinstance(cwd, str) else ""
    windows = bool(ntpath.splitdrive(directory)[0])
    path_type = PureWindowsPath if windows else PurePosixPath
    normalize = ntpath.normpath if windows else posixpath.normpath
    base = path_type(normalize(directory))
    changed = []
    for path in paths:
        candidate = path_type(normalize(path.strip().replace("\\", "/")))
        if candidate.anchor:
            if not base.is_absolute() or not candidate.is_relative_to(base):
                continue
            candidate = candidate.relative_to(base)
        changed.append(candidate)
    if any(path.is_relative_to(path_type(".agents/skills")) for path in changed):
        return "A project skill changed. Review its instructions and run the available skill validation before relying on it."
    if any(path.is_relative_to(path_type(".codex/agents")) for path in changed):
        return "A Codex role changed. Review the instructions and validate the TOML before relying on it."
    return None


def _emit(value: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(value, ensure_ascii=False) + "\n")


def dispatch(action: str, event: dict[str, Any]) -> int:
    event_name = event.get("hook_event_name")
    if not isinstance(event_name, str) or HOOK_ACTIONS.get(event_name) != action:
        return 0
    if event_name == "SessionStart":
        _emit({
            "hookSpecificOutput": {
                "hookEventName": "SessionStart",
                "additionalContext": session_start_context(event),
            }
        })
        return 0
    if event_name == "PreToolUse":
        reason = pre_tool_use_decision(event)
        if reason:
            _emit({
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": reason,
                }
            })
        return 0
    if event_name == "PostToolUse":
        reminder = post_tool_use_reminder(event)
        if reminder:
            _emit({"systemMessage": reminder})
        return 0
    return 0


class HookFixtures(unittest.TestCase):
    def test_session_start_is_read_only_and_reports_project(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "project.yaml").write_text("schema_version: 1\n", encoding="utf-8")
            before = sorted(item.name for item in root.iterdir())
            result = session_start_context({"cwd": directory})
            self.assertIn("project.yaml is present", result)
            self.assertIn("Git status:", result)
            self.assertEqual(before, sorted(item.name for item in root.iterdir()))

    def test_pre_tool_use_blocks_dangerous_commands(self) -> None:
        for command in (
            "git push origin main --force",
            "git -C repo push origin main --force",
            "git reset --hard HEAD~1",
            "git clean -df",
            "rm -rf build",
            "Remove-Item -Recurse target",
            "sudo apt install example",
            "chmod 777 file",
        ):
            with self.subTest(command=command):
                self.assertIsNotNone(pre_tool_use_decision({
                    "hook_event_name": "PreToolUse",
                    "tool_name": "Bash",
                    "tool_input": {"command": command},
                }))

    def test_pre_tool_use_allows_safe_and_unrelated_calls(self) -> None:
        self.assertIsNone(pre_tool_use_decision({
            "hook_event_name": "PreToolUse",
            "tool_name": "Bash",
            "tool_input": {"command": "git status --short"},
        }))
        for command in (
            "echo 'rm -rf build'",
            'echo "git push --force | rm -rf build"',
            "rm -r -r build",
            "git push origin main",
        ):
            with self.subTest(command=command):
                self.assertIsNone(pre_tool_use_decision({
                    "hook_event_name": "PreToolUse",
                    "tool_name": "Bash",
                    "tool_input": {"command": command},
                }))

    def test_post_tool_use_reminds_after_skill_or_agent_patch(self) -> None:
        for path, expected in (
            (".agents/skills/example/SKILL.md", "A project skill changed."),
            (".codex/agents/example.toml", "A Codex role changed."),
        ):
            with self.subTest(path=path):
                event = {
                    "hook_event_name": "PostToolUse",
                    "tool_name": "apply_patch",
                    "tool_input": {"command": f"*** Begin Patch\n*** Update File: {path}\n*** End Patch"},
                }
                self.assertTrue(post_tool_use_reminder(event).startswith(expected))
        self.assertIsNone(post_tool_use_reminder({
            "hook_event_name": "PostToolUse",
            "tool_name": "apply_patch",
            "tool_input": {"command": "*** Begin Patch\n*** Update File: src/app.py\n*** End Patch"},
        }))

    def test_move_reports_destination_with_windows_path_separators(self) -> None:
        event = {
            "hook_event_name": "PostToolUse",
            "tool_name": "apply_patch",
            "tool_input": {"command": "*** Update File: scratch.txt\n*** Move to: .codex\\agents\\new.toml"},
        }
        self.assertIn("A Codex role changed.", post_tool_use_reminder(event))

    def test_patch_paths_are_checked_relative_to_the_event_directory(self) -> None:
        cases = (
            (r"C:\Games\My Game", r"c:\games\My Game\.agents\skills\example\SKILL.md", "A project skill changed."),
            ("/games/my game", "/games/my game/.codex/agents/example.toml", "A Codex role changed."),
            ("/games/my game", "/games/another/.agents/skills/example/SKILL.md", None),
            ("/games/my game", ".agents/skills/../../notes.md", None),
        )
        for directory, path, expected in cases:
            with self.subTest(path=path):
                result = post_tool_use_reminder({
                    "hook_event_name": "PostToolUse",
                    "tool_name": "apply_patch",
                    "cwd": directory,
                    "tool_input": {"command": f"*** Update File: {path}\n"},
                })
                if expected:
                    self.assertTrue((result or "").startswith(expected))
                else:
                    self.assertIsNone(result)

    def test_stdin_stdout_post_tool_use_fixture(self) -> None:
        event = {
            "hook_event_name": "PostToolUse",
            "tool_name": "apply_patch",
            "tool_input": {"command": "*** Begin Patch\n*** Add File: .agents/skills/example/SKILL.md\n*** End Patch"},
        }
        with mock.patch("sys.stdin", io.StringIO(json.dumps(event))), mock.patch("sys.stdout", new_callable=io.StringIO) as output:
            self.assertEqual(0, main(["post-tool-use"]))
        self.assertIn("A project skill changed.", json.loads(output.getvalue())["systemMessage"])

    def test_stdin_stdout_session_start_fixture(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "project.yaml").write_text("schema_version: 1\n", encoding="utf-8")
            event = {"hook_event_name": "SessionStart", "cwd": directory}
            git_results = [
                subprocess.CompletedProcess([], 0, "main\n" + directory + "\n", ""),
                subprocess.CompletedProcess([], 0, "?? project.yaml\n", ""),
            ]
            with mock.patch("subprocess.run", side_effect=git_results), mock.patch("sys.stdin", io.StringIO(json.dumps(event))), mock.patch("sys.stdout", new_callable=io.StringIO) as output:
                self.assertEqual(0, main(["session-start"]))
        payload = json.loads(output.getvalue())
        self.assertEqual("SessionStart", payload["hookSpecificOutput"]["hookEventName"])
        self.assertIn("Working tree:", payload["hookSpecificOutput"]["additionalContext"])

    def test_stdin_stdout_denial_fixture(self) -> None:
        event = {
            "hook_event_name": "PreToolUse",
            "tool_name": "Bash",
            "tool_input": {"command": "git push origin main --force"},
        }
        with mock.patch("sys.stdin", io.StringIO(json.dumps(event))), mock.patch("sys.stdout", new_callable=io.StringIO) as output:
            self.assertEqual(0, main(["pre-tool-use"]))
        payload = json.loads(output.getvalue())
        decision = payload["hookSpecificOutput"]
        self.assertEqual("deny", decision["permissionDecision"])
        self.assertEqual("PreToolUse", decision["hookEventName"])
        self.assertIsNone(pre_tool_use_decision({
            "hook_event_name": "PreToolUse",
            "tool_name": "apply_patch",
            "tool_input": {"command": "rm -rf build"},
        }))


def main(argv: list[str]) -> int:
    if argv == ["--self-test"]:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(HookFixtures)
        return 0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1
    if len(argv) != 1 or argv[0] not in HOOK_ACTIONS.values():
        return 2
    try:
        event = json.load(sys.stdin)
    except (json.JSONDecodeError, OSError):
        return 0  # Fail open on malformed input; Codex still owns permissions.
    if not isinstance(event, dict):
        return 0
    return dispatch(argv[0], event)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
