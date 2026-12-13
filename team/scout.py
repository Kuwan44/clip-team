"""Scout: lädt ein Video (YouTube, Kick, Twitch, ...) mit yt-dlp herunter."""
import shutil, subprocess, sys, pathlib

FMT_CLIPS = "bv*[height<=1080]+ba/b[height<=1080]/b"
# Nur für Thumbnails: bestes Bild bis 4K, ohne Ton. VP9/H.264 bevorzugt, weil OpenCV die sicher lesen kann.
FMT_THUMB = ("bv*[height<=2160][vcodec^=vp09]/bv*[height<=2160][vcodec^=avc1]/"
             "bv*[height<=2160]/b[height<=2160]/b")

def download(url: str, out_dir: pathlib.Path, cookies_browser: str | None = None,
             fmt: str = FMT_CLIPS, suffix: str = "") -> pathlib.Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    tmpl = str(out_dir / f"%(id)s{suffix}.%(ext)s")
    cmd = [sys.executable, "-m", "yt_dlp", "-f", fmt,
           "--merge-output-format", "mp4", "-o", tmpl, "--print", "after_move:filepath",
           "--no-playlist", "--retries", "5", "--concurrent-fragments", "4"]
    if shutil.which("deno") is None and shutil.which("node"):
        cmd += ["--js-runtimes", "node"]          # YouTube braucht eine JavaScript-Laufzeit
    if cookies_browser:                            # z. B. "chrome": nutzt deinen YouTube-Login (nur lokal am PC)
        cmd += ["--cookies-from-browser", cookies_browser]
    cmd.append(url)
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Download fehlgeschlagen:\n{res.stderr[-1500:]}")
    return pathlib.Path(res.stdout.strip().splitlines()[-1])

def download_thumb_source(url: str, out_dir: pathlib.Path, cookies_browser: str | None = None) -> pathlib.Path | None:
    """Hochauflösende Quelle (bis 4K) nur für Thumbnails. Bei 1080p bleiben für 9:16 nur ~600 px Breite,
    das Thumbnail wird dann unscharf. Schlägt der Download fehl, wird None zurückgegeben."""
    try:
        return download(url, out_dir, cookies_browser, FMT_THUMB, "_thumbsrc")
    except Exception as e:
        print(f"   4K-Quelle für Thumbnails nicht verfügbar ({str(e)[-200:]}), nehme das normale Video")
        return None
