#!/usr/bin/env bash
# Create a Web game project using only the standalone create-game starter.
# Stage first, refuse collisions, then add files exclusively with rollback.
set -u
LC_ALL=C
export LC_ALL
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT=""; TITLE=""
while [ "$#" -gt 0 ]; do
  case "$1" in
    --root) [ "$#" -ge 2 ] || { echo "create-web-game: --root needs a value" >&2; exit 2; }; ROOT="$2"; shift 2 ;;
    --title) [ "$#" -ge 2 ] || { echo "create-web-game: --title needs a value" >&2; exit 2; }; TITLE="$2"; shift 2 ;;
    -h|--help) echo "Usage: create-web-game.sh --root DIR [--title TEXT]"; exit 0 ;;
    *) echo "create-web-game: unknown argument: $1" >&2; exit 2 ;;
  esac
done
[ -n "$ROOT" ] || { echo "create-web-game: --root is required" >&2; exit 2; }
cd "$ROOT" 2>/dev/null || { echo "create-web-game: cannot read project root: $ROOT" >&2; exit 1; }
[ -n "$TITLE" ] || TITLE="$(basename "$PWD")"
STAGE="$(mktemp -d "${TMPDIR:-/tmp}/create-web-game.XXXXXX")" || { echo "create-web-game: cannot create staging directory" >&2; exit 1; }
cleanup() { rm -rf "$STAGE"; }
trap cleanup EXIT HUP INT TERM
cp -R "$HERE/../engines/web/create-game/." "$STAGE/" || { echo "create-web-game: starter is incomplete" >&2; exit 1; }
TITLE_HTML=$(TITLE="$TITLE" awk 'BEGIN { t = ENVIRON["TITLE"]; s = ""
  for (i = 1; i <= length(t); i++) { c = substr(t, i, 1)
    if (c == "&") c = "&amp;"; else if (c == "<") c = "&lt;"; else if (c == ">") c = "&gt;"
    s = s c }
  print s }')
TITLE="$TITLE_HTML" awk '{ while ((i = index($0, "@TITLE@")) > 0) $0 = substr($0, 1, i - 1) ENVIRON["TITLE"] substr($0, i + 7); print }' "$STAGE/index.html" > "$STAGE/index.tmp" && mv "$STAGE/index.tmp" "$STAGE/index.html"

cat > "$STAGE/project.yaml" <<'EOF'
project:
  name: "Web game"
engine:
  name: Web
  language: TypeScript
  code_root: src
  test_root: tests
commands:
  run: npm run dev
  build: npm run build
  test: npm test
  smoke: npm run smoke
EOF
NODEV=$(node --version 2>/dev/null | tr -d '\r' | head -1)
if [[ "$NODEV" =~ ^v([0-9]+)\.([0-9]+) ]]; then
  major="${BASH_REMATCH[1]}"; minor="${BASH_REMATCH[2]}"; status=ok
  if ! { { [ "$major" -eq 22 ] && [ "$minor" -ge 12 ]; } || [ "$major" -eq 24 ] || [ "$major" -ge 26 ]; }; then status=too-old; fi
else NODEV="-"; status=absent
fi
printf 'node\t%s\t%s\t^22.12 || ^24 || >=26\n' "$NODEV" "$status"
CONFLICT=0
while IFS= read -r -d '' path; do
  rel="${path#"$STAGE"/}"
  if [ -e "$ROOT/$rel" ] || [ -L "$ROOT/$rel" ]; then printf 'EXISTS\t%s\n' "$rel"; CONFLICT=1; fi
  parent="$(dirname "$rel")"
  while [ "$parent" != . ]; do
    if [ -L "$ROOT/$parent" ]; then printf 'EXISTS\t%s\tsymbolic-link parent\n' "$parent"; CONFLICT=1; fi
    parent="$(dirname "$parent")"
  done
done < <(find "$STAGE" -type f -print0)
if [ "$CONFLICT" -ne 0 ]; then echo "create-web-game: no files copied; resolve the listed paths and retry" >&2; exit 3; fi
CREATED="$(mktemp "${TMPDIR:-/tmp}/create-web-game-files.XXXXXX")" || exit 1
CREATED_DIRS="$(mktemp "${TMPDIR:-/tmp}/create-web-game-dirs.XXXXXX")" || { rm -f "$CREATED"; exit 1; }
rollback() {
  while IFS= read -r rel; do [ -n "$rel" ] && rm -f "$ROOT/$rel"; done < "$CREATED"
  awk '{ a[NR] = $0 } END { for (i = NR; i > 0; i--) print a[i] }' "$CREATED_DIRS" |
    while IFS= read -r rel; do [ -n "$rel" ] && rmdir "$ROOT/$rel" 2>/dev/null || true; done
  rm -f "$CREATED" "$CREATED_DIRS"
}
while IFS= read -r -d '' path; do
  rel="${path#"$STAGE"/}"
  dir_rel="$(dirname "$rel")"; check_dir="$dir_rel"
  while [ "$check_dir" != . ] && [ ! -d "$ROOT/$check_dir" ]; do
    printf '%s\n' "$check_dir" >> "$CREATED_DIRS"; check_dir="$(dirname "$check_dir")"
  done
  mkdir -p "$ROOT/$dir_rel" || { rollback; echo "FAILED\t$rel\tcannot create parent" >&2; exit 4; }
  temp_file="$(mktemp "$ROOT/$dir_rel/.cgs-create.XXXXXX")" || { rollback; echo "FAILED\t$rel\tcannot create temporary file" >&2; exit 4; }
  if cat "$path" > "$temp_file" && ln "$temp_file" "$ROOT/$rel" 2>/dev/null; then
    rm -f "$temp_file"
    printf '%s\n' "$rel" >> "$CREATED"; printf 'CREATED\t%s\n' "$rel"
  else
    rm -f "$temp_file"
    rollback; echo "FAILED\t$rel\twrite failed; created files rolled back" >&2; exit 4
  fi
done < <(find "$STAGE" -type f -print0)
rm -f "$CREATED" "$CREATED_DIRS"
echo "complete\tWeb project scaffolded; dependencies not installed"