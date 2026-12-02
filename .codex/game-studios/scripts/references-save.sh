#!/usr/bin/env bash
# Copy explicitly supplied local reference images into the game.
# Usage: references-save.sh [--root GAME] --file IMAGE [--file IMAGE ...]
set -eu

root="${STUDIO_PROJECT_ROOT:-$(cd "$(dirname "$0")/../../.." && pwd)}"
images=()
while [ "$#" -gt 0 ]; do
  case "$1" in
    --root) root=${2:?--root needs a game directory}; shift 2 ;;
    --file) images+=("${2:?--file needs an image path}"); shift 2 ;;
    --help|-h) sed -n '2,3p' "$0"; exit 0 ;;
    *) echo "references-save: unknown argument: $1" >&2; exit 2 ;;
  esac
done
if [ "${#images[@]}" -eq 0 ] || [ ! -d "$root" ]; then
  echo 'references-save: supply an existing game root and at least one --file IMAGE' >&2
  exit 2
fi

refs="$root/references"
if [ -L "$refs" ]; then
  echo 'references-save: references/ must be a directory in the project' >&2
  exit 1
fi
for img in "${images[@]}"; do
  if [ ! -s "$img" ] || [ ! -f "$img" ]; then
    echo "references-save: cannot read image: $img" >&2
    exit 1
  fi
done
mkdir -p "$refs"
for img in "${images[@]}"; do
  base=${img##*/}
  dest="$refs/$base"
  n=1
  while [ -e "$dest" ] || [ -L "$dest" ]; do
    if [ ! -L "$dest" ] && [ -f "$dest" ] && cmp -s "$img" "$dest"; then
      printf 'kept\treferences/%s\n' "${dest##*/}"
      continue 2
    fi
    n=$((n + 1))
    dest="$refs/$n-$base"
  done
  # Publish a complete copy without overwriting a competing writer.
  tmp=$(mktemp "$refs/.reference-XXXXXX")
  trap 'rm -f -- "$tmp"' EXIT
  cat < "$img" > "$tmp"
  ln -- "$tmp" "$dest" || { echo "references-save: could not create $dest" >&2; exit 1; }
  rm -f -- "$tmp"
  trap - EXIT
  printf 'saved\treferences/%s\n' "${dest##*/}"
done
