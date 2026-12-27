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


RUECKBLICK_BITTE = ("Bitte als Erstes: /dev-habits:rueckblick eingeben. Das wertet deine bisherigen Sessions lokal aus "
                    "(nur Zeitstempel, keine Inhalte) und liefert die Vergleichswerte von vor der Installation.")


def welcome():
    """Hook SessionStart: einmal pro Version eine Begrüßung für den Menschen.
    Erste Installation: was das Plugin tut. Update: nur die neue Version."""
    if os.environ.get("CLAUDE_CODE_REMOTE", "").lower() in ("1", "true"):
        return  # Cloud-Session: ~/.dev-habits ist jedes Mal leer, die Begrüßung käme bei jedem Start
    version = plugin_version()
    prefs = load_json(PREFS)
    seen = prefs.get("welcomed_version")
    if seen == version:
        return
    if seen or LOG.exists():  # Logbuch da: lief schon eine ältere Version
        vorher = f" (vorher {seen})" if seen else ""
        msg = (f"dev-habits wurde auf Version {version} aktualisiert{vorher}. "
               "Neuerungen: https://github.com/FutureHabits/dev-habits/commits/main")
        if not RUECKBLICK.exists():
            msg += "\n\n" + RUECKBLICK_BITTE
    else:
        msg = "\n".join([
            f"dev-habits {version} ist installiert.",
            "Wozu: dev-habits macht sichtbar, wie du mit KI-Agenten arbeitest: wie lange der Agent läuft, "
            "was in der Zwischenzeit passiert und wann du zurückkommst.",
            "",
            "So funktioniert es:",
            "- Vor größeren Aufgaben schätzt der Agent die Größe (S, M, L) und gibt einen Hinweis für die Wartezeit.",
            "- Hooks messen, wie lange der Agent arbeitet und wann du zurückkommst.",
            "- Einmal pro Repository fragt er: privat oder Kunde, allein oder im Team.",
            f"- Daten bleiben lokal in {BASE}/ (nur Zeiten und Zähler, kein Code, keine Prompts).",
            "- Befehle: /dev-habits:report, /dev-habits:retro, /dev-habits:rueckblick",
            '- Bash-Sandbox aktiv? Dann "~/.dev-habits" unter sandbox.filesystem.allowWrite in ~/.claude/settings.json eintragen.',
        ] + ([] if RUECKBLICK.exists() else ["", RUECKBLICK_BITTE]))
    prefs["welcomed_version"] = version
    BASE.mkdir(exist_ok=True)
    PREFS.write_text(json.dumps(prefs))
    print(json.dumps({"systemMessage": msg}, ensure_ascii=False))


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


RUECKBLICK = BASE / "rueckblick.json"
RETURN_BUCKETS = (("unter_10s", 10), ("10_bis_60s", 60), ("1_bis_5min", 300), ("5_bis_60min", 3600))


def buckets(seconds):
    """Verteilung statt Durchschnitt: wie oft fiel die Rückkehrzeit in welche Stufe."""
    out = {name: 0 for name, _ in RETURN_BUCKETS}
    for s in seconds:
        for name, limit in RETURN_BUCKETS:
            if s < limit:
                out[name] += 1
                break
    return out


def iso_ts(value):
    from datetime import datetime
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()
    except Exception:
        return None


def is_human_prompt(e):
    """Echte Eingabe des Menschen: Text, kein Werkzeug-Ergebnis, keine Meta-Nachricht."""
    if e.get("type") != "user" or e.get("isMeta") or e.get("isSidechain"):
        return False
    c = (e.get("message") or {}).get("content")
    if isinstance(c, str):
        texts = [c]
    elif isinstance(c, list):
        if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c):
            return False
        texts = [b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text"]
    else:
        return False
    # Nur Systemtext (<command-...>, <system-reminder> usw.) zählt nicht als Eingabe
    return any(t.strip() and not t.lstrip().startswith("<") for t in texts)


def rueckblick(root=None):
    """Wertet alte Claude-Code-Sessions lokal aus. Liest nur Typ und Zeitstempel,
    nie Inhalte. Zählt nur die Zeit vor der Installation von dev-habits."""
    root = Path(root or os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "projects"
    live = [e["ts"] for e in read_all()]
    cutoff = min(live) if live else None
    durations, returns, interrupts, sessions, days = [], [], 0, 0, set()
    repos = load_json(REPOS)
    per_kontext = {}
    for f in sorted(root.glob("*/*.jsonl")):
        events = []
        for line in f.open(errors="ignore"):
            try:
                e = json.loads(line)
            except ValueError:
                continue
            ts = iso_ts(e.get("timestamp", "")) if e.get("timestamp") else None
            if ts is None or (cutoff and ts >= cutoff):
                continue
            if is_human_prompt(e):
                events.append((ts, "human", e.get("cwd", "")))
            elif e.get("type") == "assistant" and not e.get("isSidechain"):
                events.append((ts, "agent", ""))
            elif e.get("type") == "queue-operation" and e.get("operation") == "enqueue":
                events.append((ts, "queued", ""))
        events.sort()
        humans = [i for i, ev in enumerate(events) if ev[1] == "human"]
        if not humans:
            continue
        sessions += 1
        for n, i in enumerate(humans):
            t0, cwd = events[i][0], events[i][2]
            nxt = humans[n + 1] if n + 1 < len(humans) else len(events)
            agent = [ev[0] for ev in events[i + 1:nxt] if ev[1] == "agent"]
            if not agent:
                continue
            t_end = agent[-1]
            dur = t_end - t0
            if dur <= 0 or dur > 4 * 3600:
                continue
            durations.append(round(dur))
            days.add(time.strftime("%Y-%m-%d", time.localtime(t0)))
            interrupts += sum(1 for ev in events[i + 1:nxt] if ev[1] == "queued" and ev[0] <= t_end)
            kontext = repos.get(repo_key(cwd), UNKNOWN)["kontext"] if cwd else "unbekannt"
            per_kontext[kontext] = per_kontext.get(kontext, 0) + 1
            if n + 1 < len(humans):
                ret = events[humans[n + 1]][0] - t_end
                if 0 <= ret <= 3600:
                    returns.append(round(ret))
    dur_sorted = sorted(durations)
    quart = (lambda q: dur_sorted[min(len(dur_sorted) - 1, int(q * len(dur_sorted)))]) if dur_sorted else (lambda q: None)
    result = {
        "erstellt": time.strftime("%Y-%m-%d"),
        "zeitraum": [min(days), max(days)] if days else None,
        "tage_mit_sessions": len(days),
        "sessions": sessions,
        "agenten_runden": len(durations),
        "runden_je_kontext": per_kontext,
        "runde_dauer_s": {"p25": quart(0.25), "median": median(durations), "p75": quart(0.75), "max": max(durations) if durations else None},
        "rueckkehr_median_s": median(returns),
        "rueckkehr_verteilung": buckets(returns),
        "dazwischengetippt": interrupts,
        "hinweis": "nur Zeiten vor der Installation von dev-habits; keine Inhalte gelesen",
    }
    BASE.mkdir(exist_ok=True)
    RUECKBLICK.write_text(json.dumps(result, ensure_ascii=False))
    return result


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
        if not runs:
            continue  # Spiele ohne Durchlauf weglassen, damit der Report lesbar bleibt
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
    if RUECKBLICK.exists():
        rep["rueckblick"] = load_json(RUECKBLICK)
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
    elif cmd == "welcome":   # Hook SessionStart: Begrüßung nach Installation oder Update
        welcome()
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
    elif cmd == "rueckblick":
        print(json.dumps(rueckblick(sys.argv[2] if len(sys.argv) > 2 else None),
                         indent=2, ensure_ascii=False))
    elif cmd == "history":
        rows = [e for e in read_all() if e["event"] in ("estimate", "stop")][-20:]
        for e in rows:
            print(e["event"], e.get("size", ""), e.get("duration_s", ""))
    else:
        sys.exit("Befehle: start stop welcome category setcat gamification nextgame game estimate "
                 "correction plan focus report today rueckblick history")


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as exc:  # Ein Hook darf Claude Code nie blockieren
        print(f"dev-habits: {exc}", file=sys.stderr)
        sys.exit(0)
