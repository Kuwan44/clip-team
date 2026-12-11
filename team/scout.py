"""Scout: lädt ein Video (YouTube, Kick, Twitch, ...) mit yt-dlp herunter."""
import subprocess, sys, pathlib

def download(url: str, out_dir: pathlib.Path) -> pathlib.Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    tmpl = str(out_dir / "%(id)s.%(ext)s")
    cmd = [sys.executable, "-m", "yt_dlp", "-f", "bv*[height<=1080]+ba/b[height<=1080]/b",
           "--merge-output-format", "mp4", "-o", tmpl, "--print", "after_move:filepath",
           "--no-playlist", url]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Download fehlgeschlagen:\n{res.stderr[-1500:]}")
    return pathlib.Path(res.stdout.strip().splitlines()[-1])
