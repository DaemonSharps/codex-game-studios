from __future__ import annotations

import contextlib
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts.codex import studio_config


class ConfigParserTests(unittest.TestCase):
    def test_reads_bom_crlf_variable_indentation_and_quoted_values(self) -> None:
        parsed = studio_config._parse_yaml(
            "\ufeffmodes:\r\n"
            "   rigor: standard\r\n"
            "   review_mode: \"full\" # note\r\n"
            "project:\r\n"
            "   stage: Systems Design\r\n"
            "items: [one, 'two, too', \"three\"]\r\n"
        )

        self.assertEqual("standard", studio_config._get_path(parsed.data, "modes.rigor"))
        self.assertEqual("full", studio_config._get_path(parsed.data, "modes.review_mode"))
        self.assertEqual("Systems Design", studio_config._get_path(parsed.data, "project.stage"))
        self.assertEqual(["one", "two, too", "three"], parsed.data["items"])

    def test_merges_repeated_mapping_blocks_and_keeps_last_repeated_value(self) -> None:
        parsed = studio_config._parse_yaml(
            "modes:\n"
            "  rigor: minimal\n"
            "modes:\n"
            "  review_mode: full\n"
            "  rigor: standard\n"
        )

        self.assertEqual("standard", studio_config._get_path(parsed.data, "modes.rigor"))
        self.assertEqual("full", studio_config._get_path(parsed.data, "modes.review_mode"))
        self.assertEqual(
            [
                ("modes", [(1, "map"), (3, "map")]),
                ("modes.rigor", [(2, "value"), (5, "value")]),
            ],
            parsed.duplicates,
        )

    def test_block_scalar_text_is_preserved_and_not_parsed_as_settings(self) -> None:
        parsed = studio_config._parse_yaml(
            "notes: |\n"
            "  modes:\n"
            "    rigor: full\n"
            "  keep this line\n"
            "modes:\n"
            "  rigor: standard\n"
        )

        self.assertEqual("modes:\n  rigor: full\nkeep this line\n", parsed.data["notes"])
        self.assertEqual("standard", studio_config._get_path(parsed.data, "modes.rigor"))

    def test_block_scalar_participates_in_duplicate_leaf_diagnostics(self) -> None:
        parsed = studio_config._parse_yaml(
            "notes: original\nnotes: |-\n  second\nnotes: final\n"
        )

        self.assertEqual("final", parsed.data["notes"])
        self.assertEqual(4, parsed.leaf_lines["notes"])
        self.assertEqual([("notes", [(1, "value"), (2, "value"), (4, "value")])], parsed.duplicates)

        block_last = studio_config._parse_yaml("notes: original\nnotes: |-\n  replacement\n")
        self.assertEqual("replacement", block_last.data["notes"])
        self.assertEqual(2, block_last.leaf_lines["notes"])

    def test_block_styles_preserve_paragraphs_indentation_and_chomping(self) -> None:
        parsed = studio_config._parse_yaml(
            "folded: >\n  first\n  line\n\n  paragraph\n    indented\n  final\n\n"
            "stripped: |-\n  first\n\n  final\n\n"
            "kept: |2+\n  first\n\n"
            "empty: |\n"
        )

        self.assertEqual("first line\nparagraph\n  indented\nfinal\n", parsed.data["folded"])
        self.assertEqual("first\n\nfinal", parsed.data["stripped"])
        self.assertEqual("first\n\n", parsed.data["kept"])
        self.assertEqual("", parsed.data["empty"])
        self.assertEqual("no newline", studio_config._parse_yaml("text: |\n  no newline").data["text"])

    def test_tab_indentation_is_reported_and_line_is_ignored(self) -> None:
        parsed = studio_config._parse_yaml("modes:\n\tworkflow: full\n")

        self.assertEqual([2], parsed.tab_lines)
        self.assertIsNone(studio_config._get_path(parsed.data, "modes.workflow"))

    def test_yaml_arrays_and_nested_lists_are_parsed(self) -> None:
        parsed = studio_config._parse_yaml(
            "modes:\n"
            "  automation_always_ask:\n"
            "    - scope_changes\n"
            "    - schema_changes\n"
            "platform:\n"
            "  targets: [Web, PC]\n"
        )

        self.assertEqual(["scope_changes", "schema_changes"], studio_config._get_path(parsed.data, "modes.automation_always_ask"))
        self.assertEqual(["Web", "PC"], studio_config._get_path(parsed.data, "platform.targets"))

    def test_duplicate_block_list_replaces_old_items_and_allows_indentless_items(self) -> None:
        parsed = studio_config._parse_yaml(
            "modes:\n"
            "  automation_always_ask:\n"
            "    - architecture_decisions\n"
            "  automation_always_ask:\n"
            "  - external_calls\n"
        )

        self.assertEqual(["external_calls"], studio_config._get_path(parsed.data, "modes.automation_always_ask"))
        self.assertEqual([], parsed.malformed_lines)
        self.assertEqual([("modes.automation_always_ask", [(2, "value"), (4, "value")])], parsed.duplicates)

    def test_inline_mapping_reports_duplicate_field_on_its_source_line(self) -> None:
        parsed = studio_config._parse_yaml("modes: {rigor: minimal, rigor: full}\n")

        self.assertEqual("full", studio_config._get_path(parsed.data, "modes.rigor"))
        self.assertEqual([("modes.rigor", [(1, "value"), (1, "value")])], parsed.duplicates)

    def test_repeated_flow_and_block_mappings_merge_recursively(self) -> None:
        parsed = studio_config._parse_yaml(
            "engine:\n  name: Godot\n"
            "engine: {version: 4.7.2, options: {renderer: mobile}}\n"
            "engine: {language: GDScript, options: {renderer: gl, quality: high}}\n"
        )

        self.assertEqual(
            {"engine": {"name": "Godot", "version": "4.7.2", "language": "GDScript", "options": {"renderer": "gl", "quality": "high"}}},
            parsed.data,
        )
        self.assertIn(("engine.options.renderer", [(3, "value"), (4, "value")]), parsed.duplicates)
        self.assertEqual(4, parsed.leaf_lines["engine.options.renderer"])

    def test_multiline_quoted_text_folds_without_consuming_the_next_setting(self) -> None:
        parsed = studio_config._parse_yaml(
            'first: "одна строка\n  вторая строка\n\n  новый абзац" # comment\n'
            "second: 'one\n  two'\n"
            "last: value\n"
        )

        self.assertEqual("одна строка вторая строка\nновый абзац", parsed.data["first"])
        self.assertEqual("one two", parsed.data["second"])
        self.assertEqual("value", parsed.data["last"])
        self.assertEqual([], parsed.malformed_lines)

    def test_apostrophes_in_plain_values_do_not_hide_yaml_comments_or_list_boundaries(self) -> None:
        parsed = studio_config._parse_yaml(
            "engine:\n  path: C:/Sam's Games/Godot.exe # portable install\n"
            "  code_root: Children's games # ADR\n"
            '  profiles: [Sam\'s build, "local # test"] # named builds\n'
        )

        self.assertEqual("C:/Sam's Games/Godot.exe", parsed.data["engine"]["path"])
        self.assertEqual("Children's games", parsed.data["engine"]["code_root"])
        self.assertEqual(["Sam's build", "local # test"], parsed.data["engine"]["profiles"])

    def test_colons_in_block_list_paths_are_preserved(self) -> None:
        parsed = studio_config._parse_yaml(
            "paths:\n  - C:/Sam's Games/Godot.exe # source: portable install\n"
            "  - https://example.test:8443/engines#download # source: docs\n"
            "  - name: Portable installation\n"
        )

        self.assertEqual(
            ["C:/Sam's Games/Godot.exe", "https://example.test:8443/engines#download", {"name": "Portable installation"}],
            parsed.data["paths"],
        )


class ResolveConfigTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.project = Path(self.directory.name)

    def write(self, name: str, content: str) -> None:
        (self.project / name).write_text(content, encoding="utf-8", newline="")

    def test_project_stage_comes_only_from_project_yaml_and_can_remain_unset(self) -> None:
        (self.project / "production").mkdir()
        (self.project / "production/stage.txt").write_text("Production\n", encoding="utf-8")
        self.write("project.yaml", "project:\n  stage: Systems Design\n")

        configured = studio_config.resolve_config(self.project, keys=["project.stage"])
        self.assertIn("project.stage: Systems Design (project.yaml)", configured)

        self.write("project.yaml", "project: {}\n")
        unset = studio_config.resolve_config(self.project, keys=["project.stage"])
        self.assertIn("project.stage: not set (unset)", unset)
        self.assertEqual("Production\n", (self.project / "production/stage.txt").read_text(encoding="utf-8"))

    def test_project_stage_local_override_is_ignored_and_diagnosed(self) -> None:
        self.write("project.yaml", "project:\n  stage: Systems Design\n")
        self.write("project.local.yaml", "project:\n  stage: Release\n")

        result = studio_config.resolve_config(self.project, keys=["project.stage"])

        self.assertIn("project.stage: Systems Design (project.yaml)", result)
        self.assertIn("local: not locally overridable, ignored — project.stage", result)

    def test_unknown_project_stage_is_preserved_and_reports_allowed_values(self) -> None:
        self.write("project.yaml", "project:\n  stage: Experimental\n")

        result = studio_config.resolve_config(self.project, keys=["project.stage"])

        self.assertIn("project.stage: Experimental (project.yaml)", result)
        self.assertIn("project.stage: 'Experimental' is not a valid value (expected: Concept|Systems Design|Technical Setup|Pre-Production|Production|Polish|Release)", result)

    def test_resolves_local_yaml_project_yaml_rigor_and_legacy_in_order(self) -> None:
        self.write(
            "project.yaml",
            "modes:\n"
            "  rigor: standard\n"
            "  workflow: full\n"
            "  automation: collaborative\n"
            "docs:\n"
            "  density: terse\n"
            "team:\n"
            "  size: small\n",
        )
        self.write("project.local.yaml", "modes:\n  automation: autonomous\n  review_mode: solo\n")
        (self.project / "production").mkdir()
        (self.project / "production/review-mode.txt").write_text("full\n", encoding="utf-8")

        result = studio_config.resolve_config(self.project, keys=["rigor", "workflow", "docs.density", "automation", "review_mode", "team.size"])

        self.assertIn("rigor: standard (project.yaml)", result)
        self.assertIn("workflow: full (project.yaml)", result)
        self.assertIn("docs.density: terse (project.yaml)", result)
        self.assertIn("automation: autonomous (project.local.yaml)", result)
        self.assertIn("review_mode: solo (project.local.yaml)", result)
        self.assertIn("team.size: small (project.yaml)", result)

    def test_rigor_fills_only_missing_fronted_settings_and_invalid_enum_falls_through(self) -> None:
        self.write("project.yaml", "modes:\n  rigor: full\n  workflow: invalid\n")

        result = studio_config.resolve_config(self.project, keys=["workflow", "docs.density", "review_mode"])

        self.assertIn("workflow: full (rigor:full)", result)
        self.assertIn("docs.density: thorough (rigor:full)", result)
        self.assertIn("review_mode: full (rigor:full)", result)
        self.assertIn("modes.workflow: 'invalid' is not a valid value", result)

    def test_orphan_local_and_locked_overrides_are_reported_but_not_applied(self) -> None:
        self.write("project.local.yaml", "modes:\n  automation: guided\n  rigor: full\n")

        result = studio_config.resolve_config(self.project, keys=["automation", "rigor"])

        self.assertIn("automation: collaborative (default)", result)
        self.assertIn("project.local.yaml exists but project.yaml is missing", result)
        self.assertIn("local: not locally overridable, ignored — modes.rigor", result)

    def test_missing_and_empty_project_yaml_have_distinct_notes(self) -> None:
        missing = studio_config.resolve_config(self.project)
        self.assertIn("project.yaml absent — defaults in use", missing)

        self.write("project.yaml", "")
        empty = studio_config.resolve_config(self.project)
        self.assertIn("project.yaml is EMPTY — defaults in use", empty)
        self.assertNotIn("project.yaml absent", empty)

    def test_engine_layout_ignores_locked_local_values(self) -> None:
        self.write("project.yaml", "engine:\n  name: Web\n")
        self.write("project.local.yaml", "engine:\n  name: Godot\n  code_root: Assets\n")
        result = studio_config.resolve_config(self.project, keys=["engine", "engine_row"])

        self.assertIn("engine: Web (project.yaml)", result)
        self.assertIn("engine_row: engine=Web(project.yaml) code_root=src(engine.name)", result)
        self.assertIn('test="npm test"', result)
        self.assertIn("engine.code_root, engine.name", result)
        with patch.dict(os.environ, STUDIO_PROJECT_ROOT=str(self.project)):
            with contextlib.redirect_stdout(io.StringIO()) as value:
                self.assertEqual(0, studio_config.helper_main(["get_effective_yaml_key", "engine.name"]))
            self.assertEqual("Web", value.getvalue())

    def test_invalid_engine_does_not_read_technical_preferences(self) -> None:
        legacy = self.project / ".game-studios/docs/technical-preferences.md"
        legacy.parent.mkdir(parents=True)
        legacy.write_text("- **Engine**: Godot 4.7\n- **Language**: GDScript\n", encoding="utf-8")
        self.write("project.yaml", "engine:\n  name: Gdoot\n")

        result = studio_config.resolve_config(self.project, keys=["engine", "engine_values", "engine_row"])

        self.assertIn("engine: unset (set engine.name in project.yaml)", result)
        self.assertIn("engine_values: name=unset version=unset language=unset", result)
        self.assertIn("engine_row: engine=unset code_root=unset", result)
        self.assertIn("engine.name: 'Gdoot' is not a valid value", result)

    def test_engine_version_and_language_come_from_project_yaml(self) -> None:
        self.write("project.yaml", "engine:\n  version: 4.8\n  language: C# .NET\n")

        result = studio_config.resolve_config(self.project, keys=["engine_values"])

        self.assertIn("engine_values: name=unset version=4.8(project.yaml) language=C# .NET(project.yaml)", result)

    def test_code_root_validation_matches_the_project_layout_contract(self) -> None:
        (self.project / "src").mkdir()
        detected = studio_config.resolve_config(self.project, keys=["engine_row"])
        self.assertIn("code_root=src(detected)", detected)
        (self.project / "Assets").mkdir()
        ambiguous = studio_config.resolve_config(self.project, keys=["engine_row"])
        self.assertIn("code_root=unset", ambiguous)

        for value, reason in ((self.project.as_posix() + "/src", "absolute path"), ("SRC", "spelled 'src'"), ("src/../Assets", "'..' not allowed")):
            with self.subTest(value=value):
                self.write("project.yaml", f"engine:\n  name: Web\n  code_root: '{value}'\n")
                result = studio_config.resolve_config(self.project, keys=["engine_row"])
                self.assertIn("code_root=invalid(", result)
                self.assertIn(reason, result)

    def test_named_system_override_is_emitted_alongside_requested_lines(self) -> None:
        self.write("project.yaml", "modes:\n  rigor: standard\nworkflow_overrides:\n  system_overrides:\n    combat: full\n")

        result = studio_config.resolve_config(self.project, keys=["workflow"], system="combat")

        self.assertIn("workflow: standard (rigor:standard)", result)
        self.assertIn("workflow[combat]: full (system_overrides)", result)
        self.assertNotIn("system_overrides:", result)

    def test_testing_strict_reports_configured_state_without_skill_defaults(self) -> None:
        self.write("project.yaml", "testing:\n  strict: false\n")
        self.write("project.local.yaml", "testing:\n  strict:\n    logic: true\n    config: invalid\n")

        result = studio_config.resolve_config(self.project, keys=["testing.strict"])

        self.assertIn("testing.strict: logic=true integration=false visual=false ui=false config=false", result)
        self.assertIn("testing.strict.config: 'invalid' is not a valid value", result)

    def test_duplicate_and_tab_diagnostics_preserve_resolved_values(self) -> None:
        self.write("project.yaml", "modes:\n  rigor: minimal\nmodes:\n  rigor: standard\t\n")

        result = studio_config.resolve_config(self.project, keys=["rigor"])

        self.assertIn("rigor: standard (project.yaml)", result)
        self.assertIn("duplicate key `modes`", result)

    def test_cli_writes_utf8_and_preserves_compact_key_output(self) -> None:
        self.write("project.yaml", "modes:\n  rigor: full\n")
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            status = studio_config.main(["--project", str(self.project), "--keys", "rigor,workflow"])

        self.assertEqual(0, status)
        self.assertIn("rigor: full (project.yaml)", output.getvalue())
        self.assertIn("workflow: full (rigor:full)", output.getvalue())
        self.assertNotIn("=== Codex Game Studios Config", output.getvalue())

    def test_legacy_helper_entry_points_share_python_parser_and_resolver(self) -> None:
        self.write("project.yaml", "modes:\n  rigor: standard\n  automation: guided\n")
        self.write("project.local.yaml", "modes:\n  automation: autonomous\n")
        prior_root = os.environ.get("STUDIO_PROJECT_ROOT")
        os.environ["STUDIO_PROJECT_ROOT"] = str(self.project)
        self.addCleanup(lambda: os.environ.pop("STUDIO_PROJECT_ROOT", None) if prior_root is None else os.environ.__setitem__("STUDIO_PROJECT_ROOT", prior_root))
        with contextlib.redirect_stdout(io.StringIO()) as output:
            status = studio_config.helper_main(["resolve_setting", "modes.automation"])

        self.assertEqual(0, status)
        self.assertEqual("autonomous\tproject.local.yaml", output.getvalue())
        parsed = studio_config._parse_yaml("labels: [alpha, 'two, parts']\n")
        self.assertEqual(["alpha", "two, parts"], studio_config._get_path(parsed.data, "labels"))

    def test_helper_array_and_validation_contracts(self) -> None:
        self.write("project.yaml", "labels: [alpha, 'two, parts']\nmodes:\n  rigor: typo\n")
        with contextlib.redirect_stdout(io.StringIO()) as output:
            code = studio_config.helper_main(["get_yaml_array", str(self.project / "project.yaml"), "labels"])
        self.assertEqual(0, code)
        self.assertEqual("alpha\ntwo, parts\n", output.getvalue())
        with contextlib.redirect_stderr(io.StringIO()) as errors:
            code = studio_config.helper_main(["validate_yaml_enum", str(self.project / "project.yaml")])
        self.assertEqual(1, code)
        self.assertIn("modes.rigor", errors.getvalue())
        self.write("project.local.yaml", "modes:\n  rigor: minimal\n")
        with contextlib.redirect_stderr(io.StringIO()) as errors:
            code = studio_config.helper_main(["validate_local_scope", str(self.project / "project.local.yaml")])
        self.assertEqual(1, code)
        self.assertIn("`modes.rigor`", errors.getvalue())

    def test_argumentless_helper_operations_execute(self) -> None:
        self.write("project.local.yaml", "features:\n  session_state: off\n")
        with patch.dict(os.environ, STUDIO_PROJECT_ROOT=str(self.project)):
            with contextlib.redirect_stderr(io.StringIO()) as errors:
                self.assertEqual(1, studio_config.helper_main(["validate_local_yaml_base"]))
            self.assertIn("project.yaml is missing", errors.getvalue())
            self.write("project.yaml", "modes:\n  rigor: standard\n")
            self.assertEqual(1, studio_config.helper_main(["session_state_enabled"]))
            with contextlib.redirect_stdout(io.StringIO()) as config:
                self.assertEqual(0, studio_config.helper_main(["resolve_config"]))
            self.assertIn("workflow: standard (rigor:standard)", config.getvalue())
            with contextlib.redirect_stdout(io.StringIO()) as keys:
                self.assertEqual(0, studio_config.helper_main(["config_set_keys"]))
            self.assertIn("modes.rigor", keys.getvalue().splitlines())

    def test_configured_always_ask_list_is_shared_by_report_and_shell_helpers(self) -> None:
        self.write("project.yaml", "modes:\n  automation_always_ask: [version_bumps]\n")
        self.write("project.local.yaml", "modes:\n  automation_always_ask:\n    - architecture_decisions\n    - external_calls\n")

        result = studio_config.resolve_config(self.project, keys=["automation_always_ask"])

        self.assertIn("automation_always_ask: architecture_decisions, external_calls (configured)", result)
        with patch.dict(os.environ, STUDIO_PROJECT_ROOT=str(self.project)):
            self.assertEqual(0, studio_config.helper_main(["is_always_ask_category", "external_calls"]))
            self.assertEqual(1, studio_config.helper_main(["is_always_ask_category", "version_bumps"]))
            with contextlib.redirect_stdout(io.StringIO()) as values:
                self.assertEqual(0, studio_config.helper_main(["get_effective_yaml_array", "modes.automation_always_ask"]))
            self.assertEqual(["architecture_decisions", "external_calls"], values.getvalue().splitlines())

        self.write("project.local.yaml", "modes:\n  automation_always_ask: []\n")
        result = studio_config.resolve_config(self.project, keys=["automation_always_ask"])
        self.assertIn("automation_always_ask: version_bumps (configured)", result)

    def test_config_writer_registry_blocks_invalid_enum_and_new_locked_local_key(self) -> None:
        self.write("project.yaml", "modes:\n  rigor: minimal\n")
        self.write("candidate.yaml", "modes:\n  rigor: impossible\nproject:\n  goal: sell\n")
        prior_root = os.environ.get("STUDIO_PROJECT_ROOT")
        os.environ["STUDIO_PROJECT_ROOT"] = str(self.project)
        self.addCleanup(lambda: os.environ.pop("STUDIO_PROJECT_ROOT", None) if prior_root is None else os.environ.__setitem__("STUDIO_PROJECT_ROOT", prior_root))
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = studio_config.helper_main(["config_write_guard", "project.local.yaml", "candidate.yaml"])

        self.assertEqual(0, code)
        self.assertIn("ENUM\tproject.local.yaml\tmodes.rigor\timpossible\tminimal|standard|full\t2", output.getvalue())
        self.assertIn("NOT_LOCAL\tproject.local.yaml\tmodes.rigor\t2", output.getvalue())
        self.assertIn("NOT_LOCAL\tproject.local.yaml\tproject.goal\t4", output.getvalue())

    def test_scalar_testing_strict_uses_boolean_enum_in_legacy_validator(self) -> None:
        with contextlib.redirect_stderr(io.StringIO()) as errors:
            self.assertEqual(1, studio_config.helper_main(["validate_enum_value", "testing.strict", "typo"]))
        self.assertIn("true|false", errors.getvalue())
        self.assertEqual(0, studio_config.helper_main(["validate_enum_value", "testing.strict", "false"]))

    def test_write_guard_reports_flow_map_line_and_escapes_multiline_value(self) -> None:
        self.write("old.yaml", "modes: {rigor: bogus}\n")
        self.write("block.yaml", "modes:\n  rigor: |\n    bogus\n")

        with patch.dict(os.environ, STUDIO_PROJECT_ROOT=str(self.project)):
            for name, value, line in (("old.yaml", "bogus", 1), ("block.yaml", r"bogus\n", 2)):
                with self.subTest(file=name), contextlib.redirect_stdout(io.StringIO()) as output:
                    self.assertEqual(0, studio_config.helper_main(["config_write_guard", "project.yaml", name]))
                    self.assertEqual([f"ENUM\tproject.yaml\tmodes.rigor\t{value}\tminimal|standard|full\t{line}"], output.getvalue().splitlines())

    def test_config_writer_registry_allows_valid_local_setting(self) -> None:
        self.write("project.yaml", "modes:\n  rigor: minimal\n")
        self.write("candidate.yaml", "modes:\n  automation: guided\n")
        prior_root = os.environ.get("STUDIO_PROJECT_ROOT")
        os.environ["STUDIO_PROJECT_ROOT"] = str(self.project)
        self.addCleanup(lambda: os.environ.pop("STUDIO_PROJECT_ROOT", None) if prior_root is None else os.environ.__setitem__("STUDIO_PROJECT_ROOT", prior_root))
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = studio_config.helper_main(["config_write_guard", "project.local.yaml", "candidate.yaml"])

        self.assertEqual(0, code)
        self.assertEqual("", output.getvalue())


if __name__ == "__main__":
    unittest.main()
