"""Checker: prüft Kampagnen-Regeln und schreibt Caption + Hashtags."""
import json, subprocess

def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    return float(r.stdout.strip() or 0)

def check(clip_path, moment, required_tags=("#TJR",)):
    issues = []
    d = duration(clip_path)
    if d < 7: issues.append(f"zu kurz ({d:.0f}s)")
    if d > 60: issues.append(f"über 60s ({d:.0f}s) – Shorts-Limit beachten")
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "json", str(clip_path)], capture_output=True, text=True)
    s = json.loads(r.stdout)["streams"][0]
    if (s["width"], s["height"]) != (1080, 1920): issues.append(f"Format {s['width']}x{s['height']} statt 1080x1920")
    hook = moment["hook"].strip()
    caption = (hook[:90] + ("…" if len(hook) > 90 else "")) + " " + " ".join(
        list(required_tags) + ["#tjrtrades", "#daytrading", "#futurestrading", "#tradingtips"])
    return {"ok": not issues, "issues": issues, "duration": round(d, 1), "caption": caption,
            "reminder": ("Regeln (CAMPAIGN_RULES.md): nur TikTok/Reels/Shorts, #TJR, TJR nie negativ, kein Hate-Farming, "
                         "keine Logos/fremden Wasserzeichen, keine Bots/Reposts/Collabs, Publikum >=50% US/CA/UK/AU/NZ, "
                         "passende Nische, Auszahlung ab 5.000 Aufrufen.")}
