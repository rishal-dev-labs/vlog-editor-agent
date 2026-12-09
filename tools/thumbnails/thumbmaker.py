"""Thumbnail maker for vlog episodes (YouTube 1280x720), fully local and free.
Usage:  <tools venv python> thumbnails/thumbmaker.py job.json
Job JSON (one job or a list): {
 "out": "<EPISODE_DIR>/assets/thumbnail/Thumb_A.jpg",
 "background": "<EPISODE_DIR>/assets/thumbnail/bg.jpg", "bg_crop_y": 0.0,
 "font": "optional path to a bold variable font (default tools/fonts/Montserrat.ttf)",
 "people": [ {"image": "<frame.jpg>"  (or "video": "<raw clip.mp4>", "time": 31.8)  (or "cutout": "<RGBA png from comfy_person.py>"),
              "flip": false, "face_width": 250, "face_x": 250, "face_y": 300,
              "side": "left"|"right", "top": "fade"|"bleed", "face_light": 1.5} ],
 "text": {"lines": ["WE COULDN'T","BREATHE!"], "colors": ["white","yellow"],
          "x": 520, "y": 26, "max_width": 600}
}
Rules built in: relit faces, hair-keeping cut-out, soft warm edge light (no sticker outline),
straight frame edges pushed off-canvas, sharp vivid background, text with drop shadow.
Also writes <out>_phone.jpg (168x94 shrink test)."""
import json, sys, os, shutil, subprocess, tempfile
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter, ImageOps
from rembg import remove, new_session
HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1280, 720
YU = os.path.join(HERE, "yunet.onnx")
FONT = os.path.join(os.path.dirname(HERE), "fonts", "Montserrat.ttf")
FF = shutil.which("ffmpeg") or "ffmpeg"
COL = {"white": (255, 255, 255), "yellow": (255, 212, 0), "black": (0, 0, 0)}
_sess = None
def sess():
    global _sess
    if _sess is None: _sess = new_session("u2net_human_seg")
    return _sess
def font(sz):
    f = ImageFont.truetype(FONT, sz)
    try: f.set_variation_by_name("Black")
    except Exception: pass   # static font: use as is
    return f
def load_frame(p):
    if "image" in p: return Image.open(p["image"]).convert("RGB")
    tmp = os.path.join(tempfile.gettempdir(), "tm_frame.png")
    subprocess.run([FF, "-nostdin", "-v", "error", "-y", "-ss", str(p["time"]), "-i", p["video"], "-frames:v", "1", tmp],
                   stdin=subprocess.DEVNULL, creationflags=0x08000000 if os.name == "nt" else 0, check=True)
    return Image.open(tmp).convert("RGB")
def face_box(rgb):
    im = cv2.cvtColor(np.array(rgb), cv2.COLOR_RGB2BGR); h, w = im.shape[:2]; s = 900 / max(w, h)
    im2 = cv2.resize(im, (int(w * s), int(h * s)))
    d = cv2.FaceDetectorYN.create(YU, "", (im2.shape[1], im2.shape[0]), 0.5); _, f = d.detect(im2)
    if f is None: raise SystemExit("No face found in a person frame - pick another frame.")
    f = max(f, key=lambda r: r[2] * r[3]); return [v / s for v in f[:4]]
def relight(rgb, box, gain=1.5, warm=1.06):
    a = np.asarray(rgb).astype(np.float32) / 255
    a = np.power(a, 0.78); m = a.mean(); a = (a - m) * 1.12 + m
    x, y, w, h = box; yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
    e = ((xx - (x + w / 2)) / (w * 0.95)) ** 2 + ((yy - (y + h * 0.45)) / (h * 1.05)) ** 2
    a = a * (1 + (gain - 1) * np.clip(1 - e, 0, 1)[..., None] ** 0.8)
    a[..., 0] *= warm; a[..., 2] /= warm
    out = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    return ImageEnhance.Color(out).enhance(1.12).filter(ImageFilter.UnsharpMask(radius=2.2, percent=90, threshold=2))
def person(p):
    if "cutout" in p:   # pre-relit RGBA from comfy_person.py
        P = Image.open(p["cutout"]).convert("RGBA")
        if p.get("flip"): P = ImageOps.mirror(P)
        rgb = Image.new("RGB", P.size, (127, 127, 127)); rgb.paste(P, (0, 0), P)
        al = P.split()[3]; box = face_box(rgb); bb = al.getbbox(); a = np.array(al) > 40
        g = p.get("face_light", 1.0)
        if g != 1.0: P = Image.merge("RGBA", (*relight(P.convert("RGB"), box, g, 1.06).split(), al))
        info = dict(face=[box[0] - bb[0], box[1] - bb[1], box[2], box[3]], top=bool(a[0].any()),
                    l=(np.where(a[:, 0])[0].min() - bb[1]) if a[:, 0].any() else None,
                    r=(np.where(a[:, -1])[0].min() - bb[1]) if a[:, -1].any() else None)
        return P.crop(bb), info
    rgb = load_frame(p)
    sc = 1536 / max(rgb.size); rgb = rgb.resize((int(rgb.width * sc), int(rgb.height * sc)), Image.LANCZOS)
    if p.get("flip"): rgb = ImageOps.mirror(rgb)
    al = remove(rgb, session=sess(), alpha_matting=True, alpha_matting_foreground_threshold=240,
                alpha_matting_background_threshold=15, alpha_matting_erode_size=12).split()[3]
    box = face_box(rgb); lit = relight(rgb, box, p.get("face_light", 1.5))
    P = Image.merge("RGBA", (*lit.split(), al)); bb = al.getbbox(); a = np.array(al) > 40
    info = dict(face=[box[0] - bb[0], box[1] - bb[1], box[2], box[3]], top=bool(a[0].any()),
                l=(np.where(a[:, 0])[0].min() - bb[1]) if a[:, 0].any() else None,
                r=(np.where(a[:, -1])[0].min() - bb[1]) if a[:, -1].any() else None)
    return P.crop(bb), info
def background(path, crop_y):
    im = Image.open(path).convert("RGB"); r = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS); oy = int((im.height - H) * crop_y)
    im = im.crop((0, oy, W, oy + H)); im = ImageOps.autocontrast(im, cutoff=0.7)
    im = ImageEnhance.Contrast(im).enhance(1.15); im = ImageEnhance.Color(im).enhance(1.35)
    c = im.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=3)).convert("RGBA")
    y, x = np.ogrid[:H, :W]; d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    v = Image.new("RGBA", (W, H)); v.putalpha(Image.fromarray((np.clip((d - 0.6) / 0.7, 0, 1) * 150).astype(np.uint8)))
    c.alpha_composite(v); return c
def place(c, P, I, p):
    k = p["face_width"] / I["face"][2]; r = P.resize((int(P.width * k), int(P.height * k)), Image.LANCZOS)
    x = int(p["face_x"] - (I["face"][0] + I["face"][2] / 2) * k); y = int(p["face_y"] - (I["face"][1] + I["face"][3] / 2) * k)
    side = p.get("side", "left")
    if side == "right" and I["r"] is not None and x + r.width < W: x = W - r.width + 6
    if side == "left" and I["l"] is not None and x > 0: x = -6
    crit = I["r"] if side == "left" else I["l"]
    if crit is not None and y + crit * k < H: y = int(H - crit * k)
    if y + r.height < H: y = H - r.height
    if I["top"] and y > 0:
        if p.get("top", "fade") == "bleed": y = -4
        else:
            a0 = np.array(r.split()[3]).astype(np.float32); a0[:40] *= np.linspace(0, 1, 40)[:, None]
            r.putalpha(Image.fromarray(a0.astype(np.uint8)))
    al = r.split()[3]; glow = Image.new("RGBA", r.size, (255, 200, 140, 0))
    glow.putalpha(al.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.55)))
    c.alpha_composite(glow, (x, y)); c.alpha_composite(r, (x, y))
def text(c, t):
    lines = t["lines"]; cols = [COL.get(k, COL["white"]) for k in t.get("colors", ["white"] * len(lines))]
    x, y, mw = t.get("x", 50), t.get("y", 30), t.get("max_width", 560); sz = 150
    while max(font(sz).getbbox(l)[2] for l in lines) > mw: sz -= 4
    sh = Image.new("RGBA", (W, H)); sd = ImageDraw.Draw(sh); yy = y; pos = []
    for l in lines:
        wl = font(sz).getbbox(l)[2]; xx = x if t.get("align", "left") == "left" else x + mw - wl
        pos.append((xx, yy, l)); sd.text((xx + 6, yy + 8), l, font=font(sz), fill=(0, 0, 0, 200)); yy += int(sz * 1.02)
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8))); d = ImageDraw.Draw(c)
    for (xx, yy, l), col in zip(pos, cols):
        d.text((xx, yy), l, font=font(sz), fill=col, stroke_width=max(5, sz // 18), stroke_fill=(10, 10, 10))
def make(job):
    global FONT
    FONT = job.get("font", FONT)
    c = background(job["background"], job.get("bg_crop_y", 0.0))
    for p in job.get("people", []):
        P, I = person(p); place(c, P, I, p)
    if job.get("text"): text(c, job["text"])
    out = job["out"]; img = c.convert("RGB"); img.save(out, quality=94)
    img.resize((168, 94), Image.LANCZOS).save(os.path.splitext(out)[0] + "_phone.jpg", quality=90)
    print("saved", out)
if __name__ == "__main__":
    jobs = json.load(open(sys.argv[1], encoding="utf-8"))
    for j in (jobs if isinstance(jobs, list) else [jobs]): make(j)
