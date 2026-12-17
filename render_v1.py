"""Engagement video: 6 scenes, 30 fps, 720x1280, timed to match the reference template."""
import cv2, numpy as np, subprocess, math, sys
from PIL import Image, ImageDraw, ImageFont

import os
W, H = (int(v) for v in os.environ.get('RES', '1080x1920').split('x'))
FPS, DUR = 30, 29.8
PS = W / 720  # petal/leak scale
U = '/mnt/user-data/uploads/'
rng = np.random.default_rng(7)

def load(n):
    im = cv2.imread(U + n + '-image.png')  # 756x1344
    m = np.zeros(im.shape[:2], np.uint8); cv2.circle(m, (636, 1222), 27, 255, -1)  # Gemini ✦ watermark
    return cv2.inpaint(im, m, 9, cv2.INPAINT_TELEA)

# ---- text-free "clean plate" per scene, so baked-in text can be revealed like typing ----
def clean_plate(img, bands):
    m = np.zeros(img.shape[:2], np.uint8)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    txt = ((hsv[..., 2] > 150) & (hsv[..., 1] < 140)).astype(np.uint8) * 255   # cream/gold lettering
    for (y0, y1, *_ ) in bands: m[y0:y1] = txt[y0:y1]
    m = cv2.dilate(m, np.ones((9, 9), np.uint8))
    return cv2.inpaint(img, m, 9, cv2.INPAINT_TELEA), (cv2.GaussianBlur(m, (0, 0), 3) / 255.)[..., None]

# scene: image id, start, end, zoom start, focus (x,y in source px), text bands [(y0,y1,t_start,t_dur)]
S = [
 dict(img='590c3062', t0=0.0,  t1=3.45, z0=1.55, f=(378, 330), bands=[]),  # Ganesha (text added below)
 dict(img='2905bfb4', t0=3.45, t1=7.45, z0=1.75, f=(378, 640),
      bands=[(222, 262, 4.75, .45), (282, 485, 4.9, .9)]),
 dict(img='4bb373cc', t0=7.45, t1=11.45, z0=1.75, f=(390, 640),
      bands=[(212, 252, 8.75, .45), (268, 408, 8.9, .8), (410, 532, 9.4, .7)]),
 dict(img='f8ef61f5', t0=11.45, t1=17.4, z0=1.10, f=(378, 700),
      bands=[(225, 372, 11.95, .9), (430, 605, 12.6, .6), (618, 702, 12.95, .6), (715, 792, 13.3, .5), (815, 892, 13.6, .7)]),
 dict(img='5f2effe1', t0=17.4, t1=23.4, z0=1.6, f=(385, 900),
      bands=[(205, 305, 18.65, .7), (325, 445, 19.05, .8), (460, 515, 19.55, .6)]),
 dict(img='bc659152', t0=23.4, t1=DUR, z0=1.7, f=(380, 1000),
      bands=[(160, 335, 24.75, .8), (340, 388, 25.3, .4), (395, 545, 25.45, .8), (580, 655, 26.05, .7)]),
]
for s in S:
    s['src'] = load(s['img'])
    s['clean'], s['tm'] = clean_plate(s['src'], s['bands']) if s['bands'] else (s['src'], None)

# Ganesha title layer, drawn in the template's style (script "Engagement", spaced "INVITATION")
def title_layer():
    L = Image.new('RGBA', (756, 1344), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    f1 = ImageFont.truetype('GreatVibes.ttf', 118); f2 = ImageFont.truetype('Cinzel.ttf', 30)
    def ctext(y, s, f, fill, sp=0):
        if sp:
            w = sum(d.textlength(c, font=f) for c in s) + sp * (len(s) - 1); x = (756 - w) / 2
            for c in s: d.text((x, y), c, font=f, fill=fill); x += d.textlength(c, font=f) + sp
        else:
            w = d.textlength(s, font=f); d.text(((756 - w) / 2, y), s, font=f, fill=fill)
    sh = Image.new('RGBA', L.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    for dd, col in ((ds, (40, 20, 5, 200)), (d, None)):
        pass
    ctext(560, 'Engagement', f1, (255, 244, 220, 255)); ctext(705, 'INVITATION', f2, (245, 226, 190, 255), sp=7)
    for x0, x1 in ((205, 262), (494, 551)): d.line((x0, 724, x1, 724), fill=(226, 190, 120, 255), width=2)
    a = np.array(L).astype(np.float32)
    shadow = cv2.GaussianBlur(a[..., 3], (0, 0), 6) / 255. * .75
    return a, shadow
TL, TSH = title_layer()
S[0]['title'] = [(560, 700, 1.0, 1.0), (700, 740, 1.75, .55)]

ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3

def reveal_mask(y0, y1, p, w=756, soft=60):
    """left-to-right soft wipe, p in 0..1"""
    xs = np.arange(w, dtype=np.float32)
    edge = -soft + p * (w + 2 * soft)
    return np.clip((edge - xs) / soft, 0, 1)[None, :, None]

def compose(s, t):
    img = s['clean'].astype(np.float32).copy()
    src = s['src'].astype(np.float32)
    for (y0, y1, ts, td) in s['bands']:
        p = ease((t - ts) / td)
        if p <= 0: continue
        m = s['tm'][y0:y1] * reveal_mask(y0, y1, p)
        img[y0:y1] = img[y0:y1] * (1 - m) + src[y0:y1] * m
    if 'title' in s:
        for (y0, y1, ts, td) in s['title']:
            p = ease((t - ts) / td)
            if p <= 0: continue
            m = reveal_mask(y0, y1, p)[..., 0]
            a = TL[y0:y1, :, 3:] / 255. * m[..., None]; sh = TSH[y0:y1, :, None] * m[..., None]
            img[y0:y1] *= (1 - sh)
            img[y0:y1] = img[y0:y1] * (1 - a) + TL[y0:y1, :, 2::-1] * a
    return img

def camera(s, img, t):
    """start zoomed on the subject, ease out to full frame, then a slow push-in"""
    k = (t - s['t0'])
    z = 1 + (s['z0'] - 1) * (1 - ease(k / 1.25)) + 0.035 * max(0, k - 1.25) / 4
    fx, fy = s['f']; cx, cy = 378, 672
    a = 1 - ease(k / 1.25)
    px, py = cx + (fx - cx) * a, cy + (fy - cy) * a
    sc = (W / 756) * z
    M = np.float32([[sc, 0, W / 2 - px * sc], [0, sc, H / 2 - py * sc]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

# warm light-leak field (bokeh blobs) for transitions
def leak_field(seed, white=False):
    r = np.random.default_rng(seed); f = np.zeros((H // 4, W // 4, 3), np.float32)
    cols = [(60, 150, 255), (90, 120, 255), (120, 200, 255), (110, 90, 230)] if not white else [(255, 255, 255)]
    for _ in range(14):
        c = cols[r.integers(len(cols))]
        cv2.circle(f, (int(r.integers(0, W // 4)), int(r.integers(0, H // 4))), int(r.integers(20, 70) * PS), c, -1)
    return cv2.GaussianBlur(f, (0, 0), 18 * PS)
CUTS = [(3.45, 0), (7.45, 0), (11.45, 1), (17.4, 0), (23.4, 0)]
LEAKS = [leak_field(i, w) for i, (_, w) in enumerate(CUTS)]

PET = [dict(x=rng.uniform(0, W), y=rng.uniform(-H, H), v=rng.uniform(40, 90) * PS, s=rng.uniform(5, 10) * PS,
            ph=rng.uniform(0, 6.3), r=rng.uniform(0, 180), c=[(60, 40, 200), (90, 90, 235), (150, 150, 245)][i % 3]) for i in range(26)]

def petals(fr, t):
    for p in PET:
        y = (p['y'] + p['v'] * t) % (H + 80) - 40
        x = p['x'] + 28 * PS * math.sin(t * .9 + p['ph'])
        ang = p['r'] + t * 60
        cv2.ellipse(fr, (int(x), int(y)), (int(p['s']), int(p['s'] * .55)), ang, 0, 360, p['c'], -1, cv2.LINE_AA)

proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                         '-i', 'ref_audio.m4a', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
                         '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-af', 'afade=t=out:st=28.8:d=1', '-shortest',
                         '-movflags', '+faststart', sys.argv[1] if len(sys.argv) > 1 else 'out.mp4'], stdin=subprocess.PIPE)
N = int(DUR * FPS)
for i in range(N):
    t = i / FPS
    s = next(x for x in S if x['t0'] <= t < x['t1']) if t < S[-1]['t1'] else S[-1]
    fr = camera(s, compose(s, t), t)
    # transition: blur + warm (or white) leak peaking at each cut
    for (tc, white), L in zip(CUTS, LEAKS):
        d = abs(t - tc)
        if d < 0.45:
            k = (1 - d / 0.45) ** 2
            sm = cv2.resize(fr, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
            sm = cv2.GaussianBlur(sm, (0, 0), 1 + 10 * k)
            off = int((t - tc) * 160 * PS / 4)
            Lf = np.roll(L, off, axis=1) * k * (1.0 if white else .9)
            sm = 255 - (255 - sm.astype(np.float32)) * (255 - Lf) / 255
            if white: sm = sm * (1 - .55 * k) + 255 * .55 * k
            big = cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR)
            fr = fr * (1 - min(1, k * 1.6)) + big * min(1, k * 1.6)
    fr = np.clip(fr, 0, 255).astype(np.uint8)
    petals(fr, t)
    if t > DUR - .7: fr = (fr * max(0, (DUR - t) / .7)).astype(np.uint8)
    proc.stdin.write(fr.tobytes())
    if i % 150 == 0: print(f'{t:.1f}s', flush=True)
proc.stdin.close(); proc.wait()
print('done')
