# Clip-Team – Hinweise für Claude

- Clips machen: `python clipteam.py "<datei oder link>" --quiet` (siehe `.claude/skills/clip/SKILL.md`). Nichts neu bauen.
- Kampagnenregeln stehen in `CAMPAIGN_RULES.md` und gelten für jeden Clip, jede Caption und jedes Thumbnail.
  Vor dem Ausliefern kurz dagegen prüfen und den Nutzer auf Verstöße hinweisen.
- Antworten an den Nutzer auf Deutsch, kurz.
- Nie fragen, ob ein Video TJR zeigt: Der Nutzer prüft das immer, bevor er Video oder Link schickt.
- Hook: In der ersten Sekunde ein großer, neugierig machender Fragetext (z. B. „Would you sell at $72K?“), zusätzlich zu den Untertiteln.
- Captions mit Nischen-Tags: #TJR #tjrtrades #daytrading #futurestrading #tradingtips (kein #fyp/#reels/#shorts).
- Flüche im Ton piepen und im Untertitel zensieren (TikTok sperrt sonst den Für-dich-Feed).
- Thumbnails: echtes, scharfes Standbild aus der Quelle (ohne eingebrannte Untertitel), ohne Freistellen und ohne Gesichts-KI, mit flachem Text.
- Schritte 1–3 unten ohne Rückfrage ausführen (Generalfreigabe des Nutzers, 13.12.2026).

## Ablauf nach jedem Video (vom Nutzer festgelegt, 13.12.2026)
1. Clips machen (siehe oben).
2. Ergebnisse auf einen eigenen Branch pushen, nie auf main: `claude/clips-<video-name>`.
   Nur `output/<video>/clip_XX.mp4`, `clip_XX_thumbnail.jpg`, `clip_XX_caption.txt`, `report.json` (mit `git add -f`).
3. Branch-Namen und Dateiliste per send_message an die Regelcheck-Sitzung „Team chat im Repo“
   (session_01KNhCveawJGWUn4Vaz2x6FK) schicken. Die prüft gegen CAMPAIGN_RULES.md; gepostet wird von
   „Team chat review und posting“.

## Worker und Speicherplatz (22.12.2026)
- Parallele Python-Läufe nur über `team.workers.pool(n)` im `with`-Block: Die Worker beenden sich selbst, wenn der Elternprozess abbricht.
- Am Ende jedes Laufs `python -m team.workers --beenden` (oder `pruefen()` im Skript): Es meldet und beendet verwaiste multiprocessing-Worker, sonst nichts.
- Daten (Downloads, Rohmaterial, Zwischendateien, Clips) liegen auf K:, nicht auf C: (Wunsch des Nutzers). Speicherort: `K:\clip-team-data\output`, `clipteam.py --out K:\clip-team-data\output`.
