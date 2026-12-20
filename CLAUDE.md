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

## Gemini als zweite Meinung (Vorgabe des Nutzers, 20.12.2026)
- Bei Clip-Auswahl, Hooks und Regelcheck immer Gemini dazunehmen. Läuft nur auf dem PC des Nutzers,
  über sein Pro-Abo (`agy`), der API-Schlüssel ist nur Reserve.
- Auswahl: passiert in `clipteam.py` automatisch. Bei selbst geschnittenen Clips (z. B. Freecash) Kandidaten und Hooks mit
  `python -m team.gemini frage "..."` gegenprüfen (Bilder mit `--datei`).
- Vor der Übergabe an den Regelcheck: `python -m team.gemini pruefen output/<video> --regeln <Regeldatei der Kampagne>`.
  Das schreibt `gemini_check.json` in den Ordner. Die Datei mit pushen, damit der Regelcheck sie auch ohne PC lesen kann.
- Gemini berät nur und kann sich irren. Jeden gemeldeten Verstoß selbst nachprüfen. Ein "ok" ersetzt den Regelcheck nicht.
- Antwortet Gemini nicht, normal weiterarbeiten und das in der Übergabe sagen. Kein Post wartet auf Gemini.
- API-Schlüssel nie ausgeben, in Dateien schreiben oder committen.

## Ablauf nach jedem Video (vom Nutzer festgelegt, 13.12.2026)
1. Clips machen (siehe oben).
2. Ergebnisse auf einen eigenen Branch pushen, nie auf main: `claude/clips-<video-name>`.
   Nur `output/<video>/clip_XX.mp4`, `clip_XX_thumbnail.jpg`, `clip_XX_caption.txt`, `report.json`, `gemini_check.json` (mit `git add -f`).
3. Branch-Namen und Dateiliste per send_message an die Regelcheck-Sitzung „Team chat im Repo“
   (session_01KNhCveawJGWUn4Vaz2x6FK) schicken. Die prüft gegen CAMPAIGN_RULES.md; gepostet wird von
   „Team chat review und posting“.
