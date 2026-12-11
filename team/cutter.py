"""Cutter: schneidet den Moment, macht 9:16, brennt große Wort-für-Wort-Untertitel + Hook-Titel ein."""
import subprocess, pathlib

W, H = 1080, 1920

def ffpath(p):
    """Pfad für ffmpeg-Filter (Windows: C\\:/…)."""
    return pathlib.Path(p).resolve().as_posix().replace(":", "\\:")

def _ts(t):
    t = max(t, 0)
    return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"

def _esc(s):
    return s.replace("\\", "").replace("{", "(").replace("}", ")")

def make_ass(words, clip_start, clip_end, hook_title, path: pathlib.Path, font="Inter", per_line=3, max_chars=16):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{font},92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,7,3,2,60,60,560,1
Style: Hook,{font},70,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,3,18,0,8,60,60,220,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    ws = [w for w in words if clip_start <= w["start"] < clip_end]
    groups, cur = [], []
    for w in ws:  # Zeilen nach Zeichenzahl, damit nichts über den Rand ragt
        if cur and (len(cur) >= per_line or len(" ".join(x["text"] for x in cur + [w])) > max_chars):
            groups.append(cur); cur = []
        cur.append(w)
    if cur: groups.append(cur)
    for gi, grp in enumerate(groups):
        g_end = groups[gi + 1][0]["start"] if gi + 1 < len(groups) else grp[-1]["end"] + 0.4
        for k, w in enumerate(grp):  # aktuelles Wort gelb hervorheben
            s = w["start"] - clip_start
            e = (grp[k + 1]["start"] if k + 1 < len(grp) else g_end) - clip_start
            txt = " ".join(("{\\c&H00E6FF&\\fscx110\\fscy110}" + _esc(x["text"]).upper() + "{\\r}") if x is w
                           else _esc(x["text"]).upper() for x in grp)
            lines.append(f"Dialogue: 0,{_ts(s)},{_ts(e)},Cap,,0,0,0,,{txt}")
    if hook_title:
        lines.append(f"Dialogue: 1,{_ts(0)},{_ts(3.5)},Hook,,0,0,0,,{{\\fad(0,250)\\1c&H000000&\\3c&HFFFFFF&}}{_esc(hook_title)}")
    path.write_text(head + "\n".join(lines) + "\n", encoding="utf-8")

def render(video, start, end, words, out: pathlib.Path, hook_title="", layout="fit", crop_x=0.5):
    out.parent.mkdir(parents=True, exist_ok=True)
    ass = out.with_suffix(".ass")
    make_ass(words, start, end, hook_title, ass)
    sub = f"subtitles='{ffpath(ass)}'"
    if layout == "track":  # Kamera folgt der Person (YOLO)
        from . import tracker
        tracker.render_tracked(video, start, end, ass, out)
        return out
    if layout == "crop":   # Vollbild-Ausschnitt, z. B. wenn nur die Facecam wichtig ist
        vf = (f"scale=-2:{H},crop={W}:{H}:(iw-{W})*{crop_x}:0,{sub}")
        fc = None
    else:                  # ganzes Bild mittig + unscharfer Hintergrund (gut für Chart + Facecam)
        fc = (f"[0:v]split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
              f"boxblur=25:2,eq=brightness=-0.15[bg];[b]scale={W}:-2[fg];"
              f"[bg][fg]overlay=(W-w)/2:(H-h)/2-60,{sub}[v]")
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{start:.2f}", "-to", f"{end:.2f}",
           "-i", str(video)]
    cmd += (["-filter_complex", fc, "-map", "[v]", "-map", "0:a?"] if fc else ["-vf", vf])
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", "30", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    return out
