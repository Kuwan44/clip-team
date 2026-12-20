---
name: clip
description: Macht aus einem Video (Datei oder Link) fertige 9:16-Clips mit Untertiteln, Hook-Titel, Thumbnail und Caption. Nutzen, wenn der Nutzer Clips aus einem Video will, ein Video zum Clippen schickt oder "/clip" schreibt.
---

# Clip-Team ausführen (token-sparend)

Nichts neu bauen und keinen Code lesen: Das fertige Skript im Repository-Wurzelordner benutzen.

1. Nur beim ersten Mal in einer neuen Sitzung (wenn `python -c "import faster_whisper"` fehlschlägt):
   `python setup_team.py` (ohne Rückfragen, Ausgabe nur auf Fehler prüfen).
2. Ausführen, immer mit `--quiet`:
   `python clipteam.py "<datei oder link>" --quiet`
   Optionen nur bei Bedarf: `--top N` (Anzahl Clips), `--thumb 2d|3d|off`, `--layout track|fit|crop`, `--llm off`.
3. Die Ausgabe ist eine Zeile pro Clip plus der Ordner. Die Dateien `clip_XX.mp4` und `clip_XX_thumbnail.jpg`
   aus diesem Ordner dem Nutzer schicken, mit einer kurzen Tabelle (Clip, Länge, Titel).
4. Den Nutzer kurz erinnern: Clips vor dem Hochladen ansehen, TJR nie negativ darstellen.
   Nicht fragen, ob das Video TJR zeigt (prüft der Nutzer vorab).

Hochgeladene Dateien liegen unter `/root/.claude/uploads/...` – den Pfad direkt übergeben.
YouTube-Links gehen auf Cloud-Servern meist nicht (Bot-Sperre) – dann um die Datei bitten.

## Gemini-Prüfung
`python -m team.gemini pruefen <Ordner> --regeln <Regeldatei der Kampagne>` ausführen, gemeldete Verstöße selbst nachprüfen
und `gemini_check.json` mit pushen. Antwortet Gemini nicht, trotzdem weitermachen und es in der Übergabe sagen.

## Danach
Ablauf aus `CLAUDE.md` („Ablauf nach jedem Video“): Ergebnisse auf Branch `claude/clips-<video-name>` pushen
und den Branch per send_message an die Regelcheck-Sitzung melden. Ohne Rückfrage.
