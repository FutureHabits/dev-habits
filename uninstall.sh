#!/usr/bin/env bash
# Entfernt dev-habits aus Claude Code. Das Logbuch in ~/.dev-habits bleibt erhalten.
set -euo pipefail

CLAUDE="$HOME/.claude"
STAMP="$(date +%Y%m%d-%H%M%S)"
SETTINGS="$CLAUDE/settings.json"

if [ -f "$SETTINGS" ]; then
  cp "$SETTINGS" "$SETTINGS.bak-$STAMP"
  python3 - "$SETTINGS" <<'PY'
import json, sys
from pathlib import Path
path = Path(sys.argv[1])
data = json.loads(path.read_text())
hooks = data.get("hooks", {})
for event in ("UserPromptSubmit", "Stop"):
    groups = []
    for g in hooks.get(event, []):
        g["hooks"] = [h for h in g.get("hooks", []) if "dev-habits/log.py" not in h.get("command", "")]
        if g["hooks"]:
            groups.append(g)
    if groups:
        hooks[event] = groups
    else:
        hooks.pop(event, None)
if not hooks:
    data.pop("hooks", None)
path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
PY
  echo "Hooks entfernt. Sicherung: $SETTINGS.bak-$STAMP"
fi

rm -rf "$CLAUDE/skills/dev-habits" "$CLAUDE/dev-habits"
rm -f "$CLAUDE/commands/dev-habits-retro.md"
echo "dev-habits entfernt. Dein Logbuch liegt weiter in ~/.dev-habits"
