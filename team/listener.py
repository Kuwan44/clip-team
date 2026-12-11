"""Listener: Transkript mit Wort-Zeitstempeln (faster-whisper) + Lautstärke pro Sekunde (ffmpeg)."""
import json, re, subprocess, pathlib

# Fachbegriffe, damit das Mitschreiben sie richtig erkennt
VOCAB = ("TJR, day trading, futures, NQ, ES, Nasdaq, S&P, funded account, prop firm, payout, "
         "liquidity, fair value gap, FVG, order block, ICT, stop loss, take profit, T-break.")

def transcribe(video: pathlib.Path, cache: pathlib.Path, model_size="small", language=None) -> list[dict]:
    if cache.exists():
        return json.loads(cache.read_text(encoding="utf-8"))
    from faster_whisper import WhisperModel
    model = WhisperModel(model_size, device="auto", compute_type="auto")
    segments, _ = model.transcribe(str(video), word_timestamps=True, vad_filter=True, language=language,
                                      initial_prompt=VOCAB)
    words = []
    for seg in segments:
        for w in seg.words or []:
            words.append({"start": round(w.start, 2), "end": round(w.end, 2), "text": w.word.strip()})
        print(f"  … {seg.end/60:5.1f} min transkribiert", end="\r")
    cache.write_text(json.dumps(words), encoding="utf-8")
    return words

def loudness(video: pathlib.Path) -> list[float]:
    """Momentane Lautheit (LUFS) pro Sekunde."""
    res = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-vn",
                          "-af", "ebur128=framelog=verbose", "-f", "null", "-"],
                         capture_output=True, text=True)
    per_sec: dict[int, list[float]] = {}
    for m in re.finditer(r"t:\s*([\d.]+)\s+TARGET.*?M:\s*(-?[\d.]+|-inf)", res.stderr):
        t, v = float(m.group(1)), m.group(2)
        per_sec.setdefault(int(t), []).append(-70.0 if v == "-inf" else float(v))
    n = max(per_sec) + 1 if per_sec else 0
    return [max(per_sec.get(i, [-70.0])) for i in range(n)]
