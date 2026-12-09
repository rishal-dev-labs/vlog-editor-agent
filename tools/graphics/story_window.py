"""Story window: a framed vertical 9:16 window (with a small tag pill) for a talking clip over full-screen scenic b-roll.

  <tools venv python> graphics/story_window.py --out <EPISODE_DIR>/assets/window [--tag STORYTIME] [--no-tag]

Writes: frame_vertical_window.png (+ _matte.png), a 0.5 s pop-in pair (.mov, ProRes 4444) and geometry.json with
the exact Resolve placement for a 1080x1920 clip on a 3840x2160 timeline.
"""
import argparse, json
from common import *

TAG = 'STORYTIME'
OW, OH = 990, 1760            # exact 9:16 opening
BR = 14                       # border
R_IN, R_OUT = 34, 34 + BR
CX, CY = 3150, 1080
CREAM = (248, 244, 236)
M = 160                       # pad for shadow
FW, FH = OW + 2 * BR, OH + 2 * BR


def build(tag=True):
    c = Image.new('RGBA', (FW + 2 * M, FH + 2 * M), (0, 0, 0, 0))
    outer = Image.new('L', c.size, 0)
    ImageDraw.Draw(outer).rounded_rectangle((M, M, M + FW - 1, M + FH - 1), R_OUT, fill=255)
    inner = Image.new('L', c.size, 0)
    ImageDraw.Draw(inner).rounded_rectangle((M + BR, M + BR, M + BR + OW - 1, M + BR + OH - 1), R_IN, fill=255)
    # supersampled-ish edges
    outer = outer.filter(ImageFilter.GaussianBlur(0.7)); inner = inner.filter(ImageFilter.GaussianBlur(0.7))
    sh = shadow(outer, 50, 0.6, (0, 26), 2)
    sa = np.array(sh.getchannel('A')).astype(np.float32) * (1 - np.array(inner) / 255.0)
    sh.putalpha(Image.fromarray(sa.astype(np.uint8)))
    c.alpha_composite(sh)
    ring = np.clip(np.array(outer).astype(np.int16) - np.array(inner).astype(np.int16), 0, 255).astype(np.uint8)
    c.alpha_composite(fill_mask(Image.fromarray(ring), vgrad(c.size, (255, 252, 246), (236, 230, 220), M, M + FH)))
    if tag:
        f = font(F_MONO_B, 40)
        txt = TAG
        tw = text_size(f, txt, 10)[0]
        pw, ph = tw + 130, 84
        px, py = M + 60, M - ph // 2 + BR // 2
        pm = Image.new('L', c.size, 0)
        ImageDraw.Draw(pm).rounded_rectangle((px, py, px + pw, py + ph), ph // 2, fill=255)
        c.alpha_composite(shadow(pm, 16, 0.5, (0, 6), 2))
        c.alpha_composite(fill_mask(pm, (16, 16, 20)))
        bm = Image.new('L', c.size, 0)
        ImageDraw.Draw(bm).rounded_rectangle((px, py, px + pw, py + ph), ph // 2, outline=255, width=3)
        c.alpha_composite(fill_mask(bm, CREAM))
        d = ImageDraw.Draw(c)
        d.ellipse((px + 34, py + ph / 2 - 12, px + 58, py + ph / 2 + 12), fill=ORANGE + (255,))
        draw_text(c, (px + 82, py + ph / 2 + 14), txt, f, (255, 255, 255, 255), 10)
    matte = Image.new('L', c.size, 0)
    ImageDraw.Draw(matte).rounded_rectangle((M + BR, M + BR, M + BR + OW - 1, M + BR + OH - 1), R_IN, fill=255)
    return c, matte


def full(el, matte, s=1.0, a=1.0):
    x0 = CX - el.width / 2; y0 = CY - el.height / 2
    if s != 1.0:
        nw, nh = int(el.width * s), int(el.height * s)
        el = el.resize((nw, nh), Image.BICUBIC); matte = matte.resize((nw, nh), Image.BICUBIC)
        x0 = CX - nw / 2; y0 = CY - nh / 2
    c = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    c.alpha_composite(mul_alpha(el, a), (int(x0), int(y0)))
    m = Image.new('L', (W, H), 0); m.paste(matte.point(lambda v: int(v * a)), (int(x0), int(y0)))
    mm = Image.new('RGBA', (W, H), (255, 255, 255, 0)); mm.putalpha(m)
    return c, mm




def main():
    global TAG
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--out', required=True); ap.add_argument('--tag', default='STORYTIME'); ap.add_argument('--no-tag', action='store_true')
    a = ap.parse_args(); TAG = a.tag.upper(); O = os.path.join(a.out, '')
    os.makedirs(O, exist_ok=True)
    el, mt = build(not a.no_tag)
    fr, mm = full(el, mt)
    fr.save(O + 'frame_vertical_window.png'); mm.save(O + 'frame_vertical_window_matte.png')
    json.dump({'canvas': [W, H], 'opening_px': [OW, OH], 'opening_center': [CX, CY],
               'opening_top_left': [CX - OW // 2, CY - OH // 2], 'corner_radius': R_IN,
               'how_to': 'Vertical 1080x1920 clip: zoom 0.9167 (990/1080), Position X=+1230 Y=0 on a 3840x2160 timeline; put it BELOW the frame PNG and use the matte as its alpha (rounded corners). Frame PNG on top; b-roll underneath everything.'},
              open(O + 'geometry.json', 'w'), indent=1)
    p1 = prores4444(O + 'frame_vertical_window_popin.mov'); p2 = prores4444(O + 'frame_vertical_window_popin_matte.mov')
    for i in range(15):
        u = (i + 1) / 15
        f_, m_ = full(el, mt, 0.82 + 0.18 * ease_back(u, 2.0), ease_out(u * 1.8))
        p1.stdin.write(f_.tobytes()); p2.stdin.write(m_.tobytes())
    p1.stdin.close(); p2.stdin.close(); p1.wait(); p2.wait()
    print('saved', O)


if __name__ == '__main__':
    main()
