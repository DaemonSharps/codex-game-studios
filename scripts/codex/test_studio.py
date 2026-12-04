"""Exercise the installed and project-local Studio command entry points."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import studio


STUDIO = Path(__file__).with_name("studio.py")


class StudioCommandTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="studio test ")
        self.addCleanup(scratch.cleanup)
        self.scratch = Path(scratch.name).resolve()
        self.project = self.scratch / "Игра с пробелами"
        self.project.mkdir()
        self.active = self.package("local")
        self.other = self.package("99.0.0")

    def package(self, version):
        package = self.scratch / "cache" / version
        manifest = package / ".codex-plugin" / "plugin.json"
        manifest.parent.mkdir(parents=True)
        manifest.write_text('{"name":"codex-game-studios"}', encoding="utf-8")
        launcher = package / "scripts" / "codex" / "studio.py"
        launcher.parent.mkdir(parents=True)
        shutil.copyfile(STUDIO, launcher)
        shutil.copyfile(STUDIO.with_name("studio_config.py"), launcher.with_name("studio_config.py"))
        helper = package / ".codex" / "game-studios" / "hooks" / "yaml-helper.sh"
        helper.parent.mkdir(parents=True)
        helper.touch()
        return package

    def invoke(self, script, *args, package=None, cwd=None):
        env = os.environ.copy()
        env.pop("STUDIO_PACKAGE_ROOT", None)
        if package is not None:
            env["STUDIO_PACKAGE_ROOT"] = str(package)
        return subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(script), *args],
            cwd=cwd or self.project,
            env=env,
            capture_output=True,
            encoding="utf-8",
            timeout=15,
        )

    def test_installed_launcher_uses_its_package_even_with_another_configured(self):
        result = self.invoke(
            self.active / "scripts/codex/studio.py",
            "--project", str(self.project), "path", "hooks/yaml-helper.sh",
            package=self.other,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.strip(),
            (self.active / ".codex/game-studios/hooks/yaml-helper.sh").as_posix(),
        )

    def test_project_launcher_requires_package_selection(self):
        copied = self.project / "scripts/codex/studio.py"
        copied.parent.mkdir(parents=True)
        shutil.copyfile(STUDIO, copied)
        unspecified = self.invoke(copied, "path")
        self.assertNotEqual(unspecified.returncode, 0)
        self.assertIn("--package", unspecified.stderr)

        explicit = self.invoke(copied, "--package", str(self.active), "path")
        self.assertEqual(explicit.returncode, 0, explicit.stderr)
        self.assertEqual(explicit.stdout.strip(), (self.active / ".codex/game-studios").as_posix())

    def test_config_uses_explicit_game_directory_and_does_not_run_empty_bash_helper(self):
        (self.project / "project.yaml").write_text("engine:\n  name: Web\n", encoding="utf-8")
        result = self.invoke(
            self.active / "scripts/codex/studio.py",
            "--project", str(self.project), "resolve-config", "--keys", "engine",
            cwd=self.scratch,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("engine: Web (project.yaml)", result.stdout)


class StudioRuntimeTests(unittest.TestCase):
    def setUp(self):
        try:
            studio.find_bash()
        except RuntimeError as error:
            self.skipTest(str(error))
        temporary = tempfile.TemporaryDirectory(prefix="studio runtime ")
        self.addCleanup(temporary.cleanup)
        self.project = Path(temporary.name) / "Игра с пробелами"
        self.project.mkdir()

    def run_studio(self, *args, status=0):
        result = subprocess.run(
            [sys.executable, "-B", str(STUDIO), "--project", str(self.project), *args],
            capture_output=True, encoding="utf-8", timeout=30,
        )
        self.assertEqual(status, result.returncode, result.stdout + result.stderr)
        return result.stdout

    def test_project_state_uses_shared_layout_and_ignores_locked_local_engine(self):
        (self.project / "project.yaml").write_text("engine:\n  name: Web\n  code_root: .\n", encoding="utf-8")
        (self.project / "project.local.yaml").write_text("engine:\n  name: Godot\n", encoding="utf-8")
        (self.project / "main.ts").touch()
        support = self.project / ".codex"
        support.mkdir()
        (support / "support.ts").touch()

        state = self.run_studio("helper", "project-state.sh")

        self.assertIn("engine\tWeb\tproject.yaml", state)
        self.assertIn("code_root\t.\tengine.code_root", state)
        self.assertIn("source_files\t1\t.", state)
        config = self.run_studio("resolve-config", "--keys", "engine_row")
        self.assertIn("code_root=.(engine.code_root)", config)

    def test_playwright_files_appear_only_after_test_setup_and_keep_user_files(self):
        config = self.project / "playwright.config.ts"
        test = self.project / "tests/integration/boot.spec.ts"
        helper = self.project / ".codex/game-studios/scripts/page-shot.sh"
        workflow = self.project / ".github/workflows/tests.yml"
        self.run_studio("helper", "web-scaffold.sh")

        for path in (config, test, helper, workflow):
            self.assertFalse(path.exists(), path)
        plan = self.run_studio("helper", "test-scaffold.sh", "web", "--dry-run")
        for path in (config, test, helper, workflow):
            self.assertIn(f"WOULD_CREATE\t{path.relative_to(self.project).as_posix()}", plan)
            self.assertFalse(path.exists(), path)
        self.run_studio("helper", "test-scaffold.sh", "web")
        for path in (config, test, helper, workflow):
            self.assertTrue(path.is_file(), path)

        custom = {
            config: "// User's Playwright configuration uses scripts/page-shot.sh.\n",
            workflow: "# User's workflow.\n",
            self.project / "package.json": (self.project / "package.json").read_text(encoding="utf-8") + "\n",
            self.project / "package-lock.json": (self.project / "package-lock.json").read_text(encoding="utf-8") + "\n",
        }
        for path, contents in custom.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(contents, encoding="utf-8")
        helper.unlink()
        for _ in range(2):
            self.run_studio("helper", "test-scaffold.sh", "web")
            self.assertTrue(test.is_file())
            self.assertTrue(helper.is_file())
            for path, contents in custom.items():
                self.assertEqual(contents, path.read_text(encoding="utf-8"), path)

    def test_test_setup_keeps_an_alternative_playwright_configuration_active(self):
        self.run_studio("helper", "web-scaffold.sh")
        config = self.project / "playwright.config.js"
        config.write_text('export default { testDir: "browser-tests" };\n', encoding="utf-8")
        plan = self.run_studio("helper", "test-scaffold.sh", "web", "--dry-run", status=3)
        self.assertIn("EXISTS\tplaywright.config.js", plan)
        self.assertIn("SKIPPED\t.github/workflows/tests.yml\tverify the existing Playwright configuration", plan)

        self.run_studio("helper", "test-scaffold.sh", "web", status=3)
        self.assertFalse((self.project / "playwright.config.ts").exists())
        self.assertFalse((self.project / "tests/integration/boot.spec.ts").exists())
        self.assertEqual('export default { testDir: "browser-tests" };\n', config.read_text(encoding="utf-8"))

    def test_test_setup_flags_custom_npm_test_before_generating_a_browser_ci_job(self):
        (self.project / "package.json").write_text(
            '{"scripts":{"test":"vitest run"},"devDependencies":{"vitest":"5.0.5","@playwright/test":"1.64.1"}}',
            encoding="utf-8",
        )
        workflow = self.project / ".github/workflows/tests.yml"
        no_lock = self.run_studio("helper", "test-scaffold.sh", "web", "--dry-run", status=3)
        self.assertIn("SKIPPED\t.github/workflows/tests.yml\tCI requires package-lock.json", no_lock)
        (self.project / "package-lock.json").write_text('{"lockfileVersion":3}', encoding="utf-8")

        for options in (("--dry-run",), ()):
            result = self.run_studio("helper", "test-scaffold.sh", "web", *options, status=3)
            self.assertIn("SKIPPED\t.github/workflows/tests.yml\tverify the existing npm test commands", result)
            self.assertFalse(workflow.exists())

    def test_architecture_registry_component_previews_and_creates_only_missing_registry(self):
        setup = STUDIO.with_name("setup_project.py")
        command = [sys.executable, "-B", str(setup), "--project", str(self.project), "--component", "architecture-registry"]
        registry = self.project / "docs/registry/architecture.yaml"

        preview = subprocess.run(command, capture_output=True, encoding="utf-8", check=True, timeout=15)
        self.assertIn("Add: docs/registry/architecture.yaml", preview.stdout)
        self.assertFalse(registry.exists())
        subprocess.run(command + ["--apply"], capture_output=True, check=True, timeout=15)
        self.assertTrue(registry.is_file())
        self.assertFalse((self.project / "project.yaml").exists())
        registry.write_text("# User registry\n", encoding="utf-8")
        subprocess.run(command + ["--apply"], capture_output=True, check=True, timeout=15)
        self.assertEqual("# User registry\n", registry.read_text(encoding="utf-8"))

    def test_write_guard_reports_when_the_configuration_reader_is_missing(self):
        package = self.project.parent / "partial package"
        runtime = package / ".codex/game-studios"
        source = STUDIO.parents[2] / ".codex/game-studios"
        for path in ("hooks/yaml-helper.sh", "scripts/write-guard.sh"):
            target = runtime / path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / path, target)
        (self.project / "project.yaml").write_text("modes:\n  rigor: minimal\n", encoding="utf-8")
        environment = {**os.environ, "STUDIO_PYTHON": sys.executable, "STUDIO_PACKAGE_ROOT": package.as_posix()}
        result = subprocess.run(
            [studio.find_bash(), (runtime / "scripts/write-guard.sh").as_posix(), "--root", self.project.as_posix(), "config", "project.yaml"],
            cwd=self.project, env=environment, capture_output=True, encoding="utf-8", check=True, timeout=15,
        )
        self.assertIn("SKIPPED\tconfig\tpackaged Python schema reader is unavailable", result.stdout)
        self.assertNotIn("checked\tproject.yaml\tconfig", result.stdout)


if __name__ == "__main__":
    unittest.main()
