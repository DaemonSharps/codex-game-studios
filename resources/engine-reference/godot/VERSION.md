# Godot Engine — Version Reference

| Field | Value |
|-------|-------|
| **Engine Version** | Godot 4.7 |
| **Installed at pin time** | Project-specific. Compare the installed editor with the pin in `project.yaml`; record relevant differences in a project override. |
| **Release Date** | June 2026 (latest patch: 4.7.2, August 2026) |
| **Reference pinned** | 2026-10-17 |
| **Last Docs Verified** | 2026-10-21 (Windows driver default and Compositor, against Godot source); 2026-10-17 (release timeline and 4.7 changes); 2026-02-12 (4.4-4.6 content) |
| **Reference timeline baseline** | May 2025 |

## Knowledge Gap Warning

Check the API against this reference and the version installed in the game. The May 2025 baseline dates the release timeline below.

## Installed-Version Gap Warning

The project can pin a newer engine while an older editor is still installed. APIs added after the installed version may fail to compile. Compare the game's `engine.version` and the installed editor with the version covered by this page. Record a verified difference in the game's local reference when it affects the work.

## Releases since the baseline

| Version | Release | Risk Level | Key Theme |
|---------|---------|------------|-----------|
| 4.5 | Sep 2025 | HIGH | Accessibility (AccessKit), variadic args, @abstract, shader baker, SMAA |
| 4.6 | Jan 2026 | HIGH | Jolt default, glow rework, IK restored |
| 4.7 | Jun 2026 | HIGH | AreaLight3D, HDR output, Asset Store replaces the Asset Library, VirtualJoystick, Jolt soft-body and world-boundary changes, typed-return overrides |

## Earlier releases

4.4 (Mar 2025, Jolt option, FileAccess return types) predates the May 2025
baseline; the Knowledge Gap Warning still applies to it.

Dates from https://github.com/godotengine/godot/releases, checked 2026-10-17:
4.4 Mar 3 2025, 4.5 Sep 15 2025, 4.6 Jan 26 2026, 4.7 Jun 18 2026, 4.7.2 Aug 18
2026. Migration guides and release notes: `breaking-changes.md` § Sources.
