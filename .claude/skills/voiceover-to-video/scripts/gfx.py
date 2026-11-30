#!/usr/bin/env python3
"""Explainer graphics layer (voiceover-to-video v7): the on-screen labels, arrows, highlight rings, stamps, speech bubbles,
counters and measuring brackets that make a 3D explainer Short readable (studied from top 3D explainer Shorts: every
key noun the narrator says gets a literal picture, and the important thing in frame is labelled or circled).

Events come from a spec (list of dicts); anchors (u, v in 0..1 from top-left) come from film.py --anchors, so labels
track the real 3D point (heart, catheter tip, elbow) as the camera moves. Output: an RGBA PNG per frame that has graphics
(gfx/NNNNN.png) + gfx/list.txt (ffmpeg concat list with a blank frame for the rest), composited in post AFTER upscaling.

Event kinds (all have t0, t1 in seconds; 'at' = fixed [u, v] or 'anchor' = name; optional 'dx','dy' offsets in px):
  label   text, pointer to anchor (pill + line + dot)            bubble  text, tail to anchor (speech bubble)
  ring    circle around anchor (r px, color), pulses             stamp   big rotated text in a frame (e.g. NO!)
  title   big centered text + optional sub (e.g. 1929)            counter from..to number roll (e.g. 1929 -> 1956)
  icon    'x' | 'check' | 'question' | 'heart_x' at anchor/pos     bracket text along a vertical bracket between two anchors
  arrow   from anchor/pos to anchor/pos, animated draw-on
"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920; SS = 2   # supersample for anti-aliasing
FONT = '/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf'
if not os.path.exists(FONT): FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
INK = (24, 26, 32, 255); WHITE = (255, 255, 255, 255); YEL = (255, 206, 64, 255); RED = (232, 52, 52, 255); GRN = (64, 200, 110, 255); BLUE = (70, 150, 255, 255)
COLORS = {'yellow': YEL, 'red': RED, 'green': GRN, 'blue': BLUE, 'white': WHITE}
_fonts = {}
def font(px):
    if px not in _fonts: _fonts[px] = ImageFont.truetype(FONT, int(px * SS))
    return _fonts[px]

def ease_back(x):   # pop with a small overshoot
    x = max(0.0, min(1.0, x)); c1 = 1.70158; c3 = c1 + 1; return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def ease_out(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

class Ctx:
    def __init__(s, anchors, fps): s.A, s.fps = anchors, fps
    def pos(s, ev, f, key='anchor', at='at'):
        if ev.get(key):
            row = s.A.get(str(f)) or s.A.get(str(_near(s.A, f)))
            if row and ev[key] in row:
                u, v, z = row[ev[key]]; return (u * W + ev.get('dx', 0), v * H + ev.get('dy', 0))
        if ev.get(at): u, v = ev[at]; return (u * W + ev.get('dx', 0), v * H + ev.get('dy', 0))
        return (W / 2, H * 0.3)
def _near(A, f):
    ks = [int(k) for k in A]; return min(ks, key=lambda k: abs(k - f)) if ks else f

def _shadowed(layer, blur=6, off=(0, 6), alpha=110):
    sh = Image.new('RGBA', layer.size, (0, 0, 0, 0)); a = layer.split()[3].point(lambda p: p * alpha // 255)
    sh.putalpha(a); sh = sh.filter(ImageFilter.GaussianBlur(blur * SS)); out = Image.new('RGBA', layer.size, (0, 0, 0, 0))
    out.alpha_composite(sh, (off[0] * SS, off[1] * SS)); out.alpha_composite(layer); return out

def pill(d, cx, cy, text, px, fg=INK, bg=WHITE, pad=(26, 14), r=None, accent=None):
    f = font(px); bb = d.textbbox((0, 0), text, font=f); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    w2, h2 = tw / 2 + pad[0] * SS, th / 2 + pad[1] * SS; r = r or h2
    d.rounded_rectangle([cx - w2, cy - h2, cx + w2, cy + h2], radius=r, fill=bg)
    if accent: d.rounded_rectangle([cx - w2, cy - h2, cx + w2, cy + h2], radius=r, outline=accent, width=int(5 * SS))
    d.text((cx - tw / 2 - bb[0], cy - th / 2 - bb[1]), text, font=f, fill=fg)
    return (cx - w2, cy - h2, cx + w2, cy + h2)

def draw_event(ev, f, t, ctx):
    k = ev['kind']; t0, t1 = ev['t0'], ev['t1']
    if t < t0 or t >= t1: return None
    pin = ease_back((t - t0) / ev.get('pop', 0.28)); fade = min(1.0, (t1 - t) / 0.18); a_in = ease_out((t - t0) / 0.2)
    L = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    col = COLORS.get(ev.get('color', 'yellow'), YEL)
    if k == 'label':
        ax, ay = ctx.pos(ev, f); lx, ly = ax + ev.get('ox', 0), ay + ev.get('oy', -170)
        if ev.get('label_at'): lx, ly = ev['label_at'][0] * W, ev['label_at'][1] * H
        lx, ly = min(max(lx, 230), W - 230), min(max(ly, 150), H * 0.7)   # keep the pill on screen and above the captions
        grow = ease_out((t - t0) / 0.3)
        ex, ey = lx + (ax - lx) * grow, ly + (ay - ly) * grow
        d.line([lx * SS, ly * SS, ex * SS, ey * SS], fill=INK, width=int(11 * SS)); d.line([lx * SS, ly * SS, ex * SS, ey * SS], fill=WHITE, width=int(6 * SS))
        if grow > 0.95: d.ellipse([(ax - 13) * SS, (ay - 13) * SS, (ax + 13) * SS, (ay + 13) * SS], fill=col, outline=INK, width=int(4 * SS))
        P = Image.new('RGBA', L.size, (0, 0, 0, 0)); pd = ImageDraw.Draw(P); pill(pd, lx * SS, ly * SS, ev['text'], ev.get('size', 58), accent=col)
        P = _scale_about(P, pin, lx * SS, ly * SS); L.alpha_composite(P)
    elif k == 'bubble':
        ax, ay = ctx.pos(ev, f); bx, by = ax + ev.get('ox', 0), ay + ev.get('oy', -230)
        bx, by = min(max(bx, 300), W - 300), min(max(by, 160), H * 0.68)
        P = Image.new('RGBA', L.size, (0, 0, 0, 0)); pd = ImageDraw.Draw(P)
        box = pill(pd, bx * SS, by * SS, ev['text'], ev.get('size', 56), pad=(34, 22), r=38 * SS)
        tx = bx + ev.get('tail', 0.25) * (box[2] - box[0]) / SS / 2 * (1 if ax > bx else -1)
        pd.polygon([((tx - 26) * SS, box[3] - 4 * SS), ((tx + 26) * SS, box[3] - 4 * SS), (ax * 0.35 * SS + tx * 0.65 * SS, (ay - 40) * SS)], fill=WHITE)
        P = _scale_about(P, pin, bx * SS, by * SS); L.alpha_composite(_shadowed(P, 5, (0, 4), 90))
    elif k == 'ring':
        ax, ay = ctx.pos(ev, f); r = ev.get('r', 70) * (0.6 + 0.4 * pin) * (1 + 0.06 * math.sin((t - t0) * 7))
        for w_, c_ in ((16, INK), (9, col)): d.ellipse([(ax - r) * SS, (ay - r) * SS, (ax + r) * SS, (ay + r) * SS], outline=c_, width=int(w_ * SS))
    elif k == 'stamp':
        cx, cy = ctx.pos(ev, f); P = Image.new('RGBA', L.size, (0, 0, 0, 0)); pd = ImageDraw.Draw(P)
        f_ = font(ev.get('size', 170)); bb = pd.textbbox((0, 0), ev['text'], font=f_); tw, th = bb[2] - bb[0], bb[3] - bb[1]
        pad = 40 * SS; rc = COLORS.get(ev.get('color', 'red'), RED)
        pd.rounded_rectangle([cx * SS - tw / 2 - pad, cy * SS - th / 2 - pad, cx * SS + tw / 2 + pad, cy * SS + th / 2 + pad], radius=30 * SS, outline=rc, width=int(16 * SS), fill=(255, 255, 255, 40))
        pd.text((cx * SS - tw / 2 - bb[0], cy * SS - th / 2 - bb[1]), ev['text'], font=f_, fill=rc)
        sc_ = 1.0 + 0.9 * (1 - ease_out((t - t0) / 0.22))
        P = P.rotate(ev.get('rot', -12), center=(cx * SS, cy * SS), resample=Image.BICUBIC); P = _scale_about(P, sc_, cx * SS, cy * SS)
        L.alpha_composite(_shadowed(P, 8, (0, 8), 120))
    elif k in ('title', 'counter'):
        cx, cy = ctx.pos(ev, f)
        if k == 'counter':
            a_, b_ = ev['from'], ev['to']; x = ease_out((t - t0 - ev.get('delay', 0.2)) / ev.get('roll', 1.6)); txt = str(int(round(a_ + (b_ - a_) * x)))
        else: txt = ev['text']
        P = Image.new('RGBA', L.size, (0, 0, 0, 0)); pd = ImageDraw.Draw(P)
        f_ = font(ev.get('size', 190)); bb = pd.textbbox((0, 0), txt, font=f_); tw, th = bb[2] - bb[0], bb[3] - bb[1]
        pd.text((cx * SS - tw / 2 - bb[0], cy * SS - th / 2 - bb[1]), txt, font=f_, fill=COLORS.get(ev.get('color', 'white'), WHITE), stroke_width=int(10 * SS), stroke_fill=INK)
        if ev.get('sub'):
            fs = font(ev.get('sub_size', 54)); bb2 = pd.textbbox((0, 0), ev['sub'], font=fs)
            pill(pd, cx * SS, cy * SS + th / 2 + 70 * SS, ev['sub'], ev.get('sub_size', 54), fg=INK, bg=COLORS.get(ev.get('sub_color', 'yellow'), YEL))
        P = _scale_about(P, pin, cx * SS, cy * SS); L.alpha_composite(_shadowed(P, 8, (0, 8), 120))
    elif k == 'icon':
        cx, cy = ctx.pos(ev, f); r = ev.get('r', 90) * pin; P = Image.new('RGBA', L.size, (0, 0, 0, 0)); pd = ImageDraw.Draw(P)
        ic = ev['icon']; cc = {'x': RED, 'check': GRN, 'question': YEL, 'heart_x': RED}.get(ic, YEL)
        X, Y, R = cx * SS, cy * SS, r * SS
        if R > 2:
            pd.ellipse([X - R, Y - R, X + R, Y + R], fill=WHITE, outline=INK, width=int(7 * SS))
            if ic in ('x', 'heart_x'):
                for s_ in (1, -1): pd.line([X - R * 0.45, Y - s_ * R * 0.45, X + R * 0.45, Y + s_ * R * 0.45], fill=cc, width=int(R * 0.22))
            elif ic == 'check': pd.line([X - R * 0.45, Y, X - R * 0.1, Y + R * 0.38, X + R * 0.5, Y - R * 0.38], fill=cc, width=int(R * 0.2), joint='curve')
            elif ic == 'question':
                f_ = font(int(r * 1.35)); bb = pd.textbbox((0, 0), '?', font=f_); pd.text((X - (bb[2] + bb[0]) / 2, Y - (bb[3] + bb[1]) / 2), '?', font=f_, fill=INK)
        L.alpha_composite(_shadowed(P, 6, (0, 6), 110))
    elif k == 'arrow':
        (x0, y0) = ctx.pos(ev, f, 'from', 'from_at'); (x1, y1) = ctx.pos(ev, f, 'to', 'to_at'); g = ease_out((t - t0) / ev.get('draw', 0.5))
        ex, ey = x0 + (x1 - x0) * g, y0 + (y1 - y0) * g; ang = math.atan2(ey - y0, ex - x0); hl = 46
        for w_, c_ in ((22, INK), (13, col)):
            d.line([x0 * SS, y0 * SS, ex * SS, ey * SS], fill=c_, width=int(w_ * SS))
        for w_, c_ in ((10, INK), (0, col)):
            pts = [(ex + math.cos(ang) * (8 + w_ / 2), ey + math.sin(ang) * (8 + w_ / 2)), (ex + math.cos(ang + 2.5) * (hl + w_), ey + math.sin(ang + 2.5) * (hl + w_)), (ex + math.cos(ang - 2.5) * (hl + w_), ey + math.sin(ang - 2.5) * (hl + w_))]
            d.polygon([(x * SS, y * SS) for x, y in pts], fill=c_)
        if ev.get('text') and g > 0.6: pill(d, (x0 + x1) / 2 * SS + ev.get('tx', 0) * SS, (y0 + y1) / 2 * SS + ev.get('ty', -70) * SS, ev['text'], ev.get('size', 46), accent=col)
    elif k == 'bracket':
        (x0, y0) = ctx.pos(ev, f, 'from', 'from_at'); (x1, y1) = ctx.pos(ev, f, 'to', 'to_at'); g = ease_out((t - t0) / 0.8)
        x1, y1 = x0 + (x1 - x0) * g, y0 + (y1 - y0) * g
        for w_, c_ in ((16, INK), (9, col)):
            d.line([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=c_, width=int(w_ * SS))
            for (x, y) in ((x0, y0), (x1, y1)): d.ellipse([(x - 12) * SS, (y - 12) * SS, (x + 12) * SS, (y + 12) * SS], fill=c_)
        if g > 0.7: pill(d, ((x0 + x1) / 2 + ev.get('tx', 150)) * SS, ((y0 + y1) / 2 + ev.get('ty', 0)) * SS, ev['text'], ev.get('size', 64), accent=col)
    if fade < 1:
        L.putalpha(L.split()[3].point(lambda p: int(p * fade)))
    return L

def _scale_about(img, s, cx, cy):
    if abs(s - 1) < 1e-3: return img
    s = max(0.01, s); w, h = img.size; nw, nh = max(1, int(w * s)), max(1, int(h * s))
    sm = img.resize((nw, nh), Image.BILINEAR); out = Image.new('RGBA', img.size, (0, 0, 0, 0))
    out.paste(sm, (int(cx - cx * s), int(cy - cy * s)), sm); return out

def render(events, anchors_dir, out_dir, fps, duration):
    os.makedirs(out_dir, exist_ok=True); A = {}
    for fn in os.listdir(anchors_dir) if os.path.isdir(anchors_dir) else []:
        if fn.endswith('.json'): A.update(json.load(open(os.path.join(anchors_dir, fn))))
    ctx = Ctx(A, fps); n = int(round(duration * fps)); blank = os.path.join(out_dir, 'blank.png'); Image.new('RGBA', (W, H), (0, 0, 0, 0)).save(blank)
    lst = []
    for f in range(n):
        t = f / fps; layers = [L for L in (draw_event(ev, f, t, ctx) for ev in events) if L is not None]
        if not layers: lst.append(blank); continue
        acc = layers[0]
        for L in layers[1:]: acc.alpha_composite(L)
        p = os.path.join(out_dir, f'{f:05d}.png'); acc.resize((W, H), Image.LANCZOS).save(p, compress_level=1); lst.append(p)
    with open(os.path.join(out_dir, 'list.txt'), 'w') as fh:
        for p in lst: fh.write(f"file '{p}'\nduration {1 / fps:.6f}\n")
        fh.write(f"file '{lst[-1]}'\n")
    return os.path.join(out_dir, 'list.txt')
