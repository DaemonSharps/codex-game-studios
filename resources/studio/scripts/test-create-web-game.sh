#!/usr/bin/env bash
set -eu
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
HELPER="$ROOT/resources/studio/scripts/create-web-game.sh"
BASE="${CREATE_WEB_GAME_FIXTURE:?set CREATE_WEB_GAME_FIXTURE to a disposable path prefix}"
FIXTURE="$(mktemp -d "${BASE}.XXXXXX")"
BLOCKED="$(mktemp -d "${BASE}-blocked.XXXXXX")"
trap 'rm -rf "$FIXTURE" "$BLOCKED"' EXIT
"$HELPER" --root "$FIXTURE" --title "Lantern Test" > "$FIXTURE/create.log"
grep -q '^CREATED[[:space:]]project.yaml$' "$FIXTURE/create.log"
grep -q '^  name: Web$' "$FIXTURE/project.yaml"
[ -f "$FIXTURE/tests/integration/creation.spec.ts" ]
[ -f "$FIXTURE/playwright.config.ts" ]
# A second invocation collides before it can modify anything.
if "$HELPER" --root "$FIXTURE" --title "Changed" > "$FIXTURE/retry.log" 2>&1; then
  echo "retry unexpectedly succeeded against occupied paths" >&2; exit 1
fi
grep -q '^EXISTS[[:space:]]' "$FIXTURE/retry.log"
grep -q '<title>Lantern Test</title>' "$FIXTURE/index.html"
# A pre-existing path must cause a no-write refusal.
mkdir -p "$BLOCKED/src"
printf 'keep\n' > "$BLOCKED/src/main.ts"
if "$HELPER" --root "$BLOCKED" > "$BLOCKED/result.log" 2>&1; then
  echo "collision unexpectedly succeeded" >&2; exit 1
fi
grep -q '^EXISTS[[:space:]]src/main.ts$' "$BLOCKED/result.log"
[ "$(find "$BLOCKED" -type f | wc -l | tr -d ' ')" -eq 2 ]
# Fail the third staged copy to prove already-created files and directories roll back.
PARTIAL="$(mktemp -d "${BASE}-partial.XXXXXX")"
trap 'rm -rf "$FIXTURE" "$BLOCKED" "$PARTIAL"' EXIT
mkdir -p "$PARTIAL/bin"
REAL_CAT="$(command -v cat)"
cat > "$PARTIAL/bin/cat" <<'SH'
#!/usr/bin/env bash
n=0
[ ! -f "$CREATE_WEB_GAME_TEST_COUNT" ] || read -r n < "$CREATE_WEB_GAME_TEST_COUNT"
n=$((n + 1))
printf '%s\n' "$n" > "$CREATE_WEB_GAME_TEST_COUNT"
[ "$n" -ne 3 ] || exit 9
exec "$CREATE_WEB_GAME_REAL_CAT" "$@"
SH
chmod +x "$PARTIAL/bin/cat"
export CREATE_WEB_GAME_REAL_CAT="$REAL_CAT"
export CREATE_WEB_GAME_TEST_COUNT="$PARTIAL/count"
export PATH="$PARTIAL/bin:$PATH"
if "$HELPER" --root "$PARTIAL" > "$PARTIAL/failure.log" 2>&1; then
  echo "injected partial write unexpectedly succeeded" >&2; exit 1
fi
unset CREATE_WEB_GAME_REAL_CAT CREATE_WEB_GAME_TEST_COUNT
[ ! -e "$PARTIAL/package.json" ]
[ ! -e "$PARTIAL/project.yaml" ]
[ ! -d "$PARTIAL/data" ]
[ ! -d "$PARTIAL/src" ]
printf 'create-web-game behavior checks passed\n'