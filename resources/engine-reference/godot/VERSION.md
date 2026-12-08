# Godot Engine — Version Reference

| Field | Value |
|-------|-------|
| **Reference Coverage** | Godot 4.7 |
| **Runtime availability at reference pin** | Not recorded. Check the target environment directly with `godot --version`. |
| **Release Date** | June 2026 (latest patch: 4.7.2, August 2026) |
| **Reference pinned** | 2026-10-17 |
| **Last Docs Verified** | 2026-10-21 (Windows driver default and Compositor, against Godot source); 2026-10-17 (release timeline and 4.7 changes); 2026-02-12 (4.4-4.6 content) |
| **Reference timeline baseline** | May 2025 |

## Knowledge Gap Warning

This page describes the versions and APIs covered here; it does not identify the version installed for a game. Run `godot --version` in the game's environment and compare that exact result with this reference before making version-specific claims. The May 2025 baseline dates the release timeline below.

## Installed-Version Gap Warning

A project's `config/features` in `project.godot` describes compatibility features, not an exact installed engine release. APIs added after the available executable's version may fail. Compare the exact `godot --version` output with the coverage of this page. If the executable is unavailable or the reference does not cover the target version/API, do not claim compatibility; report the gap.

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
