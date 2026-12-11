"""Judge: ein lokales KI-Sprachmodell (Ollama) bewertet die Kandidaten wie ein Short-Form-Redakteur.

Läuft nur, wenn Ollama auf dem PC läuft (http://localhost:11434). Sonst wird still übersprungen
und die Stichwort-Bewertung des Editors bleibt bestehen.
"""
import json, os, urllib.request

HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")

PROMPT = """You are the editor of a viral short-form clip channel for the day trader TJR (TJR Trades).
Rate this stream transcript excerpt as a standalone TikTok / Reels / Shorts clip.

What goes viral for TJR: a concrete money figure in the first seconds, big emotion (outburst, hype,
laughter), a story turning point, a clear question + answer, a bold hot take, a funny moment.
What fails: needs context to understand, slow start, rambling, pure chart talk.
Campaign rule: the clip must NEVER portray TJR negatively (mocking, embarrassing, controversial in a bad way).

Excerpt ({dur:.0f} s):
\"\"\"{text}\"\"\"

Answer ONLY with JSON:
{{"score": <0-10 virality>, "negative_for_tjr": <true/false>,
  "hook_title": "<max 8 words, English, punchy on-screen title>", "reason": "<one short sentence>"}}"""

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
        if v.get("hook_title"):
            m["title"] = v["hook_title"]
        print(f"   Judge: Kandidat {i}: {v.get('score')}/10 – {v.get('reason','')}")
        kept.append(m)
    kept.sort(key=lambda m: -m["score"])
    return kept[:top]
