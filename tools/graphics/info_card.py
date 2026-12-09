"""Info card / fun-fact callout as a 4K ProRes 4444 alpha clip with a pop-in and fade-out.

House style: a small accent-colour caps label on one line, the sentence on the next. Never a "/" in either.
  <tools venv python> graphics/info_card.py --label "AREA OF NOTHING" --text "No houses. No trees. Just the road." \
      --out card.mov [--seconds 4] [--pos bottom-left|top-left|top-right|bottom-right|x,y] [--accent ff7a2c] [--preview card.png]
Place it in empty space, never over a face; add a pop sound on entry and exit.
"""
import argparse
from common import *


def build(label, text, accent, scale=1.0):
    fl = font(F_MONO_B, int(64 * scale))
    ft = font(F_SANS, int(118 * scale), 'SemiBold')
    lw, lh, _ = text_size(fl, label, int(10 * scale))
    tw, th, _ = text_size(ft, text)
    pad = int(70 * scale)
    bw, bh = max(lw, tw) + 2 * pad, int(pad * 1.15 + lh + 46 * scale + th + pad * 1.2)
    m = 120
    c = Image.new('RGBA', (bw + 2 * m, bh + 2 * m), (0, 0, 0, 0))
    box = Image.new('L', c.size, 0)
    ImageDraw.Draw(box).rounded_rectangle((m, m, m + bw, m + bh), int(36 * scale), fill=255)
    c.alpha_composite(shadow(box, 40, 0.55, (0, 18), 2))
    c.alpha_composite(fill_mask(box.point(lambda v: int(v * 0.86)), (14, 14, 18)))
    bar = Image.new('L', c.size, 0)
    ImageDraw.Draw(bar).rounded_rectangle((m, m, m + int(14 * scale), m + bh), int(7 * scale), fill=255)
    c.alpha_composite(fill_mask(bar, accent))
    y_label = m + int(pad * 1.15) + lh
    draw_text(c, (m + pad, y_label), label, fl, accent + (255,), int(10 * scale))
    draw_text(c, (m + pad, y_label + int(46 * scale) + th), text, ft, (255, 255, 255, 255))
    return c


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--label', required=True); ap.add_argument('--text', required=True)
    ap.add_argument('--out', required=True); ap.add_argument('--seconds', type=float, default=4.0)
    ap.add_argument('--pos', default='bottom-left'); ap.add_argument('--accent', default='ff7a2c')
    ap.add_argument('--preview')
    a = ap.parse_args()
    for s in (a.label, a.text):
        if '/' in s: raise SystemExit('House style: no "/" in info cards. Put the label and sentence on separate lines.')
    accent = tuple(int(a.accent[i:i + 2], 16) for i in (0, 2, 4))
    el = build(a.label.upper(), a.text, accent)
    margin = 220
    if ',' in a.pos:
        x, y = (int(v) for v in a.pos.split(','))
    else:
        x = margin - 120 if 'left' in a.pos else W - margin - el.width + 120
        y = margin - 120 if 'top' in a.pos else H - margin - el.height + 120
    n, pin, pout = int(a.seconds * FPS), 12, 9
    p = prores4444(a.out)
    for i in range(n):
        if i < pin:
            u = (i + 1) / pin; s = 0.85 + 0.15 * ease_back(u, 2.0); al = ease_out(u * 1.6)
        elif i >= n - pout:
            u = (n - i) / pout; s = 1.0; al = ease_in(u) if u < 1 else 1
        else:
            s, al = 1.0, 1.0
        frame = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        e = el if s == 1.0 else el.resize((int(el.width * s), int(el.height * s)), Image.BICUBIC)
        frame.alpha_composite(mul_alpha(e, al), (int(x + (el.width - e.width) / 2), int(y + (el.height - e.height) / 2)))
        p.stdin.write(frame.tobytes())
        if a.preview and i == n // 2:
            frame.save(a.preview)
    p.stdin.close(); p.wait()
    print('saved', a.out)


if __name__ == '__main__':
    main()
