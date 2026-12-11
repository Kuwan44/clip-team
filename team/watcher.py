"""Watcher: schaut regelmäßig auf einem Kanal (z. B. TJRs YouTube-Streams) nach neuen Videos."""
import json, pathlib, subprocess, sys

def latest(channel_url, n=5):
    r = subprocess.run([sys.executable, "-m", "yt_dlp", "--flat-playlist", "--playlist-end", str(n),
                        "--print", "%(id)s\t%(webpage_url)s\t%(title)s", channel_url],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-800:])
    out = []
    for line in r.stdout.strip().splitlines():
        vid, url, title = (line.split("\t") + ["", ""])[:3]
        out.append({"id": vid, "url": url or vid, "title": title})
    return out

def new_videos(channel_url, state_file: pathlib.Path, n=5):
    seen = set(json.loads(state_file.read_text(encoding="utf-8"))) if state_file.exists() else set()
    vids = [v for v in latest(channel_url, n) if v["id"] not in seen]
    return vids, seen

def mark_done(state_file: pathlib.Path, seen: set, vid: str):
    seen.add(vid)
    state_file.write_text(json.dumps(sorted(seen)), encoding="utf-8")
