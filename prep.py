"""Make text-free plates and per-letter masks for each picture."""
import cv2, numpy as np, pickle
U = 'inputs/pictures/'
IDS = {'bride': '2905bfb4', 'groom': '4bb373cc', 'cer': 'f8ef61f5', 'venue': '5f2effe1', 'save': 'bc659152', 'gan': '590c3062'}
# text regions (y0, y1) in source pixels, per line; kind 'serif' = letter pops, 'script' = handwriting wipe
LINES = {
 'bride': [(222, 262, 'serif'), (282, 485, 'serif')],
 'groom': [(212, 252, 'serif'), (268, 408, 'serif'), (410, 532, 'serif')],
 'cer':   [(225, 372, 'script'), (430, 605, 'serif'), (618, 702, 'serif'), (715, 792, 'serif'), (815, 892, 'serif')],
 'venue': [(205, 305, 'script'), (325, 445, 'serif'), (460, 515, 'serif')],
 'save':  [(160, 335, 'script'), (340, 388, 'serif'), (395, 545, 'script'), (580, 655, 'serif')],
}

def load(i):
    im = cv2.imread(U + i + '-image.png')
    m = np.zeros(im.shape[:2], np.uint8); cv2.circle(m, (636, 1222), 27, 255, -1)  # Gemini watermark
    return cv2.inpaint(im, m, 9, cv2.INPAINT_TELEA)

out = {}
for key, iid in IDS.items():
    im = load(iid); res = dict(img=im, lines=[])
    if key in LINES:
        hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
        lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32)
        L8 = lab[..., 0].astype(np.uint8); sm = cv2.resize(L8, (189, 336), interpolation=cv2.INTER_AREA)
        bgL = cv2.resize(cv2.medianBlur(sm, 41), (756, 1344), interpolation=cv2.INTER_LINEAR).astype(np.float32)  # wide: thick strokes stay 'text'
        full = np.zeros(im.shape[:2], np.float32)
        for (y0, y1, kind) in LINES[key]:
            band = np.zeros_like(full)
            # lettering is brighter than its blurred surroundings and fairly unsaturated (cream/gold)
            a = np.clip((lab[..., 0] - bgL - 18) / 40, 0, 1) * (hsv[..., 1] < 150)
            band[y0:y1, 40:716] = a[y0:y1, 40:716]
            full = np.maximum(full, band)
            res['lines'].append(dict(y0=y0, y1=y1, kind=kind, a=band))
        hard = (full > .15).astype(np.uint8) * 255
        hard = cv2.dilate(hard, np.ones((13, 13), np.uint8))
        plate = cv2.inpaint(im, hard, 15, cv2.INPAINT_NS)
        # backgrounds behind the titles are soft bokeh: blur the filled area so no letter ghost remains
        bl = cv2.GaussianBlur(plate, (0, 0), 9)
        k = cv2.GaussianBlur(hard.astype(np.float32) / 255, (0, 0), 6)[..., None]
        res['plate'] = (bl * k + plate * (1 - k)).astype(np.uint8)
        # glyphs: connected pieces per line, ordered left to right (pieces overlapping in x merge)
        for ln in res['lines']:
            b = (ln['a'] > .3).astype(np.uint8)
            n, lab_, st, _ = cv2.connectedComponentsWithStats(b, 8)
            comps = sorted([(st[i, 0], st[i, 0] + st[i, 2], i) for i in range(1, n) if st[i, 4] > 12])
            groups = []
            for x0, x1, i in comps:
                if groups and x0 < groups[-1][1] - 2: groups[-1][1] = max(groups[-1][1], x1); groups[-1][2].append(i)
                else: groups.append([x0, x1, [i]])
            # soft pixels go to the nearest glyph
            seeds = np.zeros(b.shape, np.int32)
            for gi, (_, _, ids) in enumerate(groups):
                for i in ids: seeds[lab_ == i] = gi + 1
            _, lbl = cv2.distanceTransformWithLabels((seeds == 0).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
            idx = np.zeros(lbl.max() + 1, np.int32); ys, xs = np.nonzero(seeds); idx[lbl[ys, xs]] = seeds[ys, xs]
            owner = idx[lbl]
            gl = []
            for gi, (x0, x1, _) in enumerate(groups):
                m = ln['a'] * (owner == gi + 1)
                yy, xx = np.nonzero(m > .02)
                if len(yy) == 0: continue
                bx = (max(0, xx.min() - 2), max(0, yy.min() - 2), min(756, xx.max() + 3), min(1344, yy.max() + 3))
                gl.append(dict(box=bx, m=m[bx[1]:bx[3], bx[0]:bx[2]].copy()))
            ln['glyphs'] = gl; del ln['a']
        print(key, [len(l['glyphs']) for l in res['lines']])
    else:
        res['plate'] = im
    out[key] = res
pickle.dump(out, open('prep.pkl', 'wb'))
# preview plates
cv2.imwrite('plates.jpg', cv2.resize(np.hstack([out[k]['plate'] for k in LINES]), None, fx=.3, fy=.3))
