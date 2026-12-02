# $setup-engine — Section 6: Determine Knowledge Gap

> Part of `$setup-engine`. `SKILL.md` names when to read this file; the settings it
> resolved and the rules under its later headings still apply here.

## 6. Determine Knowledge Gap

Compare the selected engine version with the effective VERSION.md and module coverage and the official versioned documentation. The shipped reference timeline begins in May 2025. This date describes the reference set.

- **LOW RISK** — the selected version is covered by verified documentation for the APIs the project uses.
- **MEDIUM RISK** — the project uses an adjacent version and its migration notes still need to be checked.
- **HIGH RISK** — there are breaking changes, the pinned version lacks verified coverage, or the required versioned source could not be consulted.

Name the pin, what was verified, and any gap. For Web, check the shipped reference against the scaffold and the selected starter as described in W4.
