"""Hook-Labor: testet Hook-Stile und spielt den Gewinner in die nächsten Clips zurück.

Idee nach dem Workflow von @chase_ai_ (TikTok, Dez 2026), angepasst an unser Konto:
  Research  -> `research`: täglich über viele YouTube-Kanäle (data/research_channels.txt) die Uploads
               der letzten 72 h, die schneller laufen als für ihren Kanal üblich. Nicht nur Speed.
               (`ausreisser` = dasselbe für eine fertige JSON-Liste.)
  Skript    -> `plan`: jeder neue Clip bekommt einen Hook-Stil, 3 Hook-Vorschläge je Clip schreibt Claude
  Test      -> jeder Clip läuft mit seinem Stil; in Buffer bekommt der Post den Tag `hook-<stil>`
  Analyse   -> `eintragen` + `auswertung` nach 24 h: welcher Stil hält die Leute am längsten
  Rückkanal -> data/hook_learnings.md: Gewinner-Stil + beste Hooks, liest die Erstellung vor jedem Paket

Warum nicht 5 Fassungen desselben Clips als Trial Reels wie im Original?
  - Instagram Trial Reels brauchen mindestens 200 Follower (Profi-Konto). @rawpeakclipz hat ca. 6.
  - Kuwans Regel: kein Video wird wiederverwendet. Deshalb testen wir Stile über VERSCHIEDENE Clips.
  Sobald das Konto 200 Follower hat, kann Buffer Trial Reels posten
  (metadata.instagram.trialReelGraduationStrategy = "manual").

Nur Standardbibliothek. Aufruf: python -m team.hooklab <befehl> ...
"""
import argparse, json, pathlib, statistics, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RESULTS = DATA / "hook_results.json"
LEARNINGS = DATA / "hook_learnings.md"

# Hook-Stile: Name -> (Beschreibung, Beispiel). Beispiele aus echten Speed-Clips.
STYLES = {
    "frage":     ("Neugier-Frage an den Zuschauer", "Can Speed return ONE serve from Serena Williams?"),
    "zahl":      ("Konkrete Zahl oder Wette vorne", "108 mph serve vs Speed"),
    "reaktion":  ("Starke Gefühlsreaktion ankündigen", "He finally met Neymar and lost his mind 😭"),
    "spannung":  ("Ausgang offenlassen, bis zum Ende schauen", "Wait for his face at the end…"),
    "pov":       ("POV / Zuschauer mitten rein", "POV: you bet Speed can't do a backflip"),
}
EXPLORE_SHARE = 0.5     # Anteil Clips, die NICHT den aktuellen Gewinner-Stil bekommen
MIN_POSTS = 2           # so viele Posts braucht ein Stil, bevor er Gewinner werden kann


def _load():
    if RESULTS.exists():
        return json.loads(RESULTS.read_text(encoding="utf-8"))
    return []


def _save(rows):
    DATA.mkdir(exist_ok=True)
    RESULTS.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")


def _score_rows(rows):
    """Punkte je Post: 60 % Halte-Quote (Ø-Watchtime / Länge), 40 % Aufrufe,
    jeweils geteilt durch den Median derselben Plattform. 1.0 = Durchschnitt des Kontos."""
    by_pf = {}
    for r in rows:
        by_pf.setdefault(r["platform"], []).append(r)
    out = []
    for pf, rs in by_pf.items():
        ret = [r["avg_watch_s"] / r["duration_s"] for r in rs if r.get("duration_s")]
        med_ret = statistics.median(ret) if ret else 0
        med_views = statistics.median([r["views"] for r in rs]) or 0
        for r in rs:
            rr = r["avg_watch_s"] / r["duration_s"] if r.get("duration_s") else 0
            s_ret = rr / med_ret if med_ret else 1.0
            s_views = r["views"] / med_views if med_views else 1.0
            out.append({**r, "retention": rr, "score": 0.6 * s_ret + 0.4 * s_views})
    return out


def ranking(rows=None):
    scored = _score_rows(rows if rows is not None else _load())
    per = {}
    for r in scored:
        per.setdefault(r["style"], []).append(r)
    table = []
    for st, rs in per.items():
        table.append({"style": st, "posts": len(rs),
                      "score": statistics.mean(r["score"] for r in rs),
                      "views": statistics.median(r["views"] for r in rs),
                      "retention": statistics.mean(r["retention"] for r in rs),
                      "best": max(rs, key=lambda r: r["score"])})
    table.sort(key=lambda t: t["score"], reverse=True)
    return table


def winner(table=None):
    table = table if table is not None else ranking()
    for t in table:
        if t["posts"] >= MIN_POSTS:
            return t["style"]
    return None


def plan(n, table=None):
    """Verteilt Stile auf n neue Clips: ca. die Hälfte Gewinner-Stil, der Rest rotiert die anderen
    (am wenigsten getestete zuerst). Ohne Gewinner: reine Rotation über alle Stile."""
    table = table if table is not None else ranking()
    win = winner(table)
    tested = {t["style"]: t["posts"] for t in table}
    others = sorted((s for s in STYLES if s != win), key=lambda s: tested.get(s, 0))
    n_win = 0 if win is None else n - round(n * EXPLORE_SHARE)
    out, i = [], 0
    for k in range(n):
        # Gewinner und Test-Stile abwechseln, damit gleiche Stile nicht direkt hintereinander kommen
        if n_win and k % 2 == 0:
            out.append(win); n_win -= 1
        else:
            out.append(others[i % len(others)]); i += 1
    return out


def write_learnings(table=None):
    table = table if table is not None else ranking()
    win = winner(table)
    lines = ["# Hook-Learnings (automatisch aus `python -m team.hooklab auswertung`)", ""]
    if win:
        lines += [f"**Aktueller Gewinner-Stil: {win}** – {STYLES[win][0]}.",
                  "Etwa die Hälfte der neuen Clips bekommt diesen Stil, der Rest testet die anderen.", ""]
    else:
        lines += [f"Noch kein Gewinner (jeder Stil braucht mindestens {MIN_POSTS} ausgewertete Posts).", ""]
    lines += ["| Stil | Posts | Punkte | Ø Halte-Quote | Median Aufrufe | Bester Hook |",
              "|---|---|---|---|---|---|"]
    for t in table:
        lines.append(f"| {t['style']} | {t['posts']} | {t['score']:.2f} | {t['retention']:.0%} | "
                     f"{t['views']:.0f} | {t['best']['hook']} |")
    untested = [s for s in STYLES if s not in {t['style'] for t in table}]
    if untested:
        lines += ["", "Noch nicht getestet: " + ", ".join(untested)]
    lines += ["", "Punkte: 1.00 = Kontodurchschnitt. 60 % Halte-Quote (Ø-Watchtime / Cliplänge), 40 % Aufrufe."]
    DATA.mkdir(exist_ok=True)
    LEARNINGS.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return LEARNINGS


def add(entries):
    """entries: Liste von {post_id, clip, style, hook, platform, views, avg_watch_s, duration_s, ...}.
    Gleiche post_id wird überschrieben (neuere Zahlen gewinnen)."""
    rows = {r["post_id"]: r for r in _load()}
    for e in entries:
        if e["style"] not in STYLES:
            raise ValueError(f"Unbekannter Stil {e['style']!r}, erlaubt: {', '.join(STYLES)}")
        for k in ("post_id", "clip", "hook", "platform", "views", "avg_watch_s", "duration_s"):
            if k not in e:
                raise ValueError(f"Feld {k!r} fehlt in {e}")
        rows[e["post_id"]] = e
    _save(list(rows.values()))
    return len(rows)


def outliers(videos, covered=(), top=10):
    """videos: Liste von {id, title, views}. Liefert die Videos mit dem höchsten Vielfachen
    des Kanal-Medians, ohne bereits verwendete Quellen."""
    med = statistics.median(v["views"] for v in videos) or 1
    cov = set(covered)
    res = [{**v, "x_median": v["views"] / med} for v in videos if v["id"] not in cov]
    res.sort(key=lambda v: v["x_median"], reverse=True)
    return res[:top]


CHANNELS = DATA / "research_channels.txt"


def scan_channel(handle, last=30):
    """Letzte `last` Videos eines YouTube-Kanals per yt-dlp (nur Liste, kein Download)."""
    import subprocess
    url = handle if handle.startswith("http") else f"https://www.youtube.com/{handle.lstrip('/')}/videos"
    res = subprocess.run([sys.executable, "-m", "yt_dlp", "--flat-playlist", "-J", "--playlist-end", str(last),
                          "--extractor-args", "youtubetab:approximate_date", url],
                         capture_output=True, text=True, timeout=180)
    if res.returncode != 0:
        raise RuntimeError(res.stderr[-300:])
    d = json.loads(res.stdout)
    return [{"id": e["id"], "title": e.get("title", ""), "views": e["view_count"], "channel": d.get("channel") or handle,
             "duration": e.get("duration"), "timestamp": e.get("timestamp")}
            for e in d.get("entries", []) if e.get("view_count")]


SKIP_TITLES = ("official music video", "trailer", "full game", "full film", "livestream")


def research(channels, last=30, min_x=3.0, top=10, min_duration=180, min_views=50_000, max_age_h=72):
    """Research-Agent: findet Videos, die GERADE besser laufen als üblich für ihren Kanal.

    Pro Kanal: Median der Aufrufe der letzten `last` Videos = „normales Video“.
    Mit `max_age_h` (Standard 72 h) zählen nur frische Uploads. Erwartung für ein frisches Video:
    Median * Alter/168 h (ein normales Video holt seinen Median grob in der ersten Woche).
    Wert = Aufrufe / Erwartung, also Tempo im Vergleich zum Kanal. Ohne `max_age_h`: Aufrufe / Median.
    Ausgeblendet: schon genutzte Quellen, Shorts unter `min_duration` s, unter `min_views` Aufrufen,
    Musikvideos/Trailer/ganze Spiele."""
    import time
    now = time.time()
    cov, hits, errors = _covered_sources(), [], []
    for ch in channels:
        try:
            vids = scan_channel(ch, last)
        except Exception as e:
            errors.append((ch, str(e)[-120:])); continue
        if len(vids) < 5:
            continue
        med = statistics.median(v["views"] for v in vids) or 1
        for v in vids:
            if (v["id"] in cov or (v["duration"] or 0) < min_duration or v["views"] < min_views
                    or any(t in v["title"].lower() for t in SKIP_TITLES)):
                continue
            age_h = (now - v["timestamp"]) / 3600 if v.get("timestamp") else None
            if max_age_h:
                if age_h is None or age_h > max_age_h:
                    continue
                expected = med * min(1.0, max(age_h, 6) / 168)
            else:
                expected = med
            x = v["views"] / expected
            if x >= min_x:
                hits.append({**v, "x_median": x, "channel_median": med,
                             "age_h": round(age_h) if age_h is not None else None,
                             "views_per_h": round(v["views"] / max(age_h, 1)) if age_h else None})
    hits.sort(key=lambda v: v["x_median"], reverse=True)
    per, out = {}, []                       # höchstens 2 Videos pro Kanal, damit die Mischung breit bleibt
    for v in hits:
        if per.get(v["channel"], 0) < 2:
            out.append(v); per[v["channel"]] = per.get(v["channel"], 0) + 1
    return out[:top], errors


def _covered_sources():
    """Quell-IDs aus allen output/*/report.json (Feld "source")."""
    ids = set()
    for rep in (ROOT / "output").glob("*/report.json"):
        try:
            for c in json.loads(rep.read_text(encoding="utf-8")).get("clips", []):
                src = c.get("source", "")
                if "v=" in src:
                    ids.add(src.split("v=")[1][:11])
        except Exception:
            pass
    return ids


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m team.hooklab", description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("stile", help="Hook-Stile auflisten")
    p = sub.add_parser("plan", help="Stile für n neue Clips verteilen"); p.add_argument("n", type=int)
    p = sub.add_parser("eintragen", help="Zahlen aus JSON-Datei eintragen"); p.add_argument("datei")
    sub.add_parser("auswertung", help="Rangliste + data/hook_learnings.md schreiben")
    p = sub.add_parser("ausreisser", help="Quellvideos mit ungewöhnlich vielen Aufrufen")
    p.add_argument("datei", help="JSON-Liste {id,title,views}"); p.add_argument("--top", type=int, default=10)
    p = sub.add_parser("research", help="Ausreißer über alle Kanäle in data/research_channels.txt")
    p.add_argument("--last", type=int, default=30); p.add_argument("--min-x", type=float, default=3.0)
    p.add_argument("--max-alter", type=float, default=72, help="nur Uploads der letzten N Stunden (0 = alle)")
    p.add_argument("--top", type=int, default=10); p.add_argument("--json", help="Ergebnis zusätzlich als JSON speichern")
    a = ap.parse_args(argv)

    if a.cmd == "stile":
        for k, (d, ex) in STYLES.items():
            print(f"{k:9} {d}  z. B. „{ex}“")
    elif a.cmd == "plan":
        for i, st in enumerate(plan(a.n), 1):
            print(f"Clip {i}: {st:9} ({STYLES[st][0]})  Buffer-Tag: hook-{st}")
    elif a.cmd == "eintragen":
        n = add(json.loads(pathlib.Path(a.datei).read_text(encoding="utf-8")))
        print(f"{n} Posts gespeichert in {RESULTS.relative_to(ROOT)}")
    elif a.cmd == "auswertung":
        table = ranking()
        if not table:
            print("Noch keine Zahlen. Erst `eintragen`."); return 1
        for t in table:
            print(f"{t['style']:9} Posts {t['posts']:2}  Punkte {t['score']:.2f}  "
                  f"Halte-Quote {t['retention']:.0%}  Aufrufe {t['views']:.0f}")
        print(f"Gewinner: {winner(table) or 'noch keiner'}  -> {write_learnings(table).relative_to(ROOT)}")
    elif a.cmd == "ausreisser":
        vids = json.loads(pathlib.Path(a.datei).read_text(encoding="utf-8"))
        for v in outliers(vids, _covered_sources(), a.top):
            print(f"{v['x_median']:5.1f}x  {v['views']:>12,}  {v['id']}  {v['title']}")
    elif a.cmd == "research":
        chans = [l.split("#")[0].strip() for l in CHANNELS.read_text(encoding="utf-8").splitlines()]
        hits, errors = research([c for c in chans if c], a.last, a.min_x, a.top, max_age_h=a.max_alter or None)
        for v in hits:
            age = f"{v['age_h']}h" if v.get("age_h") is not None else "?"
            print(f"{v['x_median']:5.1f}x  {v['views']:>12,}  {age:>5}  {v['channel'][:22]:22}  https://youtu.be/{v['id']}  {v['title'][:60]}")
        for ch, e in errors:
            print(f"Fehler bei {ch}: {e}", file=sys.stderr)
        if a.json:
            pathlib.Path(a.json).write_text(json.dumps(hits, indent=1, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
