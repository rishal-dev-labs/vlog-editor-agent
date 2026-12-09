import os, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

"""Shared helpers for the 4K graphics scripts (cards, story window). Fonts live in tools/fonts."""
W, H, FPS = 3840, 2160, 30
FD = os.environ.get('VLOG_FONTS_DIR', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'fonts'))
ORANGE_TOP = (255, 150, 70)
ORANGE_BOT = (240, 88, 22)
ORANGE = (255, 122, 44)
PEACH = (255, 196, 160)


def font(name, size, variation=None):
    try:
        f = ImageFont.truetype(os.path.join(FD, name), size)
    except OSError:
        print(f'font {name} missing in {FD}; run tools/download_assets.py. Using a fallback font.')
        f = ImageFont.load_default(size)
        return f
    if variation:
        try: f.set_variation_by_name(variation)
        except Exception: pass
    return f

F_BLACK = 'ArchivoBlack.ttf'
F_MONO = 'SpaceMono.ttf'
F_MONO_B = 'SpaceMono-Bold.ttf'
F_SANS = 'Inter.ttf'          # variable font: pass variation='SemiBold' etc.


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease_out(t):
    t = clamp(t); return 1 - (1 - t) ** 3

def ease_in(t):
    t = clamp(t); return t ** 3

def ease_io(t):
    t = clamp(t); return t * t * (3 - 2 * t)

def ease_back(t, s=1.70158):
    t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1


def text_size(f, s, tracking=0):
    if tracking == 0:
        b = f.getbbox(s)
        return b[2] - b[0], b[3] - b[1], b
    w = 0
    for ch in s:
        w += f.getlength(ch) + tracking
    w -= tracking
    b = f.getbbox(s)
    return int(w), b[3] - b[1], b


def draw_text(img, xy, s, f, fill, tracking=0, anchor='ls'):
    d = ImageDraw.Draw(img)
    if tracking == 0:
        d.text(xy, s, font=f, fill=fill, anchor=anchor)
        return
    x, y = xy
    tw, _, _ = text_size(f, s, tracking)
    if anchor[0] == 'm':
        x -= tw / 2
    elif anchor[0] == 'r':
        x -= tw
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill, anchor='l' + anchor[1])
        x += f.getlength(ch) + tracking


def text_mask(size, xy, s, f, tracking=0, anchor='ls'):
    m = Image.new('L', size, 0)
    draw_text(m, xy, s, f, 255, tracking, anchor)
    return m


def vgrad(size, top, bot, y0=None, y1=None):
    w, h = size
    y0 = 0 if y0 is None else y0
    y1 = h if y1 is None else y1
    t = np.clip((np.arange(h) - y0) / max(1, (y1 - y0)), 0, 1)[:, None]
    a = np.array(top, float)[None, None, :]
    b = np.array(bot, float)[None, None, :]
    g = a + (b - a) * t[:, :, None]
    g = np.broadcast_to(g, (h, w, 3)).astype(np.uint8)
    return Image.fromarray(g, 'RGB')


def fill_mask(mask, rgb):
    """mask L -> RGBA filled with rgb (tuple or RGB image)."""
    if isinstance(rgb, tuple):
        im = Image.new('RGBA', mask.size, rgb + (0,))
    else:
        im = rgb.convert('RGBA')
    im.putalpha(mask)
    return im


def glow(mask, rgb, radius, strength=1.0, down=4):
    w, h = mask.size
    sm = mask.resize((max(1, w // down), max(1, h // down)), Image.BILINEAR)
    sm = sm.filter(ImageFilter.GaussianBlur(radius / down))
    sm = sm.resize((w, h), Image.BILINEAR)
    if strength != 1.0:
        sm = sm.point(lambda v: min(255, int(v * strength)))
    return fill_mask(sm, rgb)


def mul_alpha(im, a):
    if a >= 0.999:
        return im
    im = im.copy()
    al = im.getchannel('A').point(lambda v: int(v * max(0.0, a)))
    im.putalpha(al)
    return im


def shadow(mask, radius=18, opacity=0.55, offset=(0, 10), down=4):
    w, h = mask.size
    m = Image.new('L', (w, h), 0)
    m.paste(mask, offset)
    return glow(m, (0, 0, 0), radius, opacity, down)


class Writer:
    """Pipe RGBA frames into ffmpeg; codec 'ffv1' (alpha, lossless) or 'x264' (opaque)."""
    def __init__(self, path, codec='ffv1', w=W, h=H):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.w, self.h = w, h
        base = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-']
        if codec == 'ffv1':
            enc = ['-c:v', 'ffv1', '-level', '3', '-slices', '16', '-pix_fmt', 'bgra', path]
        elif codec == 'x264':
            enc = ['-c:v', 'libx264', '-preset', 'slow', '-crf', '12', '-pix_fmt', 'yuv444p', '-profile:v', 'high444', '-tune', 'film', path]
        self.p = subprocess.Popen(base + enc, stdin=subprocess.PIPE)

    def write(self, im):
        if im.mode != 'RGBA':
            im = im.convert('RGBA')
        assert im.size == (self.w, self.h)
        self.p.stdin.write(im.tobytes())

    def close(self):
        self.p.stdin.close(); self.p.wait()


def prores4444(path, w=W, h=H, fps=FPS):
    """ffmpeg pipe that writes RGBA frames as ProRes 4444 with alpha (Resolve-friendly)."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    return subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{w}x{h}',
                             '-r', str(fps), '-i', '-', '-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le',
                             '-vendor', 'apl0', path], stdin=subprocess.PIPE,
                            creationflags=0x08000000 if os.name == 'nt' else 0)
