"""Scout: lädt ein Video (YouTube, Kick, Twitch, ...) mit yt-dlp herunter."""
import shutil, subprocess, sys, pathlib

def download(url: str, out_dir: pathlib.Path, cookies_browser: str | None = None) -> pathlib.Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    tmpl = str(out_dir / "%(id)s.%(ext)s")
    cmd = [sys.executable, "-m", "yt_dlp", "-f", "bv*[height<=1080]+ba/b[height<=1080]/b",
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
