"""Editor: findet die stärksten Momente.

Bewertet Kandidaten-Ausschnitte nach den Mustern, die bei TJR-Clips viral gehen:
  1. Geldbeträge / Gewinn / Verlust im Hook ("I just made 62K ...")
  2. Emotion: Ausraster, Schreien, Lachen  -> Lautstärke-Spitzen + Ausrufe
  3. Story-Wendepunkt ("the moment", "that's when", "turned profitable")
  4. Frage + Antwort ("why I stopped trading forex")
  5. Kurz & dicht: viel Sprache, keine Pausen
"""
import re, statistics

MONEY = re.compile(r"(\$\s?\d[\d,.]*\s?(k|K|m|M|thousand|million)?|\b\d[\d,.]*\s?(k|K|grand|thousand|million|bucks|dollars)\b)")
KEYWORDS = {
    "money": (3.0, r"\b(billionaires?|millionaires?|more money|profit|profitable|made|lost|loss|blew|blown|account|payout|funded|million|rich|broke|liquidated|stopped out|stop loss|green|red day)\b"),
    "emotion": (2.0, r"\b(oh my god|no way|let's go|lets go|come on|what the|holy|insane|crazy|bro|dude|wow|stop|shut up|are you serious|i can't|unbelievable|dumb|stupid)\b"),
    "story": (2.0, r"\b(told me|my parents|my dad|teachers?|never going to make|you're never|people said|everybody said|i moved|i quit|the moment|that's when|turned|first time|when i was|i quit|i almost|changed my life|never again|the reason|the truth|secret|nobody tells you)\b"),
    "question": (1.5, r"\b(why|how do you|how did you|what would you|should i|is it worth)\b"),
    "funny": (2.5, r"\b(haha|hahaha|lol|i'm dead|bro what|that's hilarious|funny|joke|i'm joking|i'm kidding|laughing)\b"),
    "quote": (2.0, r"\b(remember this|listen to me|here's the thing|the truth is|you have to|you need to|if you want|discipline|consistency|patience|the market doesn't care)\b"),
    "hot_take": (1.5, r"\b(never|always|worst|best|scam|everyone|nobody|honestly|real talk|biggest mistake)\b"),
}
KW = {k: (w, re.compile(p, re.I)) for k, (w, p) in KEYWORDS.items()}

def sentences(words):
    """Gruppiert Wörter zu Sätzen (Satzzeichen oder Pause > 0.7 s)."""
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        gap = (nxt["start"] - w["end"]) if nxt else 99
        nxt_cap = bool(nxt) and nxt["text"][:1].isupper() and nxt["text"] != "I"
        if (w["text"][-1:] in ".?!" or gap > 0.7
                or (len(cur) >= 8 and (gap > 0.35 or w["text"][-1:] == "," or nxt_cap))
                or len(cur) >= 30):
            out.append({"start": cur[0]["start"], "end": cur[-1]["end"],
                        "text": " ".join(x["text"] for x in cur), "words": cur})
            cur = []
    return out

def _z(vals, x):
    if len(vals) < 2:
        return 0.0
    sd = statistics.pstdev(vals) or 1.0
    return (x - statistics.mean(vals)) / sd

def score_text(text):
    s, tags = 0.0, []
    if MONEY.search(text):
        s += 4.0; tags.append("money_number")
    for k, (w, rx) in KW.items():
        hits = len(rx.findall(text))
        if hits:
            s += w * min(hits, 3); tags.append(k)
    s += 0.5 * min(text.count("!"), 3)
    return s, tags

WEAK_START = re.compile(r"^(he|she|it|they|them|that|this|those|and|but|so|then|which|because|or|also|like|um|uh|yeah|now)\b", re.I)
STRONG_START = re.compile(r"^(i|my|you|your|nobody|everybody|if you|the (biggest|first|next|one)|stop|never|this is|here's)\b", re.I)

WEAK_END = {"and", "but", "so", "because", "the", "a", "an", "of", "to", "that", "which", "or", "my", "your",
            "is", "was", "does", "like", "with", "for", "in", "on", "at", "if", "when", "then", "all", "they", "i"}

def hook_quality(text):
    t = text.strip().strip('"\'')
    if WEAK_START.match(t):
        return -4.0   # fängt mitten in der Geschichte an, braucht Kontext
    if STRONG_START.match(t):
        return 2.0
    return 0.0

def find_moments(words, loud, min_len=15, max_len=55, top=5):
    sents = sentences(words)
    if not sents:
        return []
    cands = []
    for i, first in enumerate(sents):
        j, chunk = i, []
        while j < len(sents) and sents[j]["end"] - first["start"] <= max_len:
            chunk.append(sents[j]); j += 1
            dur = chunk[-1]["end"] - first["start"]
            if dur < min_len:
                continue
            text = " ".join(c["text"] for c in chunk)
            body, tags = score_text(text)
            hook, htags = score_text(first["text"] + " " + (chunk[1]["text"] if len(chunk) > 1 else ""))
            a, b = int(first["start"]), int(chunk[-1]["end"]) + 1
            seg = loud[a:b] if loud else []
            peak = _z(loud, max(seg)) if seg else 0.0
            speech = sum(w["end"] - w["start"] for c in chunk for w in c["words"]) / dur
            # Hook zählt doppelt (die ersten 1-2 Sekunden entscheiden), Text wird auf Länge normiert
            s = 2.0 * hook + body / (dur / 30) + 1.5 * max(peak, 0) + 3.0 * speech
            s += 2.0 * hook_quality(first["text"])
            last = chunk[-1]["text"].rstrip()
            last_word = re.sub(r"[^a-z']", "", chunk[-1]["words"][-1]["text"].lower())
            nxt = sents[j] if j < len(sents) else None
            pause_after = (nxt["start"] - chunk[-1]["end"]) if nxt else 0
            if last_word in WEAK_END:
                s -= 6.0      # endet mitten im Gedanken ("... and", "... but")
            if last[-1:] in ".?!" or pause_after > 0.6:
                s += 3.0      # endet sauber
            if nxt and WEAK_START.match(nxt["text"]) and last[-1:] not in ".?!":
                s -= 2.0      # der Gedanke geht im nächsten Satz noch weiter
            elif j == len(sents):
                s -= 6.0      # endet abrupt am Videoende
            if dur > 45:
                s *= 0.9  # kürzer = höhere Abschlussrate
            prev_end = sents[i - 1]["end"] if i > 0 else 0
            nxt_start = sents[j]["start"] if j < len(sents) else chunk[-1]["end"] + 1
            cands.append({"start": max(first["start"] - 0.15, prev_end + 0.02, 0),
                          "end": min(chunk[-1]["end"] + 0.3, nxt_start - 0.02),
                          "score": round(s, 2), "hook": first["text"],
                          "tags": sorted(set(tags + htags + (["loud_peak"] if peak > 1.5 else []))),
                          "words": [w for c in chunk for w in c["words"]]})
    cands.sort(key=lambda c: -c["score"])
    picked = []
    for c in cands:  # keine Überlappungen
        if all(c["end"] <= p["start"] or c["start"] >= p["end"] for p in picked):
            picked.append(c)
        if len(picked) == top:
            break
    return picked
