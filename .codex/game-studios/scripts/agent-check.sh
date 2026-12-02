#!/usr/bin/env bash
# Inspect native Codex TOML roles and the delegation briefs in installed skills.
# Usage: agent-check.sh [--root PACKAGE] [--agent NAME | --skill NAME]

set -u

AGENT_FILTER=""
SKILL_FILTER=""
ROOT_ARG=""
while [ $# -gt 0 ]; do
  case "$1" in
    --root) [ $# -ge 2 ] || exit 2; ROOT_ARG="$2"; shift 2 ;;
    --root=*) ROOT_ARG="${1#--root=}"; shift ;;
    --agent|--skill)
      [ $# -ge 2 ] || { echo "agent-check: $1 needs a value" >&2; exit 2; }
      if [ "$1" = "--agent" ]; then AGENT_FILTER="$2"; else SKILL_FILTER="$2"; fi
      shift 2 ;;
    --agent=*) AGENT_FILTER="${1#--agent=}"; shift ;;
    --skill=*) SKILL_FILTER="${1#--skill=}"; shift ;;
    -h|--help) sed -n '2,/^$/p' "$0"; exit 0 ;;
    *) ROOT_ARG="$1"; shift ;;
  esac
done

if [ -n "$ROOT_ARG" ]; then
  ROOT="$ROOT_ARG"
else
  cd "$(dirname "$0")/../../.." || { echo "agent-check: cannot reach repo root" >&2; exit 1; }
  # `pwd -W` (Git Bash) gives C:/... so the Windows Python below can open it.
  ROOT="$(pwd -W 2>/dev/null || pwd)"
fi

if [ ! -d "$ROOT/.agents/skills" ]; then
  echo "agent-check: pass --root with the installed plugin folder containing .agents/skills" >&2
  exit 1
fi
if [ ! -d "$ROOT/.codex/agents" ]; then
  echo "agent-check: no .codex/agents folder under $ROOT" >&2
  exit 1
fi

# Python fallback chain: python -> python3 -> py (matches yaml-helper.sh).
PYBIN=""
for candidate in "${STUDIO_PYTHON:-}" python3 python py; do
    [ -n "$candidate" ] || continue
  if command -v "$candidate" >/dev/null 2>&1; then
    if "$candidate" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' >/dev/null 2>&1; then
      PYBIN="$candidate"; break
    fi
  fi
done
if [ -z "$PYBIN" ]; then
  echo "agent-check: no Python 3.11+ interpreter found (tried python, python3, py)" >&2
  exit 1
fi

"$PYBIN" - "$ROOT" "$AGENT_FILTER" "$SKILL_FILTER" <<'PYEOF'
import os
import re
import sys
import tomllib
from itertools import combinations

root, agent_filter, skill_filter = sys.argv[1:4]

# Descriptions carry em-dashes; a cp1252 console would raise mid-report.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, ValueError):
    pass

# Jaccard over distinctive description words. Descriptions are one line, so
# scores run low: the pairs known to be confused (game-designer and
# systems-designer, qa-lead and qa-tester) score 0.12-0.13.
OVERLAP_THRESHOLD = 0.12
COMMON_SHARE = 0.25       # a word in more than this share of descriptions is not distinctive
STOPWORDS = set("""
about after also among and any are been before being between both but can could each
for from has have how into its like more most must not off one only other over own same
should such than that the their them then there these they this those through under use
used uses using via what when where which while who will with within without your
""".split())

ASKS_USER = re.compile(r"\bask(?:ing)? (?:the )?user\b", re.I)

CUE = re.compile(
    r"\bspawn|\bsub-?agents?\b|\bspawn_agent\b"
    r"|\bdelegat|\bhand (?:it|this|them|each|the [\w-]+) (?:\w+ )?to\b|\bbrief\b",
    re.IGNORECASE)

MARKERS = {
    "objective": re.compile(r"\bask (?:them|it|each)\b|\bto (?:review|check|write|design|draft|produce|validate|assess|evaluate|audit|analy[sz]e|create|implement|identify|find)\b|\bgoal\b|\bobjective\b", re.I),
    "output": re.compile(r"\breturn\b|\boutput\b|\breport\b|\bformat\b|\bwrite (?:your|the|its) [\w ]{0,20}to\b", re.I),
    "sources": re.compile(r"`[\w.-]+/[\w./*-]+`|\bread\b|\bpass\b|\binputs?\b|\bsources?\b", re.I),
    "boundaries": re.compile(r"\bdo not\b|\bdon't\b|\bnever\b|\bonly\b|\bmust not\b", re.I),
    "recheck": re.compile(r"\bre-?check|\bre-?verify|\bdouble-check|\bsecond opinion\b|\bverify (?:your|the|its) own\b", re.I),
}


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def words(text):
    return {w for w in re.findall(r"[a-z]{4,}", text.lower()) if w not in STOPWORDS}


# --- agents ---------------------------------------------------------------
agent_dir = os.path.join(root, ".codex", "agents")
skill_dir = os.path.join(root, ".agents", "skills")
agents = {}
for fn in sorted(os.listdir(agent_dir)):
    if fn.endswith(".toml"):
        agents[fn[:-5]] = os.path.join(agent_dir, fn)

skills = {}
if os.path.isdir(skill_dir):
    for d in sorted(os.listdir(skill_dir)):
        p = os.path.join(skill_dir, d, "SKILL.md")
        if os.path.isfile(p):
            skills[d] = os.path.join(skill_dir, d)

skill_files = []
for name, d in skills.items():
    for dirpath, _, files in os.walk(d):
        for f in sorted(files):
            if f.endswith(".md"):
                skill_files.append((name, os.path.join(dirpath, f)))


records = {}
for name, path in agents.items():
    notes = []
    try:
        fields = tomllib.loads(read(path))
    except tomllib.TOMLDecodeError as error:
        fields = {}
        notes.append(f"invalid TOML: {error}")
    for key in ("name", "description", "developer_instructions"):
        if not isinstance(fields.get(key), str) or not fields[key].strip():
            notes.append(f"missing or invalid {key}")
    if fields.get("name") and fields["name"] != name:
        notes.append(f"name differs from file stem {name}")
    for line in str(fields.get("developer_instructions", "")).splitlines():
        if ASKS_USER.search(line):
            notes.append(f"asks-user: {line.strip()[:120]}")
    records[name] = {"fm": fields, "notes": notes}

# --- description overlap -------------------------------------------------
desc_words = {n: words(str(r["fm"].get("description", ""))) for n, r in records.items()}
df = {}
for ws in desc_words.values():
    for w in ws:
        df[w] = df.get(w, 0) + 1
limit = max(2, int(len(desc_words) * COMMON_SHARE))
common = {w for w, c in df.items() if c > limit}
distinct = {n: ws - common for n, ws in desc_words.items()}
pairs = []
for a, b in combinations(sorted(distinct), 2):
    union = distinct[a] | distinct[b]
    if not union:
        continue
    j = len(distinct[a] & distinct[b]) / len(union)
    if j >= OVERLAP_THRESHOLD:
        pairs.append((j, a, b, sorted(distinct[a] & distinct[b])))
pairs.sort(key=lambda p: (-p[0], p[1], p[2]))

# --- delegation blocks in skills ------------------------------------------
weak = {n for n in agents if "-" not in n}   # e.g. writer, producer: plain words too


def names_in(text):
    found = []
    for n in agents:
        if n in weak:
            pat = r"(?:`%s`|\*\*%s\*\*|role:\s*%s\b)" % ((re.escape(n),) * 3)
        else:
            pat = r"(?<![\w-])%s(?![\w-])" % re.escape(n)
        if re.search(pat, text):
            found.append(n)
    return found


blocks = []
for sname, path in skill_files:
    lines = read(path).splitlines()
    # Code fences hold templates and example output: a heading there does not
    # start a block, and an agent named there is an example, not a hand-off.
    # The markers still count fenced text, where a brief is often written out.
    fenced, inside = [], False
    for l in lines:
        if l.lstrip().startswith("```"):
            inside = not inside
            fenced.append(True)
        else:
            fenced.append(inside)
    starts = [i for i, l in enumerate(lines) if not fenced[i] and re.match(r"^#{1,6}\s", l)] or [0]
    if starts[0] != 0:
        starts.insert(0, 0)
    for k, s in enumerate(starts):
        e = starts[k + 1] if k + 1 < len(starts) else len(lines)
        chunk = "\n".join(lines[s:e])
        prose = "\n".join(l for i, l in enumerate(lines[s:e], start=s) if not fenced[i])
        if not CUE.search(prose):
            continue
        named = names_in(prose)
        if not named:
            continue
        heading = lines[s].lstrip("#").strip() if re.match(r"^#{1,6}\s", lines[s]) else "(top of file)"
        marks = {k2: len(rx.findall(chunk)) for k2, rx in MARKERS.items()}
        rel = os.path.relpath(path, root).replace(os.sep, "/")
        blocks.append((sname, rel, s + 1, heading[:70], named, e - s, marks))

# --- report --------------------------------------------------------------
show_agents = sorted(agents) if not agent_filter else [agent_filter]
if skill_filter:
    show_agents = []
show_blocks = [b for b in blocks
               if (not skill_filter or b[0] == skill_filter)
               and (not agent_filter or agent_filter in b[4])]

print("ROOT: %s" % root)
print("AGENTS: %d  SKILLS: %d  SKILL_FILES: %d  DELEGATION_BLOCKS: %d"
      % (len(agents), len(skills), len(skill_files), len(blocks)))
if agent_filter and agent_filter not in agents:
    print("NOT FOUND: agent %s is not a file in .codex/agents/" % agent_filter)
    show_agents = []
if skill_filter and skill_filter not in skills:
    print("NOT FOUND: skill %s is not a folder in .agents/skills/" % skill_filter)

for name in show_agents:
    r = records[name]
    fm = r["fm"]
    print(f"AGENT: {name} model={fm.get('model', 'inherited')} effort={fm.get('model_reasoning_effort', 'inherited')}")
    print("  description:", fm.get("description", "(none)"))
    for note in r["notes"]:
        print("  NOTE: %s" % note)

if not skill_filter:
    print("OVERLAP_THRESHOLD: jaccard >= %.2f over description words in at most %d of %d descriptions"
          % (OVERLAP_THRESHOLD, limit, len(desc_words)))
    shown = [p for p in pairs if not agent_filter or agent_filter in (p[1], p[2])]
    for j, a, b, shared in shown:
        print("OVERLAP: %s %s jaccard=%.2f shared=%s" % (a, b, j, ",".join(shared)))
    if not shown:
        print("OVERLAP: none at or above the threshold")

for sname, rel, line, heading, named, n, marks in show_blocks:
    print('DELEGATION: %s %s:%d "%s" agents=%s lines=%d' % (sname, rel, line, heading, ",".join(named), n))
    print("  markers: " + " ".join("%s=%d" % kv for kv in marks.items()))
if not show_blocks and (skill_filter or not agent_filter or agent_filter in agents):
    print("DELEGATION: no-delegations found in the files read")
PYEOF
