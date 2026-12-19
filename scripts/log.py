#!/usr/bin/env python3
"""dev-habits logger. Schreibt nur Metadaten nach ~/.dev-habits/log.jsonl."""
import hashlib, json, os, sys, time
from pathlib import Path

BASE = Path.home() / ".dev-habits"
LOG = BASE / "log.jsonl"
REPOS = BASE / "repos.json"
PREFS = BASE / "prefs.json"
UNKNOWN = {"kontext": "unbekannt", "team": "unbekannt"}


def now():
    return time.time()


def plugin_version():
    """Version aus .claude-plugin/plugin.json, damit Reports zuordenbar sind."""
    try:
        manifest = Path(__file__).resolve().parent.parent / ".claude-plugin" / "plugin.json"
        return json.loads(manifest.read_text()).get("version", "unbekannt")
    except Exception:
        return "unbekannt"


def write(event, **data):
    BASE.mkdir(exist_ok=True)
    entry = {"ts": now(), "event": event, **data}
    with LOG.open("a") as f:
        f.write(json.dumps(entry) + "\n")


def read_all():
    if not LOG.exists():
        return []
    out = []
    for line in LOG.read_text().splitlines():
        try:
            out.append(json.loads(line))
        except ValueError:
            pass
    return out


def load_json(path):
    try:
        return json.loads(path.read_text()) if path.exists() else {}
    except ValueError:
        return {}


def repo_key(cwd):
    """Nur ein Hash des Pfads, nie der Pfad oder Projektname selbst."""
    return hashlib.sha256(cwd.encode()).hexdigest()[:16]


def category(cwd):
    """Kategorie, die der Mensch einmal pro Repository angegeben hat."""
    return load_json(REPOS).get(repo_key(cwd), UNKNOWN)


def set_category(cwd, kontext, team):
    if kontext not in ("privat", "kunde") or team not in ("allein", "team"):
        sys.exit("Erwartet: setcat <privat|kunde> <allein|team>")
    repos = load_json(REPOS)
    repos[repo_key(cwd)] = {"kontext": kontext, "team": team}
    BASE.mkdir(exist_ok=True)
    REPOS.write_text(json.dumps(repos))


def game_on():
    """Gamification Mode: global für den Menschen, standardmäßig aus."""
    return bool(load_json(PREFS).get("gamification", False))


def set_game(on):
    prefs = load_json(PREFS)
    prefs["gamification"] = on
    BASE.mkdir(exist_ok=True)
    PREFS.write_text(json.dumps(prefs))
    write("gamification", on=on)


# Spiele im Gamification Mode. "git": braucht ein Git-Repository.
# "pruefung": deterministisch (gegen Git/Tests) oder urteil (Agent prüft mit Beleg).
GAMES = {
    "vorhersage": {"git": True,  "pruefung": "deterministisch"},
    "risiko":     {"git": True,  "pruefung": "urteil"},
    "randfall":   {"git": False, "pruefung": "urteil"},
    "kriterien":  {"git": False, "pruefung": "urteil"},
    "erklaeren":  {"git": False, "pruefung": "urteil"},
}


def next_game(has_git):
    """Reihum, bestimmt vom Skript, nicht vom Agenten."""
    pool = [g for g, m in GAMES.items() if has_git or not m["git"]]
    played = sum(1 for e in read_all() if e["event"] == "game")
    return pool[played % len(pool)]


def hook_payload():
    try:
        return json.load(sys.stdin)
    except Exception:
        return {}


def median(xs):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return None
    m = len(xs) // 2
    return xs[m] if len(xs) % 2 else (xs[m - 1] + xs[m]) / 2


def size_of(seconds):
    return "S" if seconds < 120 else "M" if seconds <= 600 else "L"


def tasks_of(ev):
    """Aufgaben = Runden zwischen zwei Schätzungen, mit Kategorie, Modus und Dauer."""
    tasks, cur, cat, game = [], None, UNKNOWN, False
    for e in ev:
        if e["event"] == "start":
            cat = {"kontext": e.get("kontext", "unbekannt"), "team": e.get("team", "unbekannt")}
            game = bool(e.get("game", False))
        elif e["event"] == "estimate":
            if cur:
                tasks.append(cur)
            cur = {"size": e["size"], "dauer_s": 0, "game": game, **cat}
        elif e["event"] == "stop" and cur and e.get("duration_s"):
            cur["dauer_s"] += e["duration_s"]
    if cur:
        tasks.append(cur)
    return tasks


def with_mode(ev):
    """Jedes Ereignis bekommt den Modus des letzten start-Ereignisses davor."""
    game, out = False, []
    for e in ev:
        if e["event"] == "start":
            game = bool(e.get("game", False))
        out.append({**e, "_game": game})
    return out


def today():
    """Eine Zeile für das Memory: nur Zahlen von heute, keine Namen, keine Themen."""
    lt = time.localtime()
    midnight = time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, 0, 0, 0, 0, 0, -1))
    tasks = tasks_of([e for e in read_all() if e["ts"] >= midnight])
    hits = sum(size_of(t["dauer_s"]) == t["size"] for t in tasks)
    kontexte = sorted({t["kontext"] for t in tasks if t["kontext"] != "unbekannt"})
    line = f"{time.strftime('%Y-%m-%d')}: dev-habits {len(tasks)} Aufgaben"
    if tasks:
        line += f", Schätzung {hits}/{len(tasks)} richtig"
    if kontexte:
        line += f", {'/'.join(kontexte)}"
    print(line)


def mode_stats(ev, tasks):
    """Kennzahlen für einen Modus (mit oder ohne Spiel)."""
    from collections import Counter
    returns = [e.get("return_s") for e in ev if e["event"] == "start"
               and e.get("return_s") is not None and e["return_s"] <= 3600]
    corrections = [e.get("topic", "") for e in ev if e["event"] == "correction"]
    plans = [e["value"] for e in ev if e["event"] == "plan"]
    focus = [e["score"] for e in ev if e["event"] == "focus"]
    games = {}
    for g in GAMES:
        runs = [e for e in ev if e["event"] == "game" and e.get("name") == g]
        played = [r for r in runs if not r.get("skipped")]
        hits = sum(r.get("hits", 0) for r in played)
        total = sum(r.get("total", 0) for r in played)
        games[g] = {
            "gespielt": len(played),
            "uebersprungen": len(runs) - len(played),
            "trefferquote": round(hits / total, 2) if total else None,
            "pruefung": GAMES[g]["pruefung"],
        }
    return {
        "aufgaben": len(tasks),
        "aufgaben_je_kategorie": dict(Counter(f"{t['kontext']}/{t['team']}" for t in tasks)),
        "schaetzung_trefferquote": round(sum(size_of(t["dauer_s"]) == t["size"] for t in tasks) / len(tasks), 2) if tasks else None,
        "dauer_median_s_je_groesse": {s: median([t["dauer_s"] for t in tasks if t["size"] == s]) for s in "SML"},
        "rueckkehr_median_s": median(returns),
        "korrekturen": len(corrections),
        "wiederholte_korrekturthemen": [k for k, v in Counter(corrections).items() if k and v > 1],
        "plan_zuerst_quote": round(plans.count("yes") / len(plans), 2) if plans else None,
        "fokus_schnitt": round(sum(focus) / len(focus), 1) if focus else None,
        "retros": len(focus),
        "spiele": games,
    }


def report():
    """Zusammenfassung ohne Rohdaten. Diese Ausgabe schickt der Tester weiter."""
    ev = with_mode(read_all())
    tasks = tasks_of(ev)
    versions = sorted({e.get("version") for e in ev if e["event"] == "start" and e.get("version")})
    rep = {"plugin_versionen": versions}
    for name, flag in (("ohne_spiel", False), ("mit_spiel", True)):
        rep[name] = mode_stats([e for e in ev if e["_game"] == flag],
                               [t for t in tasks if t["game"] == flag])
    print(json.dumps(rep, indent=2, ensure_ascii=False))


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "start":   # Hook UserPromptSubmit: der Mensch ist zurück
        p = hook_payload()
        last_stop = next((e for e in reversed(read_all()) if e["event"] == "stop"), None)
        ret = round(now() - last_stop["ts"]) if last_stop else None
        write("start", session=p.get("session_id"), return_s=ret, version=plugin_version(),
              game=game_on(), **category(p.get("cwd", os.getcwd())))
    elif cmd == "stop":  # Hook Stop: der Agent ist fertig
        p = hook_payload()
        last_start = next((e for e in reversed(read_all()) if e["event"] == "start"), None)
        dur = round(now() - last_start["ts"]) if last_start else None
        write("stop", session=p.get("session_id"), duration_s=dur)
    elif cmd == "category":  # Agent prüft, ob die Kategorie schon bekannt ist
        print(json.dumps(category(os.getcwd())))
    elif cmd == "setcat":    # Agent speichert die Antwort des Menschen
        if len(sys.argv) < 4:
            sys.exit("Erwartet: setcat <privat|kunde> <allein|team>")
        set_category(os.getcwd(), sys.argv[2], sys.argv[3])
    elif cmd == "gamification":  # an | aus | status
        arg = sys.argv[2].lower() if len(sys.argv) > 2 else "status"
        if arg in ("on", "an", "ein"):
            set_game(True)
        elif arg in ("off", "aus"):
            set_game(False)
        elif arg != "status":
            sys.exit("Erwartet: gamification <on|off|status>")
        print("on" if game_on() else "off")
    elif cmd == "nextgame":  # nextgame <git|nogit>: welches Spiel ist dran
        print(next_game(len(sys.argv) > 2 and sys.argv[2] == "git"))
    elif cmd == "game":      # game <name> <treffer> <gesamt>  oder  game <name> skip
        name = sys.argv[2] if len(sys.argv) > 2 else ""
        if name not in GAMES:
            sys.exit("Erwartet: game <" + "|".join(GAMES) + "> <treffer> <gesamt> | skip")
        if len(sys.argv) > 3 and sys.argv[3] == "skip":
            write("game", name=name, skipped=True)
        else:
            try:
                hits, total = int(sys.argv[3]), int(sys.argv[4])
            except (IndexError, ValueError):
                sys.exit(f"Erwartet: game {name} <treffer> <gesamt> | game {name} skip")
            write("game", name=name, hits=max(0, min(hits, total)), total=max(0, total))
    elif cmd == "estimate":
        size = sys.argv[2].upper() if len(sys.argv) > 2 else ""
        if size not in ("S", "M", "L"):
            sys.exit("Erwartet: estimate <S|M|L>")
        write("estimate", size=size)
    elif cmd == "correction":
        write("correction", topic=sys.argv[2] if len(sys.argv) > 2 else "")
    elif cmd == "plan":
        write("plan", value=sys.argv[2] if len(sys.argv) > 2 else "no")
    elif cmd == "focus":
        try:
            score = int(sys.argv[2])
        except (IndexError, ValueError):
            sys.exit("Erwartet: focus <1-5>")
        write("focus", score=max(1, min(5, score)))
    elif cmd == "report":
        report()
    elif cmd == "today":
        today()
    elif cmd == "history":
        rows = [e for e in read_all() if e["event"] in ("estimate", "stop")][-20:]
        for e in rows:
            print(e["event"], e.get("size", ""), e.get("duration_s", ""))
    else:
        sys.exit("Befehle: start stop category setcat gamification nextgame game estimate "
                 "correction plan focus report today history")


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as exc:  # Ein Hook darf Claude Code nie blockieren
        print(f"dev-habits: {exc}", file=sys.stderr)
        sys.exit(0)
