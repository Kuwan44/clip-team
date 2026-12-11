# Clip-Team

Du gibst einen Video-Link (YouTube, Kick, Twitch) oder eine lokale Datei rein. Raus kommen fertige 9:16-Clips:
- große Untertitel, bei denen das gesprochene Wort gelb aufleuchtet
- ein animierter Hook-Titel oben in den ersten 3,5 Sekunden (ploppt auf, Schlüsselwort gelb)
- ein passendes Thumbnail pro Clip (bestes Standbild mit Gesicht + großer 3D-Text)
- ein Bildausschnitt, der der Person folgt
- angeglichene Lautstärke
- eine Caption mit #TJR

## Installation (einmalig, auf deinem PC, Windows)
1. Python 3.10 oder neuer installieren: https://www.python.org (beim Installieren „Add to PATH“ anhaken)
2. FFmpeg installieren: `winget install Gyan.FFmpeg`
3. Im Ordner `clip-team`: `pip install -r requirements.txt`
   Für 3D-Thumbnails zusätzlich: `pip install bpy` (braucht Python 3.13). Ohne das werden 2D-Thumbnails gemacht.
4. Optional, aber empfohlen: Ollama installieren (https://ollama.com), dann `ollama pull qwen3:8b`.
   Dann bewertet zusätzlich eine KI jeden Clip und schreibt bessere Hook-Titel.

## Benutzung
    python clipteam.py "https://www.youtube.com/watch?v=VIDEO_ID"
    python clipteam.py link1 link2 link3
    python clipteam.py --list links.txt
    python clipteam.py --watch "https://www.youtube.com/@TJRTrades/streams" --every 30

Mit `--watch` läuft das Programm dauerhaft. Es prüft alle 30 Minuten, ob es ein neues Video gibt, und schneidet es automatisch.
Unter Windows geht das auch per Doppelklick auf `start_watch.bat`.

Wichtige Optionen:
- `--top 5`: so viele Clips pro Video
- `--layout track`: der Ausschnitt folgt der Person (Standard)
- `--layout fit`: ganzes Bild mittig, unscharfer Hintergrund. Gut für Chart plus Facecam.
- `--layout crop --crop-x 0.8`: fester Ausschnitt, 0 = links, 1 = rechts
- `--model medium`: genaueres Mitschreiben, aber langsamer. Ohne Grafikkarte reicht `small`.
- `--llm qwen3:8b`: welches Ollama-Modell bewertet. Mit `off` schaltest du die KI-Bewertung aus.
- `--thumb 3d`: Thumbnail mit Blender in 3D (Standard). `2d` ist schneller, `off` schaltet es ab.
- `--cookies chrome`: nutzt deinen YouTube-Login aus Chrome, falls YouTube „Sign in to confirm you're not a bot“ meldet (nur am eigenen PC)
- `--min 15 --max 55`: Clip-Länge in Sekunden

Ergebnis in `output/<video>/`:
- `clip_01.mp4`
- `clip_01_thumbnail.jpg`
- `clip_01_caption.txt`
- `report.json` mit Score, Gründen und dem Urteil der KI

## Das Team
| Rolle    | Werkzeug              | Aufgabe |
|----------|-----------------------|---------|
| Watcher  | yt-dlp                | prüft regelmäßig einen Kanal auf neue Videos |
| Scout    | yt-dlp                | lädt das Video |
| Listener | faster-whisper, ffmpeg | schreibt mit (mit Wort-Zeitstempeln), misst die Lautstärke |
| Editor   | eigene Logik          | bewertet Momente: Geldbetrag im Hook, Emotion/Lautstärke-Spitze, Story-Wendepunkt, Frage, Hot Take, Sprechdichte |
| Judge    | Ollama (lokale KI)    | bewertet die Kandidaten, schreibt Hook-Titel, wirft Clips raus, die TJR negativ zeigen |
| Tracker  | Ultralytics YOLO      | der 9:16-Ausschnitt folgt der Person, ohne zu wackeln |
| Cutter   | ffmpeg                | Schnitt, Untertitel, animierter Hook-Titel, Lautheit -14 LUFS |
| Designer | Blender, YOLO-Pose, Pillow | sucht das beste Standbild (scharf, Gesicht frontal), Text nie übers Gesicht, 3D-Schrift |
| Checker  | ffprobe               | prüft Länge und Format, schreibt Caption und Hashtags |

Vor dem Hochladen jeden Clip kurz ansehen. TJR nie negativ darstellen, die Kampagnenregeln beachten (mind. 50 % Publikum aus US/CA/UK/AU/NZ).

## Weitere Werkzeuge in `github/` (heruntergeladen, noch nicht eingebaut)
LosslessCut, Remotion, MoneyPrinterTurbo, ComfyUI, n8n, browser-use, OBS Studio, MediaPipe, whisperX, anthropics/skills, Higgsfield-Client, Manim
