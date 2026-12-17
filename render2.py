"""Engagement reel v2, matched to reference 17892.mp4."""
import cv2, numpy as np, subprocess, math, sys, os, pickle
from PIL import Image, ImageDraw, ImageFont

W, H = (int(v) for v in os.environ.get('RES', '1080x1920').split('x'))
FPS, DUR = 30, 29.75
SW, SH = 756, 1344
PS = W / 720
P = pickle.load(open('prep.pkl', 'rb'))
rng = np.random.default_rng(3)
ease = lambda x: 1 - (1 - min(max(x, 0.0), 1.0)) ** 3
ease2 = lambda x: (lambda u: u * u * (3 - 2 * u))(min(max(x, 0.0), 1.0))

# ---- Ganesha title, drawn in the reference style, turned into glyph masks ----
def gan_title():
    g = P['gan']; base = g['img'].astype(np.float32)
    L = Image.new('L', (SW, SH), 0); d = ImageDraw.Draw(L)
    f1 = ImageFont.truetype('GreatVibes.ttf', 116); f2 = ImageFont.truetype('Cinzel.ttf', 26)
    w = d.textlength('Engagement', font=f1); d.text(((SW - w) / 2, 548), 'Engagement', font=f1, fill=255)
    letters = []; s = 'INVITATION'; sp = 9
    tw = sum(d.textlength(c, font=f2) for c in s) + sp * (len(s) - 1); x = (SW - tw) / 2
    for c in s:
        letters.append(x); d.text((x, 694), c, font=f2, fill=255); x += d.textlength(c, font=f2) + sp
    for x0, x1 in ((196, 258), (498, 560)): d.line((x0, 711, x1, 711), fill=200, width=2)
    a = np.array(L).astype(np.float32) / 255
    sh = cv2.GaussianBlur(a, (0, 0), 5) * .7
    col = np.array([205, 238, 252], np.float32)  # warm cream (BGR)
    orig = base * (1 - sh[..., None]); orig = orig * (1 - a[..., None]) + col * a[..., None]
    m = np.clip(a + sh, 0, 1)
    g['plate'] = g['img']; g['img'] = np.clip(orig, 0, 255).astype(np.uint8)
    def glyph(x0, y0, x1, y1): return dict(box=(x0, y0, x1, y1), m=m[y0:y1, x0:x1].copy())
    l1 = dict(kind='script', y0=530, y1=690, glyphs=[glyph(120, 530, 636, 690)])
    gl = []
    xs = letters + [tw + (SW - tw) / 2]
    for i in range(len(s)): gl.append(glyph(int(xs[i]) - 3, 686, int(xs[i + 1]) - 3, 728))
    gl.insert(0, glyph(190, 704, 264, 718)); gl.append(glyph(492, 704, 566, 718))
    l2 = dict(kind='serif', y0=686, y1=728, glyphs=gl)
    g['lines'] = [l1, l2]
gan_title()

# scene list: key, start, end, start zoom, start tilt (deg), focus point, settle time, line timings
S = [
 dict(k='gan',   t0=0.00,  t1=3.45,  z0=2.4, r0=-13, f=(378, 340), st=1.15, L=[(.45, .95), (1.2, .045)]),
 dict(k='bride', t0=3.45,  t1=7.45,  z0=2.0, r0=-16, f=(380, 560), st=1.8,  L=[(3.95, .035), (4.0, .17)]),
 dict(k='groom', t0=7.45,  t1=11.45, z0=2.0, r0=-15, f=(360, 590), st=1.7,  L=[(7.9, .035), (7.95, .13), (8.75, .13)]),
 dict(k='cer',   t0=11.45, t1=17.45, z0=1.4, r0=-11, f=(378, 1060), st=1.3, L=[(11.8, .85), (12.3, .14), (12.55, .06), (13.0, .07), (13.3, .045)]),
 dict(k='venue', t0=17.45, t1=23.45, z0=1.8, r0=-13, f=(388, 920), st=1.5,  L=[(18.1, .6), (18.5, .1), (19.2, .035)]),
 dict(k='save',  t0=23.45, t1=DUR,   z0=2.1, r0=-11, f=(380, 1010), st=1.7, L=[(24.2, .6), (24.75, .06), (24.95, .65), (25.65, .055)]),
]
CUTS = [3.45, 7.45, 11.45, 17.45, 23.45]
WHITE = 11.45

def compose(s, t):
    d = P[s['k']]; img = d['plate'].astype(np.float32).copy(); src = d['img'].astype(np.float32)
    for ln, (ts, step) in zip(d['lines'], s['L']):
        if t < ts: continue
        if ln['kind'] == 'script':                     # handwriting: soft left-to-right stroke
            for g in ln['glyphs']:
                x0, y0, x1, y1 = g['box']; w = x1 - x0
                p = ease2((t - ts) / step); edge = -30 + p * (w + 60)
                ramp = np.clip((edge - np.arange(w, dtype=np.float32)) / 30, 0, 1)[None, :]
                m = (g['m'] * ramp)[..., None]
                img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - m) + src[y0:y1, x0:x1] * m
        else:                                           # letters pop in one by one: fade + settle from larger
            for i, g in enumerate(ln['glyphs']):
                p = ease((t - ts - i * step) / .32)
                if p <= 0: break
                x0, y0, x1, y1 = g['box']
                if p >= 1:
                    m = g['m'][..., None]; img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - m) + src[y0:y1, x0:x1] * m; continue
                sc = 1.45 - .45 * p; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + (1 - p) * -10
                M = np.float32([[sc, 0, cx - sc * (x1 - x0) / 2], [0, sc, cy - sc * (y1 - y0) / 2]])
                bw, bh = int((x1 - x0) * 1.5) + 4, int((y1 - y0) * 1.5) + 4
                ox, oy = int(cx - bw / 2), int(cy - bh / 2)
                M[0, 2] -= ox; M[1, 2] -= oy
                gm = cv2.warpAffine(g['m'], M, (bw, bh)) * p
                gs = cv2.warpAffine(src[y0:y1, x0:x1], M, (bw, bh))
                X0, Y0, X1, Y1 = max(ox, 0), max(oy, 0), min(ox + bw, SW), min(oy + bh, SH)
                if X1 <= X0 or Y1 <= Y0: continue
                gm = gm[Y0 - oy:Y1 - oy, X0 - ox:X1 - ox, None]; gs = gs[Y0 - oy:Y1 - oy, X0 - ox:X1 - ox]
                img[Y0:Y1, X0:X1] = img[Y0:Y1, X0:X1] * (1 - gm) + gs * gm
    return img

def camera(s, img, t):
    k = (t - s['t0']); e = ease2(k / s['st'])
    z = s['z0'] + (1 - s['z0']) * e + .04 * max(0, k - s['st']) / 4
    r = s['r0'] * (1 - e)
    fx, fy = s['f']; cx, cy = SW / 2, SH / 2
    px, py = fx + (cx - fx) * e, fy + (cy - fy) * e
    # exit: whip zoom + spin into the cut
    for tc in CUTS:
        if tc - .3 <= t < tc:
            u = ((t - (tc - .3)) / .3) ** 2; z *= 1 + .35 * u; r += 10 * u
    sc = (W / SW) * z
    M = cv2.getRotationMatrix2D((px, py), r, sc); M[0, 2] += W / 2 - px; M[1, 2] += H / 2 - py
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

def motion_blur(fr, amt, ang):
    if amt < 1: return fr
    q = 3; sm = cv2.resize(fr, (W // q, H // q), interpolation=cv2.INTER_AREA)
    n = max(3, int(amt * PS / q) | 1); k = np.zeros((n, n), np.float32)
    c = n // 2; dx, dy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    for i in range(n): k[int(round(c + (i - c) * dy)), int(round(c + (i - c) * dx))] = 1
    sm = cv2.filter2D(sm, -1, k / k.sum())
    sm = cv2.GaussianBlur(sm, (0, 0), amt / 40 * PS)
    return cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR)

# warm bokeh light leaks and the pink foreground flower that sweeps across each cut
def bokeh(seed):
    r = np.random.default_rng(seed); f = np.zeros((H // 4, W // 4, 3), np.float32)
    for _ in range(11):
        c = [(70, 160, 255), (60, 120, 250), (130, 210, 255), (90, 80, 230)][r.integers(4)]
        cv2.circle(f, (int(r.integers(0, W // 4)), int(r.integers(0, H // 4))), int(r.integers(18, 60) * PS), c, -1, cv2.LINE_AA)
    return cv2.GaussianBlur(f, (0, 0), 16 * PS) * .6
BOK = [bokeh(i) for i in range(len(CUTS))]
def flower():
    f = np.zeros((H // 4, W // 4, 4), np.float32)
    for i in range(7):
        a = i / 7 * 6.283; cx, cy = W // 8 + int(math.cos(a) * 22 * PS), H // 8 + int(math.sin(a) * 22 * PS)
        cv2.ellipse(f, (cx, cy), (int(30 * PS), int(19 * PS)), math.degrees(a), 0, 360, (95/255, 30/255, 200/255, 1), -1)
    cv2.circle(f, (W // 8, H // 8), int(14 * PS), (60/255, 20/255, 150/255, 1), -1)
    return cv2.GaussianBlur(f, (0, 0), 13 * PS)
FLOWER = flower()

PET = [dict(x=rng.uniform(0, W), y=rng.uniform(-H, H), v=rng.uniform(45, 95) * PS, s=rng.uniform(5, 10) * PS,
            ph=rng.uniform(0, 6.3), r=rng.uniform(0, 180), c=[(55, 35, 190), (85, 85, 230), (140, 150, 240)][i % 3]) for i in range(22)]
def petals(fr, t):
    for p in PET:
        y = (p['y'] + p['v'] * t) % (H + 80) - 40; x = p['x'] + 26 * PS * math.sin(t * .9 + p['ph'])
        cv2.ellipse(fr, (int(x), int(y)), (int(p['s']), int(p['s'] * .55)), p['r'] + t * 60, 0, 360, p['c'], -1, cv2.LINE_AA)

def sparkle(fr, t, t0, x, y, s):
    """diamond glint on the ring"""
    u = (t - t0) / .6
    if not 0 < u < 1: return
    a = math.sin(u * math.pi); L = int(70 * PS * s * a)
    for ang in (0, 90, 45, 135):
        dx, dy = math.cos(math.radians(ang)), math.sin(math.radians(ang)); l = L if ang in (0, 90) else L // 2
        cv2.line(fr, (int(x - dx * l), int(y - dy * l)), (int(x + dx * l), int(y + dy * l)), (255, 255, 255), max(1, int(2 * PS)), cv2.LINE_AA)
    cv2.circle(fr, (int(x), int(y)), int(6 * PS * a) + 1, (255, 255, 255), -1, cv2.LINE_AA)

out = sys.argv[1] if len(sys.argv) > 1 else 'reel.mp4'
proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                         '-i', 'ref2_audio.m4a', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
                         '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-af', 'afade=t=out:st=28.6:d=1.1', '-shortest',
                         '-movflags', '+faststart', out], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)):
    t = i / FPS
    s = next((x for x in S if x['t0'] <= t < x['t1']), S[-1])
    fr = camera(s, compose(s, t), t).astype(np.float32)
    for j, tc in enumerate(CUTS):
        d = t - tc
        if -.3 <= d < .45:
            k = (1 - (-d / .3)) if d < 0 else (1 - d / .45)       # 0..1, peak at the cut
            k = max(0, k) ** 1.5
            fr = motion_blur(fr, 70 * k, 35 if d < 0 else -25)
            Lb = cv2.resize(np.roll(BOK[j], int(d * 220 * PS / 4), axis=1), (W, H)) * k
            fr = 255 - (255 - fr) * (255 - Lb) / 255                 # screen warm light
            if 0 <= d < .45 and tc != WHITE:                         # pink flower passes in the foreground
                u = d / .45; fl = cv2.resize(FLOWER, (W, H))
                M = np.float32([[2.8, 0, W * (.45 - .7 * u) - 1.4 * W], [0, 2.8, H * (.82 + .25 * u) - 1.4 * H]])
                fl = cv2.warpAffine(fl, M, (W, H))
                a = fl[..., 3:] * .8 * math.sin(min(1, u * 1.2) * math.pi)
                fr = fr * (1 - a) + fl[..., :3] * 255 * a
            if tc == WHITE:                                          # bright white bloom before Ceremony
                wk = max(0, 1 - abs(d) / .22) ** 1.2
                yy, xx = np.ogrid[:H, :W]
                rad = np.exp(-(((xx - W * .5) / (W * .6)) ** 2 + ((yy - H * .62) / (H * .45)) ** 2))[..., None]
                fr = fr * (1 - wk * rad) + 255 * wk * rad
    fr = np.clip(fr, 0, 255).astype(np.uint8)
    petals(fr, t)
    if s['k'] == 'gan': sparkle(fr, t, 2.35, W * .585, H * .745, 1)
    if s['k'] == 'cer': sparkle(fr, t, 13.9, W * .585, H * .70, 1.1)
    if t > DUR - .8: fr = (fr * max(0, (DUR - t) / .8)).astype(np.uint8)
    proc.stdin.write(fr.tobytes())
    if i % 150 == 0: print(f'{t:.1f}s', flush=True)
proc.stdin.close(); proc.wait(); print('done')
