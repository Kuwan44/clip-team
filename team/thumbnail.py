"""Thumbnail-Designer: sucht das beste Standbild des Clips und baut daraus ein auffälliges 9:16-Thumbnail.

  style="2d"  -> schnell (Pillow): Farb-Grading, Vignette, riesiger Text mit Kontur, Schlüsselwort gelb
  style="3d"  -> Blender: derselbe Hintergrund + echter 3D-Text (Extrusion, Bevel, Licht)
"""
import pathlib, subprocess, sys, json
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONT = ROOT / "fonts" / "Anton-Regular.ttf"
W, H = 1080, 1920
YELLOW = (255, 230, 0)
# Wechselnde Akzentfarben/Neigung, damit Thumbnails sich nicht wiederholen (Kampagnenregel)
PALETTE = [(255, 230, 0), (0, 230, 118), (0, 200, 255), (255, 90, 60), (255, 120, 230)]

_pose = None

def _pose_model():
    global _pose
    if _pose is None:
        from ultralytics import YOLO
        p = ROOT / "models" / "yolo11n-pose.pt"
        _pose = YOLO(str(p) if p.exists() else "yolo11n-pose.pt")
    return _pose

def best_frame(video, start, end, n=16):
    """Bestes Standbild: scharf, hell genug, großes Gesicht, beide Augen sichtbar.
    Gibt (bild, x_mitte, kopf_y) zurück (x/y relativ 0..1)."""
    import cv2
    cap = cv2.VideoCapture(str(video))
    best, best_s, best_x, best_head = None, -1, 0.5, 0.3
    try:
        pose = _pose_model()
    except Exception:
        pose = None
    for k in range(n):
        t = start + (end - start) * (k + 0.5) / n
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, f = cap.read()
        if not ok:
            continue
        fh, fw = f.shape[:2]
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        sharp = np.log1p(cv2.Laplacian(g, cv2.CV_64F).var())
        bright = 1.0 - abs(g.mean() - 125) / 125
        face, x, head = 0.0, 0.5, 0.3
        if pose is not None:
            r = pose(f, verbose=False, conf=0.4)[0]
            if r.keypoints is not None and len(r.boxes):
                b = r.boxes.xyxy.cpu().numpy(); a = (b[:, 2] - b[:, 0]) * (b[:, 3] - b[:, 1]); i = int(a.argmax())
                kp = r.keypoints.data.cpu().numpy()[i]          # 0 Nase, 1/2 Augen, 3/4 Ohren
                eyes = min(kp[1, 2], kp[2, 2]); nose = kp[0, 2]
                if nose > 0.5:
                    x, head = kp[0, 0] / fw, kp[0, 1] / fh
                    ear_w = abs(kp[3, 0] - kp[4, 0]) / fw if min(kp[3, 2], kp[4, 2]) > 0.3 else 0.08
                    face = (0.5 + eyes) * (1 + 6 * min(ear_w, 0.25))   # frontal + groß = gut
        s_ = sharp * (0.4 + bright) * (0.3 + face)
        if s_ > best_s:
            best, best_s, best_x, best_head = f, s_, x, head
    cap.release()
    return best, best_x, best_head

def text_zone(head_y):
    """Text dorthin, wo kein Gesicht ist: Kopf oben -> Text unten, sonst oben."""
    return "bottom" if head_y < 0.55 else "top"

def background(frame_bgr, x_center, zone="top"):
    """9:16-Ausschnitt um die Person, Farb-Grading, Vignette, dunkler Verlauf oben für den Text."""
    from PIL import Image, ImageEnhance, ImageFilter
    img = Image.fromarray(frame_bgr[:, :, ::-1])
    sw, sh = img.size
    cw = min(sw, int(sh * 9 / 16))
    x0 = int(np.clip(x_center * sw - cw / 2, 0, sw - cw))
    img = img.crop((x0, 0, x0 + cw, sh)).resize((W, H), Image.LANCZOS)
    img = ImageEnhance.Contrast(img).enhance(1.18)
    img = ImageEnhance.Color(img).enhance(1.3)
    img = img.filter(ImageFilter.UnsharpMask(radius=3, percent=90, threshold=2))
    a = np.asarray(img).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    vig = 1 - 0.55 * (((xx - W / 2) / (W / 1.2)) ** 2 + ((yy - H / 2) / (H / 1.3)) ** 2)
    dist = (780 - yy) if zone == "top" else (yy - (H - 780))
    top = np.clip(1 - np.clip(dist / 780, 0, 1) * 0.7, 0, 1)   # Textbereich abdunkeln
    a *= np.clip(vig, 0.25, 1)[..., None] * top[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def _highlights(text, highlight):
    words = {w.upper().strip(".,!?") for w in text.split()}
    hl = {h.upper().strip(".,!?") for h in highlight.split()} & words
    if not hl:
        hl = {w for w in words if any(c.isdigit() for c in w) or "$" in w}
    return hl

def _lines(text, max_chars=11):
    ws, lines, cur = text.upper().split(), [], ""
    for w in ws:
        if cur and len(cur) + 1 + len(w) > max_chars:
            lines.append(cur); cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur: lines.append(cur)
    return lines[:3]

def draw_text_2d(img, text, highlight="", zone="top", variant=0):
    accent = PALETTE[variant % len(PALETTE)]
    tilt = [3, -3, 2, -2, 0][variant % 5]
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    hl = _highlights(text, highlight)
    lines = _lines(text)
    longest = max(len(l) for l in lines)
    size = 230 if longest <= 8 else min(190, int(1900 / longest))
    font = ImageFont.truetype(str(FONT), size)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    block = int(size * 1.02) * len(lines)
    y = 150 if zone == "top" else H - block - 230
    for i, line in enumerate(lines):
        words = line.split()
        widths = [d.textlength(w + " ", font=font) for w in words]
        x = (W - (sum(widths) - d.textlength(" ", font=font))) / 2
        for w, wd in zip(words, widths):
            col = accent if (w.strip(".,!?") in hl or (not hl and i == len(lines) - 1)) else (255, 255, 255)
            d.text((x, y), w, font=font, fill=col, stroke_width=14, stroke_fill=(0, 0, 0))
            x += wd
        y += int(size * 1.02)
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 200), (0, 0), layer.split()[3])
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    cy = y - block / 2
    layer = layer.rotate(tilt, resample=Image.BICUBIC, center=(W / 2, cy))
    shadow = shadow.rotate(tilt, resample=Image.BICUBIC, center=(W / 2, cy))
    out = img.convert("RGBA")
    out.alpha_composite(shadow, (12, 18)); out.alpha_composite(layer)
    return out.convert("RGB")

BLENDER_SCRIPT = r'''
import bpy, json, sys, math
cfg = json.loads(sys.argv[sys.argv.index("--") + 1])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.samples = cfg["samples"]; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 92
sc.view_settings.view_transform = "Standard"
# Kamera (orthografisch, 9:16)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam)
cam.data.type = "ORTHO"; cam.data.ortho_scale = 19.2; cam.location = (0, 0, 20); sc.camera = cam
# Hintergrundbild als leuchtende Fläche
img = bpy.data.images.load(cfg["bg"])
bpy.ops.mesh.primitive_plane_add(size=1); bg = bpy.context.object; bg.scale = (10.8, 19.2, 1)
m = bpy.data.materials.new("bg"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img
em = nt.nodes.new("ShaderNodeEmission"); out = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(tex.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0]); bg.data.materials.append(m)
font = bpy.data.fonts.load(cfg["font"])
def mat(name, rgb, emit):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*rgb, 1); p.inputs["Roughness"].default_value = 0.25
    p.inputs["Metallic"].default_value = 0.3
    p.inputs["Emission Color"].default_value = (*rgb, 1); p.inputs["Emission Strength"].default_value = emit
    return m
white, yellow = mat("w", (1, 1, 1), 0.6), mat("y", tuple(cfg["accent"]), 0.7)
black = mat("k", (0.0, 0.0, 0.0), 0.0)
side = mat("s", (0.12, 0.09, 0.02), 0.0)
rot = (math.radians(8), math.radians(cfg["tilt_y"]), math.radians(cfg["tilt"]))
size = cfg["size"]
n = len(cfg["lines"])
step = size * 0.86
y = 7.4 - size * 0.45 if cfg["zone"] == "top" else -8.7 + step * (n - 1) + size * 0.3
for line in cfg["lines"]:
    # schwarze Kontur dahinter
    cu = bpy.data.curves.new("o", "FONT"); cu.body = line["text"]; cu.font = font
    cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.space_character = 1.08
    cu.offset = 0.09; cu.extrude = 0.02
    ob = bpy.data.objects.new("o", cu); sc.collection.objects.link(ob)
    ob.location = (0, y, 0.3); ob.rotation_euler = rot
    ob.data.materials.append(black)
    # 3D-Text: Vorderseite weiß/gelb, Seiten dunkel
    cu = bpy.data.curves.new("t", "FONT"); cu.body = line["text"]; cu.font = font
    cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.space_character = 1.08
    cu.extrude = 0.32; cu.bevel_depth = 0.03
    for m_ in (white, yellow, side): cu.materials.append(m_)
    pos = 0
    for w in line["text"].split(" "):
        if w.strip(".,!?") in line["hl"]:
            for k in range(pos, pos + len(w)): cu.body_format[k].material_index = 1
        pos += len(w) + 1
    ob = bpy.data.objects.new("t", cu); sc.collection.objects.link(ob)
    ob.location = (0, y, 0.8); ob.rotation_euler = rot
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.convert(target="MESH"); ob = bpy.context.object
    for poly in ob.data.polygons:
        if poly.normal.z < 0.6: poly.material_index = 2
    ob.select_set(False)
    y -= step
# Licht
for loc, e in [((-6, 4, 12), 2500), ((7, 9, 8), 1200)]:
    l = bpy.data.objects.new("l", bpy.data.lights.new("l", "AREA")); l.data.energy = e; l.data.size = 6
    l.location = loc; sc.collection.objects.link(l)
    l.rotation_euler = (0, 0, 0)
sc.render.filepath = cfg["out"]
bpy.ops.render.render(write_still=True)
'''

def render_3d(bg_path, text, highlight, out_path, samples=24, zone="top", variant=0):
    hl = _highlights(text, highlight)
    lines = _lines(text)
    longest = max(len(l) for l in lines)
    cfg = {"bg": str(bg_path), "font": str(FONT), "out": str(out_path), "samples": samples,
           "accent": [c / 255 for c in PALETTE[variant % len(PALETTE)]],
           "tilt": [3, -3, 2, -2, 0][variant % 5], "tilt_y": [-10, 10, -8, 8, -6][variant % 5],
           "size": 3.6 if longest <= 8 else min(3.0, 28.0 / longest), "zone": zone,
           "lines": [{"text": l, "hl": sorted({w.strip(".,!?") for w in l.split()} & hl)
                                if hl else (l.split() if i == len(lines) - 1 else [])}
                     for i, l in enumerate(lines)]}
    script = pathlib.Path(out_path).with_suffix(".blender.py")
    script.write_text(BLENDER_SCRIPT, encoding="utf-8")
    code = f"import sys,bpy;sys.argv=['x','--',{json.dumps(json.dumps(cfg))}];exec(open({json.dumps(str(script))},encoding='utf-8').read())"
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=900)
    script.unlink(missing_ok=True)
    if r.returncode != 0 or not pathlib.Path(out_path).exists():
        raise RuntimeError(r.stderr[-800:])

def face_zone(top, bottom):
    """Textzone, die den Kopf (oben..unten, 0..1) nicht verdeckt: dort, wo mehr Platz ist."""
    return "top" if top > 1 - bottom else "bottom"

def make(video, start, end, text, out_path, highlight="", style="2d", variant=0):
    # Zuerst: schärfstes frontales Gesicht + GFPGAN-Schärfung; sonst altes Verfahren
    from . import face_restore
    ff = face_restore.make_face_frame(video, start, end)
    if ff is not None:
        frame, x, top, bottom = ff
        zone = face_zone(top, bottom)
    else:
        frame, x, head = best_frame(video, start, end)
        if frame is None:
            return None
        zone = text_zone(head)
    bg = background(frame, x, zone)
    out_path = pathlib.Path(out_path).resolve()   # Blender läuft in anderem Ordner
    if style == "3d":
        try:
            bgp = out_path.with_name(out_path.stem + "_bg.png"); bg.save(bgp)
            render_3d(bgp, text, highlight, out_path, zone=zone, variant=variant)
            bgp.unlink(missing_ok=True)
            return out_path
        except Exception as e:
            print(f"   Thumbnail 3D fehlgeschlagen ({str(e)[-200:]}), nehme 2D")
    draw_text_2d(bg, text, highlight, zone, variant).save(out_path, quality=92)
    return out_path
