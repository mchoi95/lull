"""Procedural, tileable, painterly materials. 4x4 atlas of 512px tiles -> assets/mats.webp ; foliage atlas -> assets/leaves.webp"""
import numpy as np, sys, os
from scipy.ndimage import gaussian_filter, sobel
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw, ImageFilter
from concurrent.futures import ProcessPoolExecutor
T = 512; OUT = '/tmp/claude-0/s/867301911034/scratchpad/bake'
yy, xx = np.mgrid[0:T, 0:T] / T
def pn(fx, fy, seed, oct=4, gain=.5):
    """periodic gradient noise"""
    r = np.zeros((T, T)); a = 1; t = 0
    for o in range(oct):
        X, Y = fx * 2**o, fy * 2**o; rg = np.random.default_rng(seed + o * 101); an = rg.random((Y, X)) * 2 * np.pi
        gx, gy = np.cos(an), np.sin(an); x = xx * X; y = yy * Y; x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int); u = x - x0; v = y - y0
        f = lambda q: q*q*q*(q*(q*6-15)+10)
        def g(i, j): ii = (x0 + i) % X; jj = (y0 + j) % Y; return gx[jj, ii] * (u - i) + gy[jj, ii] * (v - j)
        U, V = f(u), f(v); r += a * ((g(0,0)*(1-U)+g(1,0)*U)*(1-V)+(g(0,1)*(1-U)+g(1,1)*U)*V) * 1.41; t += a; a *= gain
    return r / t
def blur(a, s): return gaussian_filter(a, s, mode='wrap')
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def C(h): return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)]) / 255.
def lerp(a, b, m): return a * (1 - m[..., None]) + b * m[..., None]
def voro(pts, warp=0, seed=0, asp=1.0):
    X = xx + warp * pn(4, 4, seed + 5, 3); Y = yy + warp * pn(4, 4, seed + 9, 3)
    P = np.concatenate([pts + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]); P = P * [1, asp]
    d, i = cKDTree(P).query(np.dstack([X, Y * asp]).reshape(-1, 2), k=2)
    return d[:, 0].reshape(T, T), d[:, 1].reshape(T, T), (i[:, 0] % len(pts)).reshape(T, T)
LAST_H = None
def light(h, s=1.0):
    """bake a whisper of painted light from upper-left so relief reads even in shade"""
    global LAST_H; LAST_H = h
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)); gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)); return np.clip(1 + s * (-gx * .7 - gy * .9) * 6, .55, 1.5)
def stones(rows, seed, jitter, gap, tones, mortar, asp=1.0, block=False, rough=.5):
    rg = np.random.default_rng(seed)
    if block:
        h = np.zeros((T, T)); idm = np.zeros((T, T)); y = yy * rows + .06 * pn(3, 3, seed, 3); r = np.floor(y).astype(int) % rows; k = 0
        base = np.ones((T, T)); tone = np.zeros((T, T))
        for q in range(rows):
            n = rg.integers(3, 6); w = rg.random(n) + .7; e = np.r_[0, np.cumsum(w) / w.sum()]; off = rg.random(); m = r == q
            x = (xx + off + .012 * pn(5, 5, seed + 3, 2)) % 1; c = np.searchsorted(e, x, side='right') - 1; c = np.clip(c, 0, n - 1)
            dx = np.minimum(x - e[c], e[c + 1] - x); dy = np.minimum(y - np.floor(y), 1 - (y - np.floor(y))) / rows
            d = np.minimum(dx, dy); tv = rg.random(n); base = np.where(m, d, base); tone = np.where(m, tv[c], tone)
        edge = sm(gap * .4, gap * 1.8, base + .004 * pn(16, 16, seed + 8, 3)); idn = tone
    else:
        n = rows; g = (np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1).reshape(-1, 2) + .5); g = g + (rg.random(g.shape) - .5) * jitter; g[:, 0] += (g[:, 1].astype(int) % 2) * .5; pts = (g / n) % 1
        a, b, i = voro(pts, .03, seed, asp); edge = sm(gap * .3, gap * 1.6, b - a); idn = rg.random(len(pts))[i]
    soft = edge if block else sm(0, gap * 5.5, b - a) ** .75; f = pn(8, 8, seed + 20, 5, .6); h = soft * (.62 + .2 * idn) + .12 * edge + rough * .34 * f * edge
    t = np.array([C(c) for c in tones]); q = np.clip(idn * (len(t) - 1), 0, len(t) - 1.001); i0 = q.astype(int); col = t[i0] * (1 - (q - i0))[..., None] + t[i0 + 1] * (q - i0)[..., None]
    col = col * (1 + .28 * f + .10 * pn(40, 40, seed + 31, 2))[..., None]
    lich = sm(.18, .42, pn(6, 6, seed + 40, 4)) * edge; col = lerp(col, C('a9a886') * (1 + .2 * f[..., None]), lich * .38)
    mort = C(mortar) * (1 + .25 * pn(32, 32, seed + 50, 3))[..., None]; col = lerp(mort * .88, col, edge)
    return np.clip(col * light(blur(h, 1.8), .5)[..., None], 0, 1)
def rubble(): return stones(8, 11, .85, .021, ['8b8478', 'a39a88', '776f65', '978a72', '8d8d86'], '6d6353', 1.45)
def ashlar(): return stones(6, 23, 0, .012, ['a59c8a', 'b3aa96', '938b7c', 'a89a80', '9d9a90'], '7a705e', block=True, rough=.35)
def plaster():
    f = pn(3, 3, 5, 6, .6); c = lerp(np.ones((T, T, 3)) * C('d8ccb2'), C('b7a684'), sm(-.1, .5, f)); g = pn(40, 14, 9, 3); crack = np.abs(pn(4, 4, 77, 5, .6)); cr = sm(.018, .0, crack) * sm(0, .25, pn(3, 3, 78, 2))
    c = c * (1 + .09 * g + .05 * pn(80, 80, 12, 2))[..., None]; c = lerp(c, C('8b7a5c'), sm(.28, .5, pn(5, 5, 61, 4)) * .5); return np.clip(c * (1 - .5 * cr)[..., None] * light(f * .35 + g * .1, .8)[..., None], 0, 1)
def wood(planks, seed, a, b, dark, vertical=True, gapw=.012):
    rg = np.random.default_rng(seed); u = xx * planks if planks else xx; k = np.floor(u).astype(int) % max(planks, 1); e = np.minimum(u % 1, 1 - u % 1) / max(planks, 1)
    off = rg.random(max(planks, 1))[k]; tv = rg.random(max(planks, 1))[k]
    gr = pn(48, 3, seed, 4, .6); w = pn(6, 2, seed + 4, 3); ring = np.sin((xx * 22 + w * 3.2 + off * 9) * 2 * np.pi) * .5 + .5
    kn = np.zeros((T, T))
    for q in range(5):
        x, y = rg.random(2); dx = np.abs((xx - x + .5) % 1 - .5) * 3.0; dy = np.abs((yy - y + .5) % 1 - .5); kn = np.maximum(kn, sm(.05, .012, np.hypot(dx, dy)))
    c = lerp(np.ones((T, T, 3)) * C(a), C(b), np.clip(.5 + .7 * gr + .18 * (ring - .5) + (tv - .5) * .9, 0, 1)); c = lerp(c, C(dark), kn * .7); crk = sm(.32, .55, pn(64, 2, seed + 9, 2)); c = lerp(c, C(dark), crk * .55)
    h = gr * .4 - crk * .5; g = sm(.0, gapw, e) if planks else np.ones((T, T)); c = c * (.25 + .75 * g)[..., None]; h = h + g * .8
    return np.clip(c * light(blur(h, .8), .5)[..., None], 0, 1)
def planks(): return wood(5, 31, '8a6b4a', '5f4730', '2d2118')
def beam(): return wood(0, 41, '6d523a', '493524', '241a12')
def thatch():
    rg = np.random.default_rng(3); im = np.zeros((T, T)); col = np.ones((T, T, 3)) * C('5b4a2c'); rows = 5
    st = pn(120, 5, 3, 3, .7) + .5 * pn(64, 3, 4, 2); y = yy * rows + .22 * pn(9, 1, 6, 3) + .05 * pn(90, 1, 8, 1); fr = y % 1
    lay = sm(0, .12, fr) * (1 - .62 * sm(.55, 1, fr)); t = np.clip(.5 + st * 1.1, 0, 1); col = lerp(np.ones((T, T, 3)) * C('6b5733'), C('c4a66a'), t); col = lerp(col, C('8d8a5a'), sm(.1, .5, pn(4, 4, 15, 4)) * .55)
    return np.clip(col * (.42 + .75 * lay)[..., None] * (1 + .15 * pn(5, 5, 19, 3))[..., None] * light(blur(st * .5 + lay * .6, .7), .4)[..., None], 0, 1)
def shingle():
    rows, cols = 9, 7; y = yy * rows; r = np.floor(y).astype(int); x = xx * cols + (r % 2) * .5 + .06 * pn(8, 8, 2, 2); c_ = np.floor(x).astype(int) % cols; fx = x % 1; fy = y % 1
    rg = np.random.default_rng(8); tv = rg.random((rows, cols))[r % rows, c_]; edge = sm(0, .06, np.minimum(fx, 1 - fx)) * sm(0, .10 + .1 * tv, 1 - fy); g = pn(56, 6, 21, 3)
    col = lerp(np.ones((T, T, 3)) * C('5d5f66'), C('8b8578'), np.clip(tv + .4 * g, 0, 1)); col = lerp(col, C('6f7a4c'), sm(.12, .45, pn(5, 5, 25, 4)) * .55); h = edge * (.5 + .5 * fy)
    return np.clip(col * (.32 + .68 * edge)[..., None] * (.78 + .4 * fy)[..., None] * (1 + .2 * g)[..., None] * light(blur(h, .8), .8)[..., None], 0, 1)
def cobble(): return stones(9, 51, .6, .028, ['8a8275', '9b9283', '6f6a62', '84796a', '7b7c78'], '5a4c39', 1.0)
def cloth():
    w = np.sin(xx * 2 * np.pi * 96) * np.sin(yy * 2 * np.pi * 96); f = pn(4, 6, 71, 4); fold = pn(6, 1, 72, 3)
    return np.clip(np.ones((T, T, 3)) * .78 * (1 + .10 * w + .14 * f + .22 * fold)[..., None], 0, 1)
def bark():
    a = pn(18, 4, 81, 4, .6); r = 1 - np.abs(pn(14, 3, 82, 4, .55)) * 2.6; r = np.clip(r, -.6, 1); c = lerp(np.ones((T, T, 3)) * C('8a7763'), C('3b2e23'), sm(.1, .95, r)); c = c * (1 + .25 * a)[..., None]
    c = lerp(c, C('6e7a42'), sm(.1, .5, pn(5, 5, 83, 4)) * .6); return np.clip(c * light(blur(-r, 1), .5)[..., None], 0, 1)
def birch():
    f = pn(4, 24, 91, 4); c = lerp(np.ones((T, T, 3)) * C('d9d3c6'), C('a99f90'), sm(0, .6, f)); m = sm(.30, .42, pn(5, 26, 92, 3)); c = lerp(c, C('2f2823'), m * .9); m2 = sm(.34, .5, pn(3, 4, 93, 4)); return np.clip(lerp(c, C('55483c'), m2 * .7) * light(blur(f * .3 - m, 1), .4)[..., None], 0, 1)
def metal():
    f = pn(9, 9, 101, 5, .6); d = pn(12, 12, 102, 2); c = np.ones((T, T, 3)) * .62 * (1 + .25 * f + .16 * d)[..., None]; c = lerp(c, C('6fa08c'), sm(.12, .5, pn(5, 5, 103, 5, .6)) * .5); return np.clip(c * light(blur(d, 3), .55)[..., None], 0, 1)
def facets(n, seed, asp, warp=.05):
    rg = np.random.default_rng(seed); pts = rg.random((n, 2)); X = (xx + warp * pn(5, 5, seed + 1, 4)); Y = (yy + warp * pn(5, 5, seed + 2, 4)); P = np.concatenate([pts + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]); S = np.array([1, asp])
    d, i = cKDTree(P * S).query((np.dstack([X, Y]) * S).reshape(-1, 2), k=2); a, b, k = d[:, 0].reshape(T, T), d[:, 1].reshape(T, T), i[:, 0].reshape(T, T); q = P[k]; g = (rg.random((n, 2)) - .5)[k % n] * 2.; c = rg.random(n)[k % n]
    sc = np.sqrt(n); return ((X - q[..., 0]) * g[..., 0] + (Y - q[..., 1]) * g[..., 1]) * sc * .8 + (c - .5) * .6, (b - a) * sc, c
def rock():
    f1, e1, c1 = facets(16, 211, 1.7, .10); f2, e2, c2 = facets(95, 223, 1.4, .05); f3, e3, c3 = facets(620, 227, 1.2, .02); a = pn(6, 6, 112, 6, .62); cr1 = sm(.16, .0, e1); cr2 = sm(.12, 0, e2) * sm(-.1, .25, pn(4, 4, 119, 3)); st = pn(2, 11, 117, 4, .5)
    h = f1 * .62 + f2 * .34 + f3 * .10 + a * .35 + st * .3 - cr1 * .45 - cr2 * .25; h = blur(h, .7)
    c = lerp(np.ones((T, T, 3)) * C('8d887e'), C('b0a797'), np.clip(.5 + .55 * f1 + .5 * (c2 - .5) + .35 * a, 0, 1)); c = lerp(c, C('75716c'), sm(.1, .6, -st) * .55); c = lerp(c, C('a29c7a'), sm(.16, .42, pn(7, 7, 115, 5, .6)) * .55); c = lerp(c, C('6d5b48'), sm(.25, .5, pn(4, 4, 118, 5)) * .35)
    occ = np.clip(1 + (h - blur(h, 9)) * .9, .5, 1.25); return np.clip(c * (1 - .34 * cr1)[..., None] * (1 - .22 * cr2)[..., None] * occ[..., None] * light(h, .55)[..., None], 0, 1)
def dirt():
    f = pn(6, 6, 121, 6, .6); rg = np.random.default_rng(12); a, b, i = voro(rg.random((420, 2)), .01, 12); pe = sm(.012, .006, a) * (rg.random(420)[i] > .45); tv = rg.random(420)[i]
    c = lerp(np.ones((T, T, 3)) * C('7d664a'), C('57452f'), sm(-.3, .5, f)); c = lerp(c, lerp(np.ones((T, T, 3)) * C('8e8473'), C('a89c86'), tv), pe * .8); return np.clip(c * light(blur(f * .5 + pe * .6, 1), .9)[..., None], 0, 1)
def turf():
    rg = np.random.default_rng(13); im = Image.new('RGB', (T * 2, T * 2), (84, 96, 50)); d = ImageDraw.Draw(im)
    for k in range(9500):
        x, y = rg.random(2) * T * 2; an = rg.normal(-1.57, .6); l = rg.uniform(14, 40); g = rg.random(); t = k / 9500; c = tuple(int(v * (.55 + .55 * t)) for v in (128 + 40 * g, 142 + 18 * g, 74 + 14 * g)); ex, ey = x + np.cos(an) * l, y + np.sin(an) * l
        for ox in (-T*2, 0, T*2):
            for oy in (-T*2, 0, T*2):
                if -50 < x + ox < T*2 + 50 and -50 < y + oy < T*2 + 50: d.line([x + ox, y + oy, ex + ox, ey + oy], fill=c, width=int(rg.integers(2, 5)))
    c = np.asarray(im.resize((T, T), Image.LANCZOS)) / 255.; return np.clip(c * (1 + .22 * pn(4, 4, 14, 4))[..., None], 0, 1)
def sand():
    w = np.sin((yy * 13 + .55 * pn(3, 3, 131, 4)) * 2 * np.pi) * .5 + .5; f = pn(64, 64, 132, 2); c = lerp(np.ones((T, T, 3)) * C('c7b48e'), C('ad9870'), sm(.2, .9, w)); return np.clip(c * (1 + .13 * f + .1 * pn(5, 5, 133, 4))[..., None] * light(blur(w, 2.5) * .5, .5)[..., None], 0, 1)
TILES = [rubble, ashlar, plaster, planks, beam, thatch, shingle, cobble, cloth, bark, birch, metal, rock, dirt, turf, sand]
def run(i):
    global LAST_H; LAST_H = None; c = TILES[i](); h = LAST_H
    if h is None or i == 14: h = blur(c.mean(2), .8) * 2.2
    h = h - blur(h, 60); s = np.percentile(np.abs(h), 98) + 1e-6; return c, np.clip(.5 + h / s * .47, 0, 1)

# ---------------- foliage ----------------
def foliage():
    A = 2; S = 512 * A; atlas = Image.new('RGBA', (2048, 1024), (0, 0, 0, 0))
    def leafpoly(cx, cy, an, l, w, lob=0):
        p = []
        for s in (1, -1):
            for t in (np.linspace(0, 1, 12) if s == 1 else np.linspace(1, 0, 12)):
                q = np.sin(np.pi * t ** .8) * w * (1 + lob * .35 * np.sin(t * 19)); x = t * l; y = s * q; p.append((cx + x * np.cos(an) - y * np.sin(an), cy + x * np.sin(an) + y * np.cos(an)))
        return p
    def put(im, k): atlas.paste(im.resize((512, 512), Image.LANCZOS), ((k % 4) * 512, (k // 4) * 512))
    def new(): im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
    def tint(b, v, g=0): return (int(np.clip(b[0] * v + g * 18, 0, 255)), int(np.clip(b[1] * v + g * 10, 0, 255)), int(np.clip(b[2] * v, 0, 255)), 255)
    def cluster(seed, base, n, l0, w0, lob, twig, R=.40):
        rg = np.random.default_rng(seed); im, d = new()
        for q in range(9):
            a = rg.random() * 6.283; r = rg.uniform(.5, 1) * R * S; d.line([S/2, S/2, S/2 + np.cos(a) * r, S/2 + np.sin(a) * r], fill=twig, width=8)
        for k in range(n):
            t = k / n; r = R * S * np.sqrt(rg.random()) * (1.08 - .30 * t); a = rg.random() * 6.283; x = S/2 + np.cos(a) * r; y = S/2 + np.sin(a) * r; an = a + rg.normal(0, .8); l = l0 * S * rg.uniform(.7, 1.2); v = .50 + .62 * t + rg.normal(0, .07); c = tint(base, v, rg.normal(0, .7))
            d.polygon(leafpoly(x, y, an, l, w0 * l, lob), fill=c); d.line([x, y, x + np.cos(an) * l * .9, y + np.sin(an) * l * .9], fill=tint(base, v * .78), width=3)
        return im
    put(cluster(1, (124, 142, 62), 260, .125, .30, .5, (66, 50, 36, 255)), 0)                     # oak
    put(cluster(2, (158, 164, 74), 300, .075, .36, 0, (90, 78, 64, 255), .42), 1)                 # birch
    rg = np.random.default_rng(3); im, d = new()                                                  # fir bough
    for q in range(5):
        sx = S * .5 + (q - 2) * S * .02; an0 = -1.57 + (q - 2) * .42; L = S * (.86 - .13 * abs(q - 2)); 
        for t in np.linspace(.04, 1, 74):
            x = sx + np.cos(an0) * L * t; y = S * .96 + np.sin(an0) * L * t
            for s in (-1, 1):
                l = S * .105 * (1 - t * .62) * rg.uniform(.8, 1.15); a = an0 + s * rg.uniform(.6, .95); v = rg.uniform(.62, 1.16); d.line([x, y, x + np.cos(a) * l, y + np.sin(a) * l], fill=tint((74, 100, 66), v), width=7)
        d.line([sx, S * .96, sx + np.cos(an0) * L * .96, S * .96 + np.sin(an0) * L * .96], fill=(70, 54, 40, 255), width=8)
    put(im, 2)
    im, d = new()                                                                                 # bare twigs
    def br(x, y, a, l, w, n):
        x2, y2 = x + np.cos(a) * l, y + np.sin(a) * l; d.line([x, y, x2, y2], fill=tint((92, 78, 66), rg.uniform(.7, 1.1)), width=max(3, int(w)))
        if n > 0:
            for s in (-1, 1): br(x2, y2, a + s * rg.uniform(.25, .7), l * rg.uniform(.66, .84), w * .66, n - 1)
    br(S * .5, S * .98, -1.57, S * .24, 20, 6); put(im, 3)
    im, d = new()                                                                                 # fern
    for q in range(7):
        a0 = -1.57 + (q - 3) * .40; x, y = S * .5, S * .97; L = S * (.88 - abs(q - 3) * .07); a = a0
        for t in np.linspace(0, 1, 40):
            nx, ny = x + np.cos(a) * L / 40, y + np.sin(a) * L / 40; a += (q - 3) * .011; w = S * .115 * np.sin(np.pi * (t * .9 + .1)) ** .7
            for s in (-1, 1): d.polygon(leafpoly(nx, ny, a + s * 1.15, w, w * .17), fill=tint((104, 134, 58), .62 + .5 * t + rg.normal(0, .06)))
            x, y = nx, ny
    put(im, 4)
    def flowers(kind):
        im, d = new(); r2 = np.random.default_rng(40 + kind)
        for k in range(13 if kind != 2 else 9):
            x0 = S * .5 + r2.normal(0, S * .07); a = -1.57 + r2.normal(0, .26); L = S * r2.uniform(.55, .9); x1, y1 = x0 + np.cos(a) * L, S * .98 + np.sin(a) * L; d.line([x0, S * .98, x1, y1], fill=tint((96, 120, 58), r2.uniform(.7, 1.05)), width=8)
            for s in range(3): t = r2.uniform(.1, .6); d.polygon(leafpoly(x0 + (x1 - x0) * t, S * .98 + (y1 - S * .98) * t, a + r2.choice([-1, 1]) * .7, S * .12, S * .013), fill=tint((104, 130, 60), r2.uniform(.7, 1.1)))
            if kind == 0:                                                                          # ox-eye daisies
                for p in range(11): b = p / 11 * 6.283; d.polygon(leafpoly(x1, y1, b, S * .058, S * .011), fill=(246, 242, 228, 255))
                d.ellipse([x1 - 17, y1 - 17, x1 + 17, y1 + 17], fill=(226, 176, 60, 255))
            elif kind == 1:                                                                        # heather / lavender spikes
                for t in np.linspace(.42, 1, 24):
                    for s in (-1, 1): px, py = x0 + (x1 - x0) * t, S * .98 + (y1 - S * .98) * t; q = 13 * (1.2 - t * .7); px += s * r2.uniform(3, 13); v = r2.uniform(.72, 1.12); d.ellipse([px - q, py - q, px + q, py + q], fill=(int(178 * v), int(112 * v), int(178 * v), 255))
            elif kind == 2:                                                                        # poppies
                for p in range(5): b = p / 5 * 6.283 + r2.random(); q = 36; cx, cy = x1 + np.cos(b) * 24, y1 + np.sin(b) * 17; v = r2.uniform(.8, 1.1); d.ellipse([cx - q, cy - q * .8, cx + q, cy + q * .8], fill=(int(214 * v), int(62 * v), int(38 * v), 255))
                d.ellipse([x1 - 13, y1 - 11, x1 + 13, y1 + 11], fill=(42, 32, 34, 255))
        return im
    put(flowers(0), 5); put(flowers(1), 6); put(flowers(2), 7)
    a = np.asarray(atlas).astype(float) / 255; al = a[..., 3]; rgb = a[..., :3] * (al[..., None] > .02); w = (al > .5).astype(float)                    # bleed colour under edges
    acc = rgb * w[..., None]; ww = w.copy()
    for s in (2, 6, 18): b = np.dstack([gaussian_filter(rgb[..., c] * w, s) for c in range(3)]); bw = gaussian_filter(w, s); m = (ww < .01) & (bw > 1e-3); acc[m] = (b[m] / bw[m][:, None]); ww[m] = 1
    acc[ww < .01] = [.4, .45, .22]
    Image.fromarray((np.dstack([np.clip(acc, 0, 1), al]) * 255).astype(np.uint8), 'RGBA').save('assets/leaves.webp', quality=84, alpha_quality=80, exact=True, method=6); atlas.save(OUT + '/leaves.png')
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        fl = ex.submit(foliage); tiles = list(ex.map(run, range(16))); fl.result()
    at = np.zeros((2048, 2048, 3)); ht = np.zeros((2048, 2048)); av = []
    for i, (t, hh) in enumerate(tiles): ht[(i // 4) * T:(i // 4 + 1) * T, (i % 4) * T:(i % 4 + 1) * T] = hh; at[(i // 4) * T:(i // 4 + 1) * T, (i % 4) * T:(i % 4 + 1) * T] = t; av.append([round(float(v), 3) for v in t.mean((0, 1))])
    Image.fromarray((at * 255).astype(np.uint8)).save('assets/mats.webp', quality=80, method=6); Image.fromarray((at * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(OUT + '/mats.png')
    Image.fromarray((ht * 255).astype(np.uint8)).save('assets/hgts.webp', quality=72, method=6); Image.fromarray((ht * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(OUT + '/hgts.png')
    open('assets/matavg.json', 'w').write(str(av)); print(os.path.getsize('assets/mats.webp'), os.path.getsize('assets/leaves.webp'))
