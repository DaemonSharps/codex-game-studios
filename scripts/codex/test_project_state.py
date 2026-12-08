from __future__ import annotations

import subprocess
import shutil
import sys
import os
import tempfile
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "resources/studio/scripts/project-state.sh"


def shell_path(path: Path) -> str:
    value = path.as_posix()
    if sys.platform == "win32" and len(value) > 1 and value[1] == ":":
        return f"/{value[0].lower()}{value[2:]}"
    return value


def bash_executable() -> str:
    if sys.platform == "win32":
        git = shutil.which("git")
        if git:
            bundled = Path(git).parents[1] / "usr/bin/bash.exe"
            if bundled.is_file():
                return str(bundled)
    return "bash"


def shell_environment() -> dict[str, str] | None:
    if sys.platform == "win32":
        git = shutil.which("git")
        if git:
            git_root = Path(git).parents[1]
            shell_path = str(git_root / "usr/bin") + os.pathsep + str(git_root / "bin")
            return {**os.environ, "PATH": shell_path + os.pathsep + os.environ.get("PATH", "")}
    return None


class ProjectStateStageTests(unittest.TestCase):
    def setUp(self) -> None:
        scratch = ROOT / ".scratch"
        scratch.mkdir(parents=True, exist_ok=True)
        self.directory = tempfile.TemporaryDirectory(prefix="project-state-test-", dir=scratch)
        self.project = Path(self.directory.name)
        self.addCleanup(lambda path=self.project: self.assertFalse(path.exists(), "temporary project should be removed after the test"))
        self.addCleanup(self.directory.cleanup)
        self.assertEqual(scratch.resolve(), self.project.parent.resolve(), "Git Bash test root must be inside the repository's ignored .scratch directory")

    def stage_rows(self) -> dict[str, tuple[str, str]]:
        result = self.run_stage()
        if result.returncode:
            raise subprocess.CalledProcessError(result.returncode, result.args, result.stdout, result.stderr)
        return {
            columns[0]: (columns[1], columns[2])
            for line in result.stdout.splitlines()
            if len(columns := line.split("\t")) == 3
        }

    def run_stage(self) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [bash_executable(), shell_path(SCRIPT), "--stage", "--root", shell_path(self.project)],
            capture_output=True,
            text=True,
            env=shell_environment(),
        )

    def test_reads_shared_stage_and_does_not_read_legacy_file_when_unset(self) -> None:
        (self.project / "production").mkdir()
        (self.project / "production/stage.txt").write_text("Production\n", encoding="utf-8")
        (self.project / "project.yaml").write_text("project:\n  stage: Systems Design\n", encoding="utf-8")
        (self.project / "project.local.yaml").write_text("project:\n  stage: Production\n", encoding="utf-8")
        self.assertEqual(("Systems Design", "project.yaml"), self.stage_rows()["stage"])

        (self.project / "project.yaml").write_text("project: {}\n", encoding="utf-8")
        rows = self.stage_rows()
        self.assertEqual(("-", "unset"), rows["stage"])
        self.assertEqual(("-", "unset"), rows["phase"])
        self.assertEqual(("Production", "not locally overridable"), rows["stage_local"])

    def test_unknown_project_stage_is_an_error_and_never_uses_legacy_stage(self) -> None:
        (self.project / "production").mkdir()
        (self.project / "production/stage.txt").write_text("Production\n", encoding="utf-8")
        (self.project / "project.yaml").write_text("project:\n  stage: Experimental\n", encoding="utf-8")

        result = self.run_stage()

        self.assertEqual(3, result.returncode)
        self.assertIn("Experimental", result.stderr)
        self.assertIn("Concept|Systems Design|Technical Setup|Pre-Production|Production|Polish|Release", result.stderr)
        rows = {line.split("\t")[0]: line.split("\t")[1:] for line in result.stdout.splitlines()}
        self.assertEqual(["Experimental", "invalid: project.yaml"], rows["stage"])
        self.assertEqual(["-", "unset"], rows["phase"])


if __name__ == "__main__":
    unittest.main()
