---
name: hooktest
description: Research + Hook-Test-Schleife fürs Clip-Team. Nutzen täglich für die Quellsuche (YouTube-Ausreißer der letzten 72 h), vor jedem neuen Clip-Paket (Hook-Stile verteilen), beim Einplanen (Buffer-Tag setzen) und 24 h nach jedem Post (Zahlen eintragen, Gewinner bestimmen).
---

# Hook-Test-Schleife

Werkzeug: `python -m team.hooklab <befehl>` (nur Standardbibliothek). Daten: `data/hook_results.json`,
Ergebnis für die Erstellung: `data/hook_learnings.md`.

## 1. Research (täglich, Erstellung)
Nicht nur Speed: täglich frisch über alle Kanäle in `data/research_channels.txt` (Liste darf wachsen):
`python -m team.hooklab research --json research.json` → Top 10 Uploads der letzten 72 h, die schneller
laufen als für ihren Kanal üblich (Wert = Aufrufe / (Kanal-Median × Alter/168 h), ab 3x, max. 2 pro Kanal).
Schon genutzte Quellen, Shorts, Musikvideos, Trailer und ganze Spiele sind ausgeblendet.
Optionen: `--max-alter 24` (nur letzte 24 h), `--min-x 5`, `--top 20`, `--max-alter 0` (alle, Dauerbrenner).
Läuft auch in der Cloud (nur Videoliste, kein Download). Der Download zum Schneiden bleibt am PC.

## 2. Skript (Erstellung)
- `data/hook_learnings.md` lesen.
- `python -m team.hooklab plan <anzahl>` → Hook-Stil je Clip (ca. halb Gewinner-Stil, halb Test).
- Je Clip 3 Hooks im zugeteilten Stil schreiben, den stärksten nehmen. Regeln bleiben: großer Text in
  Sekunde 1, nichts erfinden, Flüche zensieren.
- In `report.json` je Clip `"hook_style": "<stil>"` eintragen (neben `"hook"`).

## 3. Test (Posten)
- Beim Einplanen in Buffer jedem Post den Tag `hook-<stil>` geben (Tag einmalig mit `create_tag` anlegen).
- Jeder Clip ist ein eigenes Video. Nie dieselbe Aufnahme mehrfach posten (Kuwans Regel).
- Trial Reels erst ab 200 Followern auf Instagram: dann `metadata.instagram.trialReelGraduationStrategy: "manual"`.

## 4. Analyse (Posten, 24 h nach jedem Post)
- Buffer `list_posts` mit `includeMetrics: true` für die Posts, die seit mind. 24 h live sind.
- Je Post eine Zeile in eine JSON-Liste:
  `{"post_id","clip","style","hook","platform","views","avg_watch_s","duration_s"}`
  (`views` = Views/Video Views, `avg_watch_s` = Avg. Watch Time, `duration_s` = Cliplänge).
- `python -m team.hooklab eintragen zahlen.json` und dann `python -m team.hooklab auswertung`.
- `data/hook_learnings.md` committen und der Erstellung melden, wenn sich der Gewinner ändert.

Punkte: 1.00 = Kontodurchschnitt, 60 % Halte-Quote (Ø-Watchtime / Länge), 40 % Aufrufe, je Plattform.
Ein Stil braucht mindestens 2 Posts, bevor er Gewinner werden kann.
