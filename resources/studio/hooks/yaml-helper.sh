#!/bin/bash
# Hook helper: yaml-helper.sh
# Purpose: Shared YAML configuration reader for Codex Game Studios workflows.
# Cross-platform: Windows Git Bash compatible.
#
# Provides:
#   get_yaml_key <file> <dotted.path>
#     Prints the scalar value at <dotted.path> in <file>, or empty string if:
#       - the file does not exist or is unreadable
#       - the path does not exist in the YAML
#       - the path resolves to a sub-map or array (caller wanted a scalar)
#       - no Python interpreter is available
#     Always exits 0 — callers can safely use it under `set -e`.
#
#   get_yaml_array <file> <dotted.path>
#     Prints array values one per line. Handles both inline [a, b, c]
#     and block-dash forms (- a / - b on subsequent indented lines).
#     Empty output if not an array, not found, or file missing.
#
#   get_effective_yaml_key <dotted.path>
#   get_effective_yaml_array <dotted.path>
#     Convenience wrappers that read project.local.yaml first, then
#     fall back to project.yaml. Per-leaf override (local wins) —
#     sibling keys are read independently from their own files, so the
#     effective config has deep-merge semantics across leaves.
#
#   validate_yaml_enum <file>
#     Validates known enum-typed keys in <file> against their allowed
#     value sets. Prints one error line per
#     invalid value to stderr. Also reports tab indentation and repeated
#     keys. Returns 1 if any were found,
#     0 otherwise. Unknown-key (typo) detection is a future sub-phase —
#     enum errors are the critical-path block per the spec.
#
#   validate_local_yaml_base
#     Hard-error guard per spec: project.local.yaml requires a project.yaml
#     base. Returns 1 with error on stderr if local exists without base.
#     Uses CWD-relative paths.
#
#   is_locally_overridable <dotted.path>
#     Whitelist check for the $project-settings --local flag. Returns 0 if the
#     setting is on the personal-experience whitelist (13 project-settings per
#     effects-map.md), 1 otherwise. Locked project-settings cannot be locally
#     overridden because they affect on-disk artifacts.
#
#   validate_enum_value <dotted.path> <value>
#     Single-key version of validate_yaml_enum — for $project-settings to check
#     a pending write before committing it to disk. Returns 0 if the
#     key has no enum constraint OR the value is in the enum set.
#     Returns 1 (with error on stderr) if the key is enum-typed and the
#     value is out of range. Skills call this before any Write/Edit.
#
#   is_always_ask_category <category>
#     Membership check on modes.automation_always_ask. Returns 0 if the
#     category is in the configured list (or in the default list when
#     unset), 1 otherwise. Skills use this in autonomous mode to know
#     when to prompt anyway. Default list: scope_changes, file_deletions,
#     schema_changes.
#
#   log_decision <skill> <point> <options> <chosen> <reason> <category>
#     Append a decision-log entry to production/session-logs/decision-log.md.
#     Creates the file and directory if absent. Used by skills in
#     autonomous mode to record decisions that would otherwise have
#     required direct user input.
#
# YAML parsing and resolution live in scripts/codex/studio_config.py.
# Python fallback chain: python -> python3 -> py. PyYAML is NOT required.
#
# Usage:
#   source resources/studio/hooks/yaml-helper.sh
#   review_mode=$(get_yaml_key "$_YH_ROOT/project.yaml" modes.review_mode)
#   if [ -z "$review_mode" ]; then
#     # fall back to legacy .txt
#     review_mode=$(cat production/review-mode.txt 2>/dev/null || echo lean)
#   fi

# Resolve a working Python interpreter once per shell, cache the result.
_yaml_helper_python=""
_yaml_helper_resolve_python() {
  if [ -n "$_yaml_helper_python" ]; then return 0; fi
  for candidate in "${STUDIO_PYTHON:-}" python3 python py; do
    [ -n "$candidate" ] || continue
    if command -v "$candidate" >/dev/null 2>&1; then
      # Require Python 3 — the parser uses py3-only open(encoding=) kwargs.
      if "$candidate" -c "import sys; sys.exit(0 if sys.version_info[0] >= 3 else 1)" >/dev/null 2>&1; then
        _yaml_helper_python="$candidate"
        return 0
      fi
    fi
  done
  return 1
}

# The package-owned Python module is the single source of truth for config
# parsing and resolution. STUDIO_PACKAGE_ROOT is set by studio.py; the path
# relative to this helper supports direct execution from an installed package.
_yaml_helper_python_config() {
  if ! _yaml_helper_resolve_python; then
    echo "yaml-helper: no python interpreter found (tried python, python3, py)" >&2
  else
    local module="${STUDIO_PACKAGE_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." 2>/dev/null && pwd)}/scripts/codex/studio_config.py"
    if [ -f "$module" ]; then
      "$_yaml_helper_python" "$module" --helper "$@"
      return "$?"
    fi
    echo "yaml-helper: package resolver not found: $module" >&2
  fi
  case "${1:-}" in get_yaml_key|get_yaml_array) return 0 ;; esac
  return 1
}

_yaml_helper_config_ready() {
  _yaml_helper_resolve_python || return 1
  local module="${STUDIO_PACKAGE_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." 2>/dev/null && pwd)}/scripts/codex/studio_config.py"
  [ -f "$module" ]
}

get_yaml_key() { _yaml_helper_python_config get_yaml_key "$@"; }

get_yaml_array() { _yaml_helper_python_config get_yaml_array "$@"; }

_yaml_helper_set_root() {
  _YH_ROOT="."
  [ -f "$_YH_ROOT/project.yaml" ] && return 0
  [ -f "$_YH_ROOT/project.local.yaml" ] && return 0
  if [ -n "${STUDIO_PROJECT_ROOT:-}" ] && [ -f "$STUDIO_PROJECT_ROOT/project.yaml" ]; then
    _YH_ROOT="$STUDIO_PROJECT_ROOT"; return 0
  fi
  return 0
}

validate_local_yaml_base() { _yaml_helper_python_config validate_local_yaml_base "$@"; }

get_effective_yaml_key() { _yaml_helper_python_config get_effective_yaml_key "$@"; }

get_effective_yaml_array() { _yaml_helper_python_config get_effective_yaml_array "$@"; }

is_locally_overridable() { _yaml_helper_python_config is_locally_overridable "$@"; }

validate_local_scope() { _yaml_helper_python_config validate_local_scope "${1:-${STUDIO_PROJECT_ROOT:-.}/project.local.yaml}"; }

session_state_enabled() { _yaml_helper_python_config session_state_enabled; }

validate_yaml_enum() { _yaml_helper_python_config validate_yaml_enum "$@"; }

validate_enum_value() { _yaml_helper_python_config validate_enum_value "$@"; }

is_always_ask_category() { _yaml_helper_python_config is_always_ask_category "$@"; }

log_decision() {
  _yaml_helper_set_root
  local skill="$1"
  local point="$2"
  local options="$3"
  local chosen="$4"
  local reason="$5"
  local category="$6"
  local logfile="$_YH_ROOT/production/session-logs/decision-log.md"
  mkdir -p "$(dirname "$logfile")"
  if [ ! -f "$logfile" ]; then
    printf '# Decision Log\n\nAppend-only audit trail of decisions made in autonomous mode.\n' > "$logfile"
  fi
  local timestamp
  timestamp=$(date -u +"%Y-%m-%dT%H:%M:%SZ" 2>/dev/null || date -u)
  cat >> "$logfile" <<EOF

## $timestamp — $skill

**Decision point:** $point
**Options considered:** $options
**Chosen:** $chosen
**Reason:** $reason
**Category:** $category
EOF
}

# =============================================================================
# Whole-config resolution.
#
# WHY THIS EXISTS
#   Every skill that reads a setting needs the same deterministic fallback chain
#   ("1. If --review passed -> use that; 2. Else read modes.review_mode from
#   project.yaml; 3. Else production/review-mode.txt; 4. Else lean"). Written out
#   in each SKILL.md, a model would re-interpret that prose on every invocation.
#   resolve_config computes the same answer once, deterministically -- and
#   testably, which prose never was.
#
# CONTRACT BOUNDARY
#   This layer resolves SOURCES. It does not own per-skill policy. Anything
#   whose default legitimately differs between skills (testing.strict.*) is
#   reported as configured-or-unset and left to the skill to default.
# =============================================================================

get_yaml_default() { _yaml_helper_python_config get_yaml_default "$@"; }

get_legacy_key() { _yaml_helper_python_config get_legacy_key "$@"; }

resolve_setting() { _yaml_helper_python_config resolve_setting "$@"; }

CODE_ROOT_SKIP=".codex .agents .game-studios .git production design docs tests studio-tests prototypes tools node_modules dist"

# code_root_filter ROOT -- repo-relative paths on stdin, those under ROOT on
# stdout (a leading ./ removed). For ROOT `.`, every path outside the
# CODE_ROOT_SKIP folders. Callers use it in place of `grep "^$ROOT/"`, which
# for `.` would read as the regex `^./` and match the wrong files.
code_root_filter() {
  awk -v root="${1%/}" -v skip="$CODE_ROOT_SKIP" '
    BEGIN { n = split(skip, s, " ") }
    { p = $0; sub(/\r$/, "", p); sub(/^\.\//, "", p); if (p == "") next }
    root != "." { if (index(p, root "/") == 1) print p; next }
    { top = p; sub(/\/.*/, "", top)
      if (top != p) for (i = 1; i <= n; i++) if (top == s[i]) next
      print p }'
}

# code_root_find ROOT FIND-TESTS... -- `find ROOT FIND-TESTS... -print`, except
# that for ROOT `.` the CODE_ROOT_SKIP folders at the top are not entered.
code_root_find() {
  local root="${1%/}" d; shift
  if [ "$root" != "." ]; then find "$root" "$@" 2>/dev/null; return 0; fi
  set -- \) -prune -o \( "$@" \) -print
  for d in $CODE_ROOT_SKIP; do set -- -o -path "./$d" "$@"; done
  shift   # the first -o
  find . \( "$@" 2>/dev/null
}

# Print "<dir>\t<source>", or "\tinvalid\t<reason>" for a bad override.
resolve_code_root() {
  _yaml_helper_set_root
  _yaml_helper_python_config resolve_code_root "$_YH_ROOT"
}

resolve_test_root() {
  _yaml_helper_set_root
  _yaml_helper_python_config resolve_test_root "$_YH_ROOT"
}

# List the child key names of a mapping node (one per line). get_yaml_key
# deliberately returns nothing for a mapping, so this is how the whole
# workflow_overrides.system_overrides map gets enumerated in one shot.
get_yaml_child_keys() { _yaml_helper_python_config get_yaml_child_keys "$@"; }

resolve_config() { _yaml_helper_python_config resolve_config "$@"; }

# --- Read-only commands used by studio.py ---
if [ "${BASH_SOURCE[0]}" = "$0" ]; then
  case "${1:-}" in
    resolve_config)
      shift
      if [ -z "${STUDIO_PROJECT_ROOT:-}" ]; then
        _yh_self_root=$(cd "$(dirname "$0")/../../.." 2>/dev/null && pwd)
        [ -n "$_yh_self_root" ] && STUDIO_PROJECT_ROOT="$_yh_self_root"
      fi
      resolve_config "$@"
      ;;
    resolve_setting|get_yaml_key|get_effective_yaml_key|validate_yaml_enum|validate_enum_value|is_locally_overridable)
      # Resolve file arguments against this game's root and preserve lookup status.
      _yh_fn="$1"; shift
      if ! cd "${STUDIO_PROJECT_ROOT:-$(dirname "$0")/../../..}"; then
        echo "yaml-helper.sh: cannot find the project root from $0" >&2
        exit 2
      fi
      "$_yh_fn" "$@"
      _yh_rc=$?
      [ "$_yh_fn" = is_locally_overridable ] && echo "$_yh_rc"
      exit "$_yh_rc"
      ;;
    *)
      echo "yaml-helper.sh: usage: bash yaml-helper.sh resolve_config [--keys k1,k2,...] [<system>]"
      echo "                       bash yaml-helper.sh resolve_setting|get_yaml_key|get_effective_yaml_key|validate_yaml_enum|validate_enum_value|is_locally_overridable <args>"
      ;;
  esac
  exit 0
fi
