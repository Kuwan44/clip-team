#!/usr/bin/env python3
"""Clip-Team: Video-Link rein -> fertige 9:16-Clips mit Untertiteln + Captions raus.

  python clipteam.py "https://www.youtube.com/watch?v=..."            # ein Video
  python clipteam.py link1 link2 datei.mp4                             # mehrere
  python clipteam.py --list links.txt                                  # Links aus Datei
  python clipteam.py --watch "https://www.youtube.com/@TJRTrades/streams" --every 30   # automatisch

Team:
  Scout    -> lädt das Video (yt-dlp)
  Listener -> Transkript mit Wort-Zeitstempeln (faster-whisper) + Lautstärke (ffmpeg)
  Editor   -> bewertet Momente nach viralen Mustern (Geld, Emotion, Story, Frage, Hot Take)
  Judge    -> lokale KI (Ollama) bewertet die besten Kandidaten, schreibt Hook-Titel, filtert Negatives
  Tracker  -> Kamera folgt der Person (YOLO) beim 9:16-Zuschnitt
  Cutter   -> schneidet, Wort-für-Wort-Untertitel, animierter Hook-Titel, Lautheit normalisiert
  Designer -> passendes Thumbnail pro Clip (bestes Standbild + großer Text, 3D mit Blender oder 2D)
  Checker  -> prüft Länge/Format, schreibt Caption mit #TJR
  Watcher  -> schaut regelmäßig nach neuen Videos auf einem Kanal
"""
import argparse, contextlib, importlib.util, io, json, os, pathlib, re, sys, time, warnings
warnings.filterwarnings("ignore")
os.environ.setdefault("YOLO_VERBOSE", "False")
ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

def ensure_ready():
    """Kompletter Ablauf in einem Befehl: fehlt etwas, wird es automatisch eingerichtet."""
    import shutil, subprocess
    missing = [m for m in ("yt_dlp", "faster_whisper", "cv2", "ultralytics", "PIL")
               if importlib.util.find_spec(m) is None]
    if missing:
        print(f"⚙️  Erste Einrichtung (fehlt: {', '.join(missing)}) …")
        subprocess.run([sys.executable, str(ROOT / "setup_team.py")], cwd=ROOT)
    if not shutil.which("ffmpeg"):
        sys.exit("FFmpeg fehlt. Windows: winget install Gyan.FFmpeg")
    ollama = shutil.which("ollama")
    if ollama:  # Ollama im Hintergrund starten, falls installiert, aber nicht aktiv
        import urllib.request
        try:
            urllib.request.urlopen("http://localhost:11434/api/tags", timeout=2)
        except Exception:
            subprocess.Popen([ollama, "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(3)

ensure_ready()
from team import scout, listener, editor, cutter, checker, gemini, judge, watcher, thumbnail

def process(source, a):
    out = pathlib.Path(a.out)
    src = pathlib.Path(source)
    if not src.exists():
        print("🕵️  Scout: lade Video …"); src = scout.download(source, out / "downloads", a.cookies)
    name = re.sub(r"[^\w-]", "_", src.stem)[:40]
    work = out / name; work.mkdir(parents=True, exist_ok=True)

    print("👂 Listener: Transkript + Lautstärke …")
    words = json.loads(pathlib.Path(a.transcript).read_text()) if a.transcript else \
        listener.transcribe(src, work / "transcript.json", a.model, a.lang)
    loud = listener.loudness(src)

    print("🧠 Editor: suche die besten Momente …")
    pool = a.top * 3 if a.llm or a.gemini else a.top
    moments = [m for m in editor.find_moments(words, loud, a.min, a.max, pool) if m["score"] >= a.min_score]
    if a.llm and moments:
        print(f"⚖️  Judge: KI ({a.llm}) bewertet {len(moments)} Kandidaten …")
        moments = judge.rerank(moments, a.llm, len(moments) if a.gemini else a.top)
    if a.gemini and moments:
        print(f"✨ Gemini: zweite Meinung zu {len(moments)} Kandidaten …")
        moments = judge.second_opinion(moments, a.top)
    moments = moments[:a.top]
    if not moments:
        print("Keine guten Momente gefunden."); return []

    report = []
    for i, m in enumerate(moments, 1):
        hw = m["hook"].split()
        title = m.get("title") or " ".join(hw[:6]) + ("…" if len(hw) > 6 else "")
        clip = work / f"clip_{i:02d}.mp4"
        print(f"✂️  Cutter ({a.layout}): Clip {i}  {m['start']:.0f}s–{m['end']:.0f}s  Score {m['score']}  {m['tags']}")
        cutter.render(src, m["start"], m["end"], m["words"], clip, title, a.layout, a.crop_x, m.get("highlight", ""))
        thumb = None
        if a.thumb != "off":
            print(f"🎨 Thumbnail ({a.thumb}) …")
            thumb = thumbnail.make(src, m["start"], m["end"], m.get("thumb_text") or title,
                                   work / f"clip_{i:02d}_thumbnail.jpg", m.get("highlight", ""), a.thumb,
                                   variant=(i - 1 + int(time.time() // 86400)) % 5)
        res = checker.check(clip, m)
        report.append({"folder": str(work.resolve()), "clip": clip.name, "start": m["start"], "end": m["end"], "score": m["score"],
                       "tags": m["tags"], "hook": m["hook"], "title": title, "llm": m.get("llm"), "gemini": m.get("gemini"),
                       "thumbnail": thumb.name if thumb else None, **res})
        (work / f"clip_{i:02d}_caption.txt").write_text(res["caption"] + "\n")
    (work / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False))
    print(f"\n✅ Fertig: {len(report)} Clips in {work}/  (Details: report.json)")
    for r in report:
        print(f"  {r['clip']}  {r['duration']}s  {'OK' if r['ok'] else '⚠ ' + '; '.join(r['issues'])}\n     {r['caption']}")
    return report

def summary(report, out):
    """Kompakte Ausgabe: eine Zeile pro Clip."""
    if not report:
        print("Keine guten Momente gefunden."); return
    for r in report:
        folder = (out / r["clip"]).parent
        g = f"{r['gemini']['score']:g}/10" if r.get("gemini") else "nicht genutzt"
        print(f"{r['clip']} | {r['duration']}s | Score {r['score']} | {'OK' if r['ok'] else '; '.join(r['issues'])} | "
              f"Titel: {r['title']} | Thumb: {r.get('thumbnail')} | Gemini: {g}")
    print("Ordner:", report[0].get("folder", ""))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sources", nargs="*", help="Video-URLs oder lokale Dateien")
    ap.add_argument("--list", help="Textdatei mit einem Link pro Zeile")
    ap.add_argument("--watch", help="Kanal-/Playlist-URL, die regelmäßig geprüft wird")
    ap.add_argument("--every", type=float, default=30, help="Minuten zwischen zwei Prüfungen (--watch)")
    ap.add_argument("--top", type=int, default=5)
    ap.add_argument("--min", type=float, default=15)
    ap.add_argument("--max", type=float, default=55)
    has_yolo = importlib.util.find_spec("ultralytics") is not None
    ap.add_argument("--layout", choices=["track", "fit", "crop"], default="track" if has_yolo else "fit",
                    help="track = Kamera folgt der Person, fit = ganzes Bild + Blur, crop = fester Ausschnitt")
    has_bpy = importlib.util.find_spec("bpy") is not None
    ap.add_argument("--thumb", choices=["3d", "2d", "off"], default="3d" if has_bpy else "2d",
                    help="Thumbnail pro Clip: 3d (Blender), 2d (schnell) oder off")
    ap.add_argument("--crop-x", type=float, default=0.5, help="0=links, 0.5=Mitte, 1=rechts (nur --layout crop)")
    ap.add_argument("--model", default="small", help="Whisper-Modell: tiny/base/small/medium/large-v3")
    ap.add_argument("--lang", default="en")
    ap.add_argument("--llm", default="auto", help="Ollama-Modell (z. B. qwen3:8b), 'auto' oder 'off'")
    ap.add_argument("--gemini", choices=["auto", "off"], default="auto", help="Gemini als zweite Meinung")
    ap.add_argument("--transcript", help="vorhandenes Wort-Transkript (JSON) statt Whisper")
    ap.add_argument("--out", default="output")
    ap.add_argument("--min-score", type=float, default=10, help="schwache Momente überspringen")
    ap.add_argument("--cookies", help="Browser für den YouTube-Login (chrome, firefox, edge), falls YouTube 'not a bot' verlangt")
    ap.add_argument("--quiet", action="store_true", help="nur eine kurze Zusammenfassung ausgeben (spart Tokens)")
    a = ap.parse_args()

    if a.llm == "auto":
        a.llm = None
        if judge.available():
            import urllib.request
            have = [m["name"] for m in json.loads(urllib.request.urlopen(judge.HOST + "/api/tags").read())["models"]]
            pref = [m for m in ("qwen3:8b", "qwen3:4b") if m in have] or have
            a.llm = pref[0] if pref else None
    elif a.llm == "off":
        a.llm = None
    a.gemini = a.gemini == "auto" and gemini.available()
    print(f"Einstellungen: Layout={a.layout}  KI-Judge={'aus (Ollama läuft nicht)' if not a.llm else a.llm}  Gemini={'an' if a.gemini else 'aus'}")

    sources = list(a.sources)
    if a.list:
        sources += [l.strip() for l in pathlib.Path(a.list).read_text().splitlines() if l.strip() and not l.startswith("#")]
    for s in sources:
        try:
            if a.quiet:
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
                    rep = process(s, a)
                summary(rep, pathlib.Path(a.out))
            else:
                process(s, a)
        except Exception as e:
            print(f"❌ {s}: {str(e)[-300:]}")

    if a.watch:
        state = pathlib.Path(a.out) / "watch_state.json"; state.parent.mkdir(parents=True, exist_ok=True)
        if not state.exists():  # beim ersten Start nur merken, nicht die ganze Historie schneiden
            vids, seen = watcher.new_videos(a.watch, state)
            for v in vids[1:]: watcher.mark_done(state, seen, v["id"])
        while True:
            try:
                vids, seen = watcher.new_videos(a.watch, state)
                for v in vids:
                    print(f"\n🔔 Neu: {v['title']}")
                    process(v["url"], a)
                    watcher.mark_done(state, seen, v["id"])
            except Exception as e:
                print(f"❌ Watch-Fehler: {e}")
            print(f"⏳ Nächste Prüfung in {a.every:.0f} min …"); time.sleep(a.every * 60)

    if not sources and not a.watch:
        ap.print_help()

if __name__ == "__main__":
    main()
