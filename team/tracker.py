"""Tracker: folgt der Person im Bild (Ultralytics YOLO), damit der 9:16-Ausschnitt immer auf TJR sitzt."""
import pathlib, subprocess
import numpy as np
from .cutter import ffpath

MODEL_PATH = pathlib.Path(__file__).resolve().parent.parent / "models" / "yolo11n.pt"
_model = None

def _yolo():
    global _model
    if _model is None:
        from ultralytics import YOLO
        _model = YOLO(str(MODEL_PATH) if MODEL_PATH.exists() else "yolo11n.pt")
    return _model

def person_track(video, start, end, step=0.5):
    """Liefert (zeiten, x_mitte 0..1) der wichtigsten Person, abgetastet alle `step` Sekunden."""
    import cv2
    cap = cv2.VideoCapture(str(video))
    ts, xs = [], []
    t = start
    while t < end:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, frame = cap.read()
        if not ok:
            break
        r = _yolo()(frame, verbose=False, classes=[0], conf=0.35)[0]
        if len(r.boxes):
            b = r.boxes.xyxy.cpu().numpy()
            area = (b[:, 2] - b[:, 0]) * (b[:, 3] - b[:, 1])
            k = int(area.argmax())          # größte Person = Streamer / Facecam
            ts.append(t - start); xs.append(((b[k, 0] + b[k, 2]) / 2) / frame.shape[1])
        t += step
    cap.release()
    return ts, xs

def camera_path(ts, xs, n_frames, fps, dead_zone=0.06, speed=0.6):
    """Ruhige virtuelle Kamera: bewegt sich nur, wenn die Person die Mitte deutlich verlässt."""
    if not xs:
        return np.full(n_frames, 0.5)
    target = np.interp(np.arange(n_frames) / fps, ts, xs)
    cam = np.empty(n_frames); c = target[0]
    max_step = speed / fps
    for i, x in enumerate(target):
        d = x - c
        if abs(d) > dead_zone:
            c += np.clip(d * 0.08, -max_step, max_step)
        cam[i] = c
    return cam

def render_tracked(video, start, end, ass_path, out, W=1080, H=1920, fontsdir=None):
    """Schneidet mit mitlaufendem 9:16-Ausschnitt und brennt die Untertitel ein."""
    import cv2
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    sw, sh = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    n = int((end - start) * fps)
    ts, xs = person_track(video, start, end)
    cam = camera_path(ts, xs, n, fps)
    cw = min(sw, int(sh * 9 / 16))
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", f"{fps}", "-i", "-",
           "-ss", f"{start:.2f}", "-to", f"{end:.2f}", "-i", str(video),
           "-filter_complex", f"[0:v]subtitles='{ffpath(ass_path)}'" + (f":fontsdir='{ffpath(fontsdir)}'" if fontsdir else "") + "[v]",
           "-map", "[v]", "-map", "1:a?", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", "30",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
           "-shortest", "-movflags", "+faststart", str(out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    cap.set(cv2.CAP_PROP_POS_MSEC, start * 1000)
    for i in range(n):
        ok, frame = cap.read()
        if not ok:
            break
        x0 = int(np.clip(cam[i] * sw - cw / 2, 0, sw - cw))
        p.stdin.write(cv2.resize(frame[:, x0:x0 + cw], (W, H), interpolation=cv2.INTER_LINEAR).tobytes())
    p.stdin.close(); cap.release()
    if p.wait() != 0:
        raise RuntimeError("ffmpeg (track) fehlgeschlagen")
    return {"found_person": bool(xs), "samples": len(xs)}
