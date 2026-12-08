from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
STUDIO = ROOT / "resources/studio/scripts"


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
            root = Path(git).parents[1]
            return {**os.environ, "PATH": str(root / "usr/bin") + os.pathsep + str(root / "bin") + os.pathsep + os.environ.get("PATH", "")}
    return None


class StageWriteTests(unittest.TestCase):
    def setUp(self) -> None:
        scratch = ROOT / ".scratch"
        scratch.mkdir(exist_ok=True)
        self.tmp = tempfile.TemporaryDirectory(prefix="stage-write-", dir=scratch)
        self.addCleanup(self.tmp.cleanup)
        self.project = Path(self.tmp.name)
        (self.project / "production").mkdir()
        (self.project / "production/stage.txt").write_text("legacy marker", encoding="utf-8")
        (self.project / "project.yaml").write_text("project:\n  stage: Concept\n", encoding="utf-8")

    def run_script(self, script: str, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([bash_executable(), shell_path(STUDIO / script), *args, "--root", shell_path(self.project)], capture_output=True, text=True, env=shell_environment())

    def test_confirmed_stage_write_updates_only_shared_yaml_and_reads_it_back(self) -> None:
        result = self.run_script("set-stage.sh", "Systems Design")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("stage_yaml\tSystems Design\tproject.yaml", result.stdout)
        self.assertNotIn("stage_txt", result.stdout)
        self.assertEqual("Systems Design", (self.project / "project.yaml").read_text().split("stage: ", 1)[1].strip())
        self.assertEqual("legacy marker", (self.project / "production/stage.txt").read_text())

    def test_config_set_routes_stage_through_single_writer(self) -> None:
        result = self.run_script("config-set.sh", "project.stage", "Production")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("stage_yaml\tProduction\tproject.yaml", result.stdout)
        self.assertIn("stage: Production", (self.project / "project.yaml").read_text())
        self.assertEqual("legacy marker", (self.project / "production/stage.txt").read_text())

    def test_creating_project_yaml_uses_plugin_version(self) -> None:
        (self.project / "project.yaml").unlink()
        result = self.run_script("set-stage.sh", "Concept")
        self.assertEqual(0, result.returncode, result.stderr)
        plugin = json.loads((ROOT / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
        project_yaml = (self.project / "project.yaml").read_text(encoding="utf-8")
        self.assertRegex(project_yaml, rf"(?m)^  version: {plugin['version']}$")


if __name__ == "__main__":
    unittest.main()
