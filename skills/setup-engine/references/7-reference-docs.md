# $setup-engine — Engine reference coverage

## Read the effective pages

Read the selected engine and version from `project.yaml`. Use the reference resolver described in `SKILL.md` for `VERSION.md` and the pages relevant to the project's engine features. The packaged reference is shared. Each page under `.game-studios/engine-reference/<engine>/` overrides only the page with that relative name; other pages still come from the plugin.

- When the effective documentation covers the selected pin, reuse it. Report the installed binary probe separately; a setup date or a probe result alone does not require a project reference page.
- When the documented version differs, cite both the project pin and the documented version. Verify changed APIs against official documentation for the project's actual version. Ask before changing an existing override, especially one targeting a newer version.
- When the version or sources cannot be verified, report exactly which claims remain unverified. A baseline for another version cannot establish that the game's API works.
- On Web, read `references/web.md` W1 or W4 according to the project type.

## Write project-specific changes

When verified changes or project guidance are needed, propose the affected relative pages and source URLs. After approval, edit an existing override in place. For a new override of a packaged page, start from that one effective page, retain relevant guidance and add the verified differences. For a new subject, create just that page. All writes go under `.game-studios/engine-reference/<engine>/<relative-page>`. Compare the result with the effective text before writing; when it is identical, skip the write. Keep the project's engine selection in `project.yaml`.

Use `VERSION.md` for a documented release span, version and verified risk assessment. Add breaking changes, deprecated APIs with replacements and current practices only to the applicable pages. Put a new subsystem under `modules/` only when there is sourced guidance to record. Record source URLs, dates and the exact versions they cover; identify any information the source did not establish.

Resolve changed pages again and verify the selected absolute paths and contents. Include the relative paths of any project overrides in the setup report.
