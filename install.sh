#!/usr/bin/env bash
# dev-habits Installer für Claude Code
# Kopiert Skill, Messskript und Retro-Befehl nach ~/.claude
# und trägt zwei Hooks in ~/.claude/settings.json ein (mit Sicherungskopie).
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
CLAUDE="$HOME/.claude"
STAMP="$(date +%Y%m%d-%H%M%S)"

command -v python3 >/dev/null || { echo "python3 fehlt. Bitte zuerst installieren (xcode-select --install)."; exit 1; }

mkdir -p "$CLAUDE/skills/dev-habits" "$CLAUDE/dev-habits" "$CLAUDE/commands"

# Vorhandene Dateien sichern, bevor sie überschrieben werden
for f in "$CLAUDE/skills/dev-habits/SKILL.md" "$CLAUDE/dev-habits/log.py" "$CLAUDE/commands/dev-habits-retro.md"; do
  [ -f "$f" ] && cp "$f" "$f.bak-$STAMP"
done

cp "$HERE/skill/SKILL.md"                 "$CLAUDE/skills/dev-habits/SKILL.md"
cp "$HERE/bin/log.py"                     "$CLAUDE/dev-habits/log.py"
cp "$HERE/commands/dev-habits-retro.md"   "$CLAUDE/commands/dev-habits-retro.md"
chmod +x "$CLAUDE/dev-habits/log.py"

SETTINGS="$CLAUDE/settings.json"
if [ -f "$SETTINGS" ]; then
  cp "$SETTINGS" "$SETTINGS.bak-$STAMP"
  echo "Sicherung: $SETTINGS.bak-$STAMP"
fi

python3 - "$SETTINGS" <<'PY'
import json, sys
from pathlib import Path

path = Path(sys.argv[1])
data = json.loads(path.read_text()) if path.exists() and path.read_text().strip() else {}
hooks = data.setdefault("hooks", {})

wanted = {
    "UserPromptSubmit": "python3 ~/.claude/dev-habits/log.py start",
    "Stop": "python3 ~/.claude/dev-habits/log.py stop",
}
for event, cmd in wanted.items():
    groups = hooks.setdefault(event, [])
    present = any(h.get("command") == cmd for g in groups for h in g.get("hooks", []))
    if not present:
        groups.append({"hooks": [{"type": "command", "command": cmd}]})

path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
print("Hooks eingetragen in", path)
PY

# Kurzer Selbsttest: schreibt nichts ins echte Logbuch
python3 "$CLAUDE/dev-habits/log.py" category >/dev/null && echo "Selbsttest ok."

cat <<EOF

dev-habits ist installiert.
  Skill:        ~/.claude/skills/dev-habits/SKILL.md
  Messskript:   ~/.claude/dev-habits/log.py
  Retro:        /dev-habits-retro
  Logbuch:      ~/.dev-habits/log.jsonl (nur Metadaten)

Claude Code neu starten, damit die Hooks greifen.
Report am Ende des Tests:  python3 ~/.claude/dev-habits/log.py report > dev-habits-report.json
EOF
