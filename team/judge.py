"""Judge: ein lokales KI-Sprachmodell (Ollama) bewertet die Kandidaten wie ein Short-Form-Redakteur.

Läuft nur, wenn Ollama auf dem PC läuft (http://localhost:11434). Sonst wird still übersprungen
und die Stichwort-Bewertung des Editors bleibt bestehen.
"""
import json, os, re, urllib.request

HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")

PROMPT = """You are the editor of a short-form clip channel for the day trader TJR (TJR Trades),
posting to TikTok, Instagram Reels and YouTube Shorts for an official clipping campaign.
Rate this transcript excerpt as a standalone clip.

The campaign wants: FUNNY moments, MEMORABLE QUOTES, and strong REACTIONS / memorable moments from TJR.
Also strong: a concrete money figure early, big emotion, a story turning point, a bold but positive take.
Fails: needs context to understand, slow start, rambling, pure chart talk.
Hard rules (set "negative_for_tjr": true if broken): never portray TJR negatively, no mocking or
embarrassing him, no negative or false narrative ("hate farming"), nothing drug/scandal-centred that
makes him look bad.
Never invent numbers, money amounts or facts that are not in the excerpt.

Excerpt ({dur:.0f} s):
\"\"\"{text}\"\"\"

Answer ONLY with JSON:
{{"score": <0-10 virality>, "negative_for_tjr": <true/false>,
  "hook_title": "<max 7 words, English, a curiosity question to the viewer shown big in the first second, e.g. \"Would you sell at $72K?\">",
  "thumbnail_text": "<2-4 words, English, huge thumbnail text>",
  "highlight_word": "<the single most important word of the hook_title>",
  "reason": "<one short sentence>"}}"""

def available():
    try:
        urllib.request.urlopen(HOST + "/api/tags", timeout=2)
        return True
    except Exception:
        return False

def _ask(model, prompt):
    body = json.dumps({"model": model, "stream": False, "format": "json", "think": False,
                       "options": {"temperature": 0.2},
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request(HOST + "/api/chat", body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(json.loads(r.read())["message"]["content"])

def invented_numbers(text, excerpt):
    """True, wenn der Titel Zahlen enthält, die im Ausschnitt nicht vorkommen (z. B. erfundenes '10x')."""
    nums = lambda t: set(re.findall(r"\d+", t.replace(",", "")))
    return bool(nums(text) - nums(excerpt))

def rerank(moments, model, top):
    """Kombiniert Stichwort-Score (Editor) mit KI-Urteil; verwirft Clips, die TJR negativ zeigen."""
    if not moments:
        return moments
    best = max(m["score"] for m in moments) or 1
    kept = []
    for i, m in enumerate(moments, 1):
        text = " ".join(w["text"] for w in m["words"])
        try:
            v = _ask(model, PROMPT.format(dur=m["end"] - m["start"], text=text[:4000]))
        except Exception as e:
            print(f"   Judge: Kandidat {i} übersprungen ({e})"); kept.append(m); continue
        if v.get("negative_for_tjr"):
            print(f"   Judge: Kandidat {i} verworfen (zeigt TJR negativ): {v.get('reason','')}"); continue
        m["llm"] = v
        m["score"] = round(0.4 * 10 * m["score"] / best + 0.6 * float(v.get("score", 0)), 2)
        for key in ("hook_title", "thumbnail_text"):
            if v.get(key) and invented_numbers(v[key], text):
                print(f"   Judge: '{v[key]}' enthält erfundene Zahlen -> verworfen")
                v[key] = ""
        if v.get("hook_title"):
            m["title"] = v["hook_title"]
        m["thumb_text"] = v.get("thumbnail_text") or v.get("hook_title") or ""
        m["highlight"] = v.get("highlight_word") or ""
        print(f"   Judge: Kandidat {i}: {v.get('score')}/10 – {v.get('reason','')}")
        kept.append(m)
    kept.sort(key=lambda m: -m["score"])
    return kept[:top]
