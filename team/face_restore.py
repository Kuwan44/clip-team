"""Gesicht fürs Thumbnail: schärfstes, möglichst frontales Gesicht im Clip finden und mit GFPGAN (ONNX) schärfen.

Das Gesicht bleibt das echte aus dem Video; GFPGAN stellt nur Details wieder her (kein KI-generiertes Gesicht).
Modelle (einmalig ~340 MB) liegen in models/ und werden bei Bedarf geladen:
  - YuNet (OpenCV) für Gesicht + 5 Landmarken
  - SFace (OpenCV) erkennt, welches Gesicht die Hauptperson ist (die im Clip am häufigsten zu sehen ist)
  - GFPGAN 1.4 (ONNX) für die Gesichtsschärfung
Fehlt etwas oder schlägt es fehl, gibt make_face_frame None zurück und thumbnail.py nimmt das alte Verfahren.
"""
import pathlib, urllib.request
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODELS = ROOT / "models"
URLS = {
    "yunet.onnx": "https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx",
    "gfpgan_1.4.onnx": "https://github.com/facefusion/facefusion-assets/releases/download/models-3.0.0/gfpgan_1.4.onnx",
    "sface.onnx": "https://github.com/opencv/opencv_zoo/raw/main/models/face_recognition_sface/face_recognition_sface_2021dec.onnx",
}
# FFHQ-Vorlage (5 Punkte) für 512x512: Auge links, Auge rechts, Nase, Mund links, Mund rechts (Bildkoordinaten)
TEMPLATE = np.array([[0.37691676, 0.46864664], [0.62285697, 0.46912813], [0.50123859, 0.61331904],
                     [0.39308822, 0.72541100], [0.61150205, 0.72490465]], np.float32) * 512

_det = None
_rec = None
_gfp = None


def _model(name):
    p = MODELS / name
    if not p.exists():
        MODELS.mkdir(exist_ok=True)
        tmp = p.with_suffix(".part")
        urllib.request.urlretrieve(URLS[name], tmp)
        tmp.rename(p)
    return p


def _detector(w, h):
    global _det
    import cv2
    if _det is None:
        _det = cv2.FaceDetectorYN.create(str(_model("yunet.onnx")), "", (w, h), 0.7, 0.3, 50)
    _det.setInputSize((w, h))
    return _det


def _gfpgan():
    global _gfp
    if _gfp is None:
        import onnxruntime as ort
        _gfp = ort.InferenceSession(str(_model("gfpgan_1.4.onnx")), providers=["CPUExecutionProvider"])
    return _gfp


def _score_face(frame, f):
    """Schärfe (Laplace-Varianz im Gesicht) x Frontalität x Größe."""
    import cv2
    x, y, w, h = [int(v) for v in f[:4]]
    if w < 60 or h < 60:
        return 0.0
    crop = frame[max(y, 0):y + h, max(x, 0):x + w]
    if crop.size == 0:
        return 0.0
    g = cv2.cvtColor(cv2.resize(crop, (256, 256), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    sharp = cv2.Laplacian(g, cv2.CV_64F).var()
    le, re, nose = f[4:6], f[6:8], f[8:10]
    eye_d = max(np.linalg.norm(re - le), 1.0)
    off = abs(nose[0] - (le[0] + re[0]) / 2) / eye_d          # 0 = frontal
    tilt = abs(re[1] - le[1]) / eye_d
    # Kopfdrehung: Nase mittig in der Gesichtsbox, Augen gleich weit vom Rand (Halbprofil fällt raus)
    l_, r_ = (le[0] - x) / w, (x + w - re[0]) / w
    sym = max(0.0, min(l_, r_)) / max(l_, r_, 1e-3)
    nose_c = max(0.0, 1 - 8 * max(0.0, abs((nose[0] - x) / w - 0.5) - 0.05))
    yaw = sym * nose_c
    mouth = (f[10:12] + f[12:14]) / 2
    eye_y = (le[1] + re[1]) / 2
    pitch = (nose[1] - eye_y) / max(mouth[1] - eye_y, 1.0)  # ~0.5 frontal, größer = Kopf gesenkt/gehoben
    look = max(0.0, 1 - 2.5 * max(0.0, abs(pitch - 0.52) - 0.08))
    frontal = max(0.0, 1 - 1.6 * off) * max(0.0, 1 - 1.5 * tilt) * yaw ** 2 * look
    size = min(w / frame.shape[1], 0.35) / 0.35
    # Platz für den Text: über oder unter dem Kopf müssen ~1/3 der Höhe frei sein
    H = frame.shape[0]
    room = max((y - 0.35 * h) / H, 1 - (y + 1.15 * h) / H)
    space = 1.0 if room >= 0.34 else max(0.05, room / 0.34) ** 2
    # Ganzes Bild darf nicht verwackelt sein (Kameraschwenk/Bewegungsunschärfe)
    gs = cv2.Laplacian(cv2.cvtColor(cv2.resize(frame, (960, 540)), cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()
    whole = min(1.0, gs / 80) ** 0.7
    return np.log1p(sharp) * (0.05 + frontal) ** 1.5 * (0.4 + size) * space * whole * float(f[14])


def _recognizer():
    global _rec
    import cv2
    if _rec is None:
        _rec = cv2.FaceRecognizerSF.create(str(_model("sface.onnx")), "")
    return _rec


def best_face_frame(video, start, end, n=48):
    """Durchsucht n Frames des Clips; nimmt nur Gesichter der Hauptperson (häufigstes Gesicht im Clip)
    und gibt (frame, face) des besten zurück oder (None, None)."""
    import cv2
    cap = cv2.VideoCapture(str(video))
    rec = _recognizer()
    cands = []                                     # (zeit, face, embedding, score)
    for k in range(n):
        t = start + (end - start) * (k + 0.5) / n
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, fr = cap.read()
        if not ok:
            continue
        h, w = fr.shape[:2]
        _, faces = _detector(w, h).detect(fr)
        if faces is None:
            continue
        for f in faces:
            if f[2] < 50:
                continue
            emb = rec.feature(rec.alignCrop(fr, f)).flatten()
            cands.append((t, f, emb / (np.linalg.norm(emb) + 1e-9), _score_face(fr, f)))
    if not cands:
        cap.release()
        return None, None
    E = np.stack([c[2] for c in cands])
    sim = E @ E.T
    votes = (sim > 0.36).sum(1)                    # wie oft kommt diese Person im Clip vor
    ref = E[sim[int(votes.argmax())] > 0.36].mean(0)
    main = [c for c, e in zip(cands, E) if e @ ref / (np.linalg.norm(ref) + 1e-9) > 0.36]
    t, f, _, _ = max(main, key=lambda c: c[3])
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
    ok, fr = cap.read()
    cap.release()
    return (fr, f) if ok else (None, None)


def restore(frame, face):
    """Gesicht ausrichten, mit GFPGAN schärfen und weich zurück ins Bild setzen."""
    import cv2
    pts = face[4:14].reshape(5, 2).astype(np.float32)
    M, _ = cv2.estimateAffinePartial2D(pts, TEMPLATE, method=cv2.LMEDS)
    crop = cv2.warpAffine(frame, M, (512, 512), borderMode=cv2.BORDER_REPLICATE, flags=cv2.INTER_CUBIC)
    x = (crop[:, :, ::-1].astype(np.float32) / 255.0 - 0.5) / 0.5
    out = _gfpgan().run(None, {"input": x.transpose(2, 0, 1)[None]})[0][0]
    out = ((np.clip(out, -1, 1) + 1) / 2 * 255).transpose(1, 2, 0)[:, :, ::-1]
    out = np.clip(out, 0, 255).astype(np.uint8)
    # 75 % GFPGAN, 25 % Original: natürlicher, bleibt klar die echte Person
    out = cv2.addWeighted(out, 0.75, crop, 0.25, 0)
    mask = np.zeros((512, 512), np.float32)
    cv2.rectangle(mask, (40, 40), (472, 472), 1.0, -1)
    mask = cv2.GaussianBlur(mask, (0, 0), 22)
    Minv = cv2.invertAffineTransform(M)
    h, w = frame.shape[:2]
    back = cv2.warpAffine(out, Minv, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    m = cv2.warpAffine(mask, Minv, (w, h))[..., None]
    return (back * m + frame * (1 - m)).astype(np.uint8)


def make_face_frame(video, start, end):
    """(frame, x_mitte, kopf_oben, kopf_unten) mit geschärftem Gesicht, oder None wenn kein Gesicht gefunden."""
    try:
        frame, face = best_face_frame(video, start, end)
        if frame is None:
            return None
        # GFPGAN-Schärfung aus: wirkt plastisch (Kuwan, 14.12.2026). Nur noch das schärfste echte Bild.
        # frame = restore(frame, face)
        h, w = frame.shape[:2]
        x, y, fw, fh = face[:4]
        # Kopfbereich großzügig (Stirn/Haare/Kinn) für die Text-Platzierung
        return frame, float((x + fw / 2) / w), float((y - 0.35 * fh) / h), float((y + 1.15 * fh) / h)
    except Exception as e:  # Fallback auf altes Verfahren
        print(f"[face_restore] übersprungen: {e}")
        return None
