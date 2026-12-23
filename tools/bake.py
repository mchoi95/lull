"""Bakes the Isle of Lull: height, masks, macro colour. Output: assets/world.bin + previews."""
import json, sys, zlib, struct, numpy as np
from numba import njit, prange
from scipy.ndimage import gaussian_filter1d, gaussian_filter, distance_transform_edt, map_coordinates
from PIL import Image
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/867301911034/scratchpad/bake'
import os; os.makedirs(OUT, exist_ok=True)
L = json.load(open('assets/layout.json')); S = L['size']; N = L['n']; B = L['body']; P = L['places']
cell = S / N
ax = (np.arange(N) + 0.5) * cell - S / 2
X, Z = np.meshgrid(ax, ax)   # row = z, col = x
def ix(v): return (v + S / 2) / cell - 0.5

# ---------- noise ----------
@njit(cache=True)
def h2(ix, iz, s):
    n = (ix * 374761393 + iz * 668265263 + s * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0
@njit(parallel=True, cache=True)
def vnoise(X, Z, f, s):
    out = np.empty(X.shape)
    for j in prange(X.shape[0]):
        for i in range(X.shape[1]):
            x = X[j, i] * f; z = Z[j, i] * f
            x0 = int(np.floor(x)); z0 = int(np.floor(z)); fx = x - x0; fz = z - z0
            def g(a, b, dx, dz):
                an = h2(a, b, s) * 6.2831853
                return np.cos(an) * dx + np.sin(an) * dz
            u = fx*fx*fx*(fx*(fx*6-15)+10); v = fz*fz*fz*(fz*(fz*6-15)+10)
            a = g(x0, z0, fx, fz); b = g(x0+1, z0, fx-1, fz); c = g(x0, z0+1, fx, fz-1); d = g(x0+1, z0+1, fx-1, fz-1)
            out[j, i] = (a*(1-u)+b*u)*(1-v) + (c*(1-u)+d*u)*v
    return out * 1.41
def fbm(X, Z, f, o, s, gain=.5):
    r = 0; a = 1; t = 0
    for k in range(o): r = r + a * vnoise(X, Z, f * 2.03**k, s + k * 7); t += a; a *= gain
    return r / t
def ridged(X, Z, f, o, s):
    r = 0; a = 1; t = 0; w = 1
    for k in range(o):
        n = 1 - np.abs(vnoise(X, Z, f * 2.07**k, s + k * 11)); n = n * n * w; w = np.clip(n * 1.6, 0, 1)
        r = r + n * a; t += a; a *= .5
    return r / t
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def smax(a, b, k): h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return b + (a - b) * h + k * h * (1 - h)
def smin(a, b, k): return -smax(-a, -b, k)

# gentle warp so nothing looks drawn with a compass
wx = X + 16 * fbm(X, Z, .006, 3, 3) + 5 * fbm(X, Z, .025, 2, 5)
wz = Z + 16 * fbm(X, Z, .006, 3, 13) + 5 * fbm(X, Z, .025, 2, 17)
def cap(A, B_, X=wx, Z=wz):
    ax_, az = A; bx, bz = B_; dx, dz = bx - ax_, bz - az
    t = np.clip(((X - ax_) * dx + (Z - az) * dz) / (dx*dx + dz*dz), 0, 1)
    return np.hypot(X - ax_ - t * dx, Z - az - t * dz), t
def ridge(A, B_, ra, rb, ha, hb, p=1.35, back=None):
    d, t = cap(A, B_); r = ra + (rb - ra) * t; h = ha + (hb - ha) * t
    q = np.clip(1 - (d / r)**2, 0, 1)
    return h * q**p
def dome(c, rx, rz, h, p=1.3, X=wx, Z=wz):
    d2 = ((X - c[0]) / rx)**2 + ((Z - c[1]) / rz)**2
    return h * np.clip(1 - d2, 0, 1)**p

# ---------- coastline (signed: + inside) ----------
hd = B['head']
def capf(A, B_, r): return r - cap(A, B_)[0]
def ell(c, rx, rz): return (1 - np.sqrt(((wx - c[0]) / rx)**2 + ((wz - c[1]) / rz)**2)) * min(rx, rz)
land = ell(hd['c'], hd['r'][0] + 14, hd['r'][1] + 18)
parts = [ell([-460, -170], 158, 108), capf(B['nape'], B['shoulder'], 118), capf(B['shoulder'], B['chest'], 122),
         capf(B['chest'], B['waist'], 108), capf(B['waist'], B['hip'], 116), capf(B['shoulder'], [-110, 120], 92),
         capf([-110, 100], B['elbow'], 62), capf(B['elbow'], [-190, 272], 40), capf([-190, 272], B['wrist'], 30), capf(B['wrist'], B['palm'], 26),
         ell(B['palm'], 64, 54), capf(B['hip'], B['knee'], 84), capf(B['knee'], B['ankle'], 58), capf(B['ankle'], B['toe'], 48),
         ell([20, 110], 130, 122), ell([-185, 120], 78, 96), ell([300, 80], 130, 110), ell([395, -70], 100, 96), ell([500, 262], 42, 40), ell([-402, 104], 54, 54), ell([-236, 178], 34, 34), ell([388, -150], 40, 36), ell([40, 60], 150, 120)]
for q in parts: land = smax(land, q, 22)
land = land + 7 * fbm(X, Z, .018, 3, 41) + 2.5 * fbm(X, Z, .07, 2, 43)
# harbour bite in the crook, and the cove below the face
land = smin(land, np.hypot((wx + 300) / 1.15, (wz - 205)) - 46, 14)
land = smin(land, np.hypot((wx + 318) / 1.0, (wz - 252)) - 40, 14)

# ---------- body mass ----------
base = 2.6 + 11 * sm(6, 70, land) + 3.5 * fbm(X, Z, .012, 3, 21)
h = base
def add(q, k=16):
    global h; h = smax(h, q, k)
add(dome(hd['c'], hd['r'][0], hd['r'][1], 66, .8))
add(dome([-468, -178], 165, 110, 40, .9))
add(ridge(B['nape'], [-250, -96], 88, 100, 52, 74))
sx_, sz_ = B['shoulder']; dm_ = np.hypot((wx - sx_) / 1.08, wz - sz_); ang_ = np.arctan2(wz - sz_, wx - sx_)
spur = .5 + .5 * np.cos(ang_ * 5 + 1.1 + dm_ * .012 + 1.6 * fbm(X, Z, .009, 2, 63)); spur2 = .5 + .5 * np.cos(ang_ * 11 + .4 + dm_ * .03)
rad_ = 128 + 44 * spur + 14 * spur2
add(196 * np.clip(1 - dm_ / rad_, 0, 1) ** 1.12 + 8 * np.exp(-(dm_ / 26) ** 2), 14)
add(ridge(B['shoulder'], B['chest'], 128, 118, 118, 96), 22)
add(ridge(B['chest'], B['waist'], 118, 98, 96, 66), 22)
add(ridge(B['waist'], B['hip'], 98, 122, 64, 104), 22)
add(dome(B['hip'], 132, 124, 112, 1.1), 24)
add(ridge(B['shoulder'], [-118, 90], 92, 62, 110, 40), 18)       # upper arm
add(ridge([-118, 90], B['elbow'], 60, 54, 38, 42), 14)
add(ridge(B['elbow'], [-190, 272], 48, 38, 42, 27), 10)          # forearm = Longarm
add(ridge([-190, 272], B['wrist'], 38, 28, 26, 17), 8)
add(ridge(B['wrist'], [-292, 334], 26, 34, 15, 4), 6)
add(ridge(B['hip'], B['knee'], 100, 68, 100, 66), 20)
add(dome(B['knee'], 80, 74, 72, 1.0), 14)
add(ridge(B['knee'], B['ankle'], 60, 46, 58, 30), 12)            # shin
add(ridge(B['ankle'], B['toe'], 46, 44, 28, 34), 10)
add(dome(B['toe'], 44, 42, 40, .8), 8)
add(dome([395, -70], 110, 100, 34, 1.0), 14)
add(dome([-398, 96], 46, 58, 40, .9), 12)                        # the nose
# brow: a long ridge over the lake
brow_d, brow_t = cap([-505, -22], [-352, -14]); add((62 + 7*np.sin(brow_t*3.14)) * np.clip(1 - (brow_d / 40)**2, 0, 1)**.8, 12)

# ---------- texture of the land ----------
mass = sm(18, 90, h)
hills = fbm(X, Z, .02, 4, 71)
h += hills * (3 + 10 * mass) * sm(4, 40, land)
rg = ridged(wx, wz, .011, 5, 91)
rg2 = ridged(wx + 40, wz, .021, 5, 95)
h += ((rg - .5) * 46 + (rg2 - .5) * 20) * sm(46, 120, h) * sm(14, 60, land) * (1 - .6 * sm(14, 0, np.hypot(X + 180, Z + 122)))
h += (rg2 - .5) * 13 * sm(24, 60, h) * sm(10, 40, land) * (1 - sm(46, 120, h))
# hair: combed parallel grooves sweeping back off the head
hairA = np.arctan2(wz + 60, wx + 430)
hr = np.hypot(wx + 430, wz + 60)
hair_mask = sm(0, 40, ell([-468, -186], 158, 98))
strand = np.sin((hairA * 26) + hr * .035 + 2.2 * fbm(X, Z, .012, 2, 55))
h += hair_mask * (strand * 2.3 + .7 * np.sin(hairA * 61 + hr * .06))
# ribs: long curved corrugations down the chest
ribu = (wx + 8 + (wz + 130) * .24)
rib_mask = sm(-150, -120, wx) * sm(75, 45, wx) * sm(-205, -170, wz) * sm(10, -40, wz)
h += rib_mask * (np.cos(ribu / 31 * 2 * np.pi) * 7.5)

# ---------- shore profile ----------
north = sm(-120, -190, Z) * .9 + sm(420, 470, X) * .4
steep = np.clip(north, 0, 1)
wid = 34 * (1 - steep) + 9 * steep
coast = sm(0, 1, np.clip(land / wid, 0, 1))
seabed = -3 - 30 * sm(0, 150, -land) + 2.5 * fbm(X, Z, .03, 3, 61)
h = np.where(land > 0, seabed * 0 + (-1.6) * (1 - coast) + h * coast, np.maximum(seabed * sm(0, 40, -land) - 1.6, -36))
cl = sm(.2, .9, fbm(X, Z, .03, 3, 201) + .5)

@njit(cache=True)
def talus(h, it, lim, k):
    N = h.shape[0]
    for q in range(it):
        for j in range(1, N - 1):
            for i in range(1, N - 1):
                if h[j, i] < 2: continue
                bd = 0.; bj = 0; bi = 0
                for a in range(-1, 2):
                    for b in range(-1, 2):
                        if a == 0 and b == 0: continue
                        d = (h[j, i] - h[j + a, i + b]) / (1.414 if a and b else 1.)
                        if d > bd: bd = d; bj = a; bi = b
                L_ = lim[j, i]
                if bd > L_: m = (bd - L_) * k; h[j, i] -= m; h[j + bj, i + bi] += m
    return h
# ---------- hydraulic erosion ----------
@njit(cache=True)
def erode(h, n, seed, keep):
    N = h.shape[0]; np.random.seed(seed); flow = np.zeros_like(h)
    for k in range(n):
        x = np.random.random() * (N - 3) + 1; z = np.random.random() * (N - 3) + 1
        if h[int(z), int(x)] < .5: continue
        dx = 0.; dz = 0.; sp = 1.; w = 1.; s = 0.
        for it in range(64):
            i = int(x); j = int(z); u = x - i; v = z - j
            if i < 1 or j < 1 or i > N - 3 or j > N - 3: break
            a = h[j, i]; b = h[j, i+1]; c = h[j+1, i]; d = h[j+1, i+1]
            gx = (b - a) * (1 - v) + (d - c) * v; gz = (c - a) * (1 - u) + (d - b) * u
            h0 = a*(1-u)*(1-v) + b*u*(1-v) + c*(1-u)*v + d*u*v
            dx = dx * .3 - gx * .7; dz = dz * .3 - gz * .7; l = (dx*dx + dz*dz)**.5
            if l < 1e-6: break
            dx /= l; dz /= l; x += dx; z += dz
            i2 = int(x); j2 = int(z)
            if i2 < 1 or j2 < 1 or i2 > N - 3 or j2 > N - 3: break
            u2 = x - i2; v2 = z - j2
            h1 = h[j2,i2]*(1-u2)*(1-v2) + h[j2,i2+1]*u2*(1-v2) + h[j2+1,i2]*(1-u2)*v2 + h[j2+1,i2+1]*u2*v2
            dh = h1 - h0
            flow[j, i] += w
            cap_ = max(-dh, .01) * sp * w * 1.5
            if s > cap_ or dh > 0:
                am = min(dh, s) if dh > 0 else (s - cap_) * .3
                s -= am
                h[j,i] += am*(1-u)*(1-v); h[j,i+1] += am*u*(1-v); h[j+1,i] += am*(1-u)*v; h[j+1,i+1] += am*u*v
            else:
                am = min((cap_ - s) * .16, -dh) * keep[j, i]
                s += am
                for jj in range(-1, 3):
                    for ii in range(-1, 3):
                        q = max(0., 1.9 - ((ii - u)**2 + (jj - v)**2)**.5)
                        if 0 <= j+jj < N and 0 <= i+ii < N: h[j+jj, i+ii] -= am * q * .118
            sp = max(.1, (max(0., sp*sp - dh * 1.2))**.5); sp = min(sp, 6.); w *= .985
            if h1 < 0: break
    return flow
keep = 1 - .55 * hair_mask
lim_ = cell * (1.0 + .55 * fbm(X, Z, .02, 3, 88) + .5 * sm(.55, .8, rg2) + 1.6 * north * sm(60, 10, land)); h = talus(h, 45, lim_, .45); h0_ = h.copy(); flow = erode(h, 420000, 7, keep)
flow = np.log1p(gaussian_filter(flow, .7)); flow /= np.percentile(flow, 99.7); flow = np.clip(flow, 0, 1)
er = sm(8, 60, h0_); h = h * .6 + gaussian_filter(h, 1.1) * .4; h = h0_ + (h - h0_) * (.35 + .4 * er)

# ---------- hand-placed features ----------
WN = fbm(X, Z, .045, 3, 881)
def disc(c, r0, r1, w=5.0): return sm(r1, r0, np.hypot(X - c[0], Z - c[1]) + WN * w * min(1, (r1 - r0) / 8))
def hat(c):
    return map_coordinates(h, [[ix(c[1])], [ix(c[0])]], order=1)[0]
def pad(c, r, blend, y=None):
    global h
    y = hat(c) if y is None else y; m = disc(c, r, r + blend); h = h * (1 - m) + y * m; return y
info = {}
# The Rosary: twelve round hills, evenly spaced. No mason made them.
ros = []
for k in range(12):
    t = k / 11; x = -285 + t * 600; z = -196 - 34 * np.sin(np.pi * t) ** .8 + 6 * np.sin(t * 9)
    y0 = hat([x, z]); d = np.hypot(X - x, Z - z); r = 19 - 4 * abs(t - .5)
    bump = (np.clip(1 - (d / r)**2, 0, 1))**.62 * (13 - 5 * abs(t - .5))
    m = disc([x, z], r * .8, r * 1.6)
    h = h * (1 - m) + (gaussian_filter(h, 5)) * m + bump
    ros.append([round(x, 1), round(z, 1)])
info['rosary'] = ros
# Lidmere: the closed eye. crescent, lower lid bowed south
ex = (X + 438) / 74; lid = 18 + 22 * (1 - ex**2)          # lower shoreline z
upper = 2 + 8 * (1 - ex**2)
inside = np.minimum(lid - Z, Z - (upper - 6)); inside = np.where(np.abs(ex) < 1, inside, -20)
inside = np.minimum(inside, (1 - np.abs(ex)) * 60)
LY = 44.0
m = sm(-13, 0, inside + 2 * fbm(X, Z, .06, 2, 77)); h = h * (1 - m) + smin(h, np.full_like(h, LY + 1.4), 3) * m
# lake floor: one smooth swollen curve, like a lid over something round
floor = LY - 1.2 - 7.5 * sm(0, 15, inside) + 5.2 * np.clip(1 - ((X + 438) / 56)**2 - ((Z - 22) / 15)**2, 0, 1)**.7
m = sm(0, 5, inside); h = h * (1 - m) + floor * m
# rim so the lake holds
rimd = np.abs(inside + 6); rim = sm(7, 0, rimd) * (np.abs(ex) < 1.12); h = np.maximum(h, np.where(rim > .3, LY + .9, -99))
# Tearfall notch: from the outer corner of the eye, down the cheek to the bay
info['lidmereY'] = LY
def carve(pts, w, depth, ys=None, blend=5):
    """carve a stream/road bed along a polyline; ys sets absolute heights"""
    global h
    pts = np.array(pts, float); seg = np.hypot(*np.diff(pts, axis=0).T); cum = np.r_[0, np.cumsum(seg)]
    bestd = np.full(X.shape, 1e9); bt = np.zeros(X.shape)
    polydist(X, Z, pts, cum, bestd, bt)
    return bestd, bt, cum
@njit(parallel=True, cache=True)
def polydist(X, Z, pts, cum, bestd, bt):
    for j in prange(X.shape[0]):
        for i in range(X.shape[1]):
            x = X[j, i]; z = Z[j, i]; bd = 1e18; b = 0.
            for k in range(len(pts) - 1):
                ax_ = pts[k, 0]; az = pts[k, 1]; dx = pts[k+1, 0] - ax_; dz = pts[k+1, 1] - az
                l2 = dx*dx + dz*dz + 1e-9; t = ((x - ax_) * dx + (z - az) * dz) / l2; t = min(1., max(0., t))
                d = (x - ax_ - t*dx)**2 + (z - az - t*dz)**2
                if d < bd: bd = d; b = cum[k] + t * l2**.5
            bestd[j, i] = bd**.5; bt[j, i] = b
def spline(pts, n=14):
    pts = np.array(pts, float); q = np.vstack([2*pts[0]-pts[1], pts, 2*pts[-1]-pts[-2]]); out = []
    for i in range(1, len(q) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            p0, p1, p2, p3 = q[i-1], q[i], q[i+1], q[i+2]
            out.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    out.append(pts[-1]); return np.array(out)
def sample(A, pts): return map_coordinates(A, [ix(pts[:,1]), ix(pts[:,0])], order=1)
streams = {}
def stream(name, pts, w, mind=.7):
    global h
    sp = spline(pts, 10); y = sample(h, sp); y = np.minimum.accumulate(gaussian_filter(y, 2)) - mind; y = np.maximum(y, -1.2)
    d, s, cum = carve(sp, w, 0); yy = np.interp(s, cum, y)
    m = sm(w * 2.6, w * .8, d); h = np.where(m > 0, h * (1 - m) + np.minimum(h, yy) * m, h)
    streams[name] = [[round(float(a), 2), round(float(b), 2), round(float(c) + .38, 2)] for (a, b), c in zip(sp, y)]
    return d
sd1 = stream('tear', [[-368, 28], [-352, 44], [-345, 66], [-338, 92], [-330, 118], [-318, 150]], 3.0, 1.0)
sd2 = stream('nan', [[64, -84], [60, -58], [68, -8], [60, 40], [44, 84], [40, 126], [22, 170], [16, 206], [22, 250]], 2.4, .9)
sd3 = stream('fenrun', [[262, 10], [286, 48], [318, 78], [360, 84], [404, 62], [446, 52]], 2.6, .5)
# Ribgate: a ravine torn through the chest
rd, rs, rc = carve(spline([[-34, -196], [-30, -150], [-20, -110], [-24, -70], [-14, -34], [6, 0]]), 0, 0)
ry = np.interp(rs, [0, rc[-1]*.25, rc[-1]*.75, rc[-1]], [34, 26, 17, 12]); rw = np.interp(rs, [0, rc[-1]*.3, rc[-1]*.7, rc[-1]], [9, 15, 17, 14])
m = sm(rw + 11, rw, rd + 3 * fbm(X, Z, .05, 2, 31)); h = np.where(h > ry, h * (1 - m) + ry * m, h)
info['ribgate'] = [[round(float(a),1), round(float(b),1)] for a, b in spline([[-34, -196], [-30, -150], [-20, -110], [-24, -70], [-14, -34], [6, 0]], 6)]
# The Button: a deep round hollow with a knot of stone in the centre
c = P['button']['p']; WN *= 0; pad(c, 30, 16); d = np.hypot(X - c[0], Z - c[1]); by = hat(c)
h = h - 12 * sm(27, 13, d) + 1.6 * np.exp(-((d - 30) / 5)**2)
WN = fbm(X, Z, .045, 3, 881)
# The Whorl: spiral hollow (the ear)
c = P['whorl']['p']; pad(c, 24, 14); d = np.hypot(X - c[0], Z - c[1]); a = np.arctan2(Z - c[1], X - c[0])
sp_ = np.cos(a + d * .52); h = h + sm(26, 20, d) * (sp_ * 1.9 - 7 * sm(24, 2, d))
# Sighing hole ledge
pad(P['sigh']['p'], 9, 9, 3.2)
# palm of the hand
c = P['tithing']['p']; d = np.hypot((X - c[0]) / 1.1, Z - c[1]); m = sm(52, 34, d); h = h * (1 - m) + (1.0 + 1.3 * sm(6, 40, d) + .25 * fbm(X, Z, .08, 2, 9)) * m
# creases across the palm (heart line, head line)
for (A, B_) in (([-345, 330], [-290, 362]), ([-338, 352], [-296, 330])):
    dd, tt = cap(A, B_, X + 3*np.sin(Z*.2), Z + 4*np.sin(X*.11)); h -= .55 * np.exp(-(dd / 1.8)**2)

# terraces / pads for buildings
pads = {'chapel': (15, 9, None), 'harbour': (13, 10, 2.1), 'elbowgate': (9, 7, None), 'hob': (15, 10, None), 'hermit': (17, 11, 190), 'quarry': (18, 12, None),
        'well': (15, 9, None), 'watermill': (12, 9, None), 'fold': (13, 9, None), 'kneller': (13, 9, None), 'keep': (36, 26, None), 'stilts': (7, 8, 3.2),
        'sole': (14, 9, None), 'seat': (17, 12, None), 'wreck': (12, 10, 1.2), 'pulse': (8, 6, None), 'nape': (10, 9, None)}
for k, (r, b, y) in pads.items(): info.setdefault('pad', {})[k] = round(float(pad(P[k]['p'], r, b, y)), 2)
# village shelf: terraces stepping down to the harbour
c = [-196, 146]; tv = 4.2 + 12 * sm(-240, -150, X) + 4.5 * sm(150, 95, Z)
m = sm(66, 44, np.hypot((X - c[0]) / .92, (Z - c[1]) / 1.12)) * sm(4, 16, land); h = h * (1 - m) + (tv + .5 * fbm(X, Z, .05, 2, 19)) * m
pad(P['chapel']['p'], 15, 9)
info['pad']['chapel'] = round(float(hat(P['chapel']['p'])), 2)
pad(P['harbour']['p'], 11, 9, 2.1)
# fen: flat drowned ground
m = sm(1.7, .55, np.hypot((X - 318) / 70, (Z - 80) / 56) + .14 * WN); fenh = 3.0 + 1.1 * fbm(X, Z, .05, 3, 23) * 1.6; h = h * (1 - m) + fenh * m
info['fenY'] = 3.05
pad(P['stilts']['p'], 6, 7, 3.6); info['pad']['stilts'] = 3.6

# ---------- roads ----------
roads = {
 'landing': ([[-306, 338], [-268, 318], [-232, 296], [-196, 272], [-160, 246], [-140, 218], [-158, 190], [-186, 168]], 2.3),
 'high':    ([[-186, 168], [-190, 140], [-182, 112], [-176, 70], [-200, 40], [-240, 8], [-278, -30], [-312, -60]], 2.0),
 'browe':   ([[-312, -60], [-344, -44], [-372, -34], [-398, -26], [-430, -34], [-470, -44], [-498, -54]], 1.6),
 'tress':   ([[-312, -60], [-338, -92], [-372, -124], [-404, -150], [-436, -186], [-462, -208]], 1.5),
 'fell':    ([[-312, -60], [-290, -96], [-256, -84], [-232, -58], [-206, -62], [-214, -92], [-226, -124], [-208, -150], [-184, -148], [-164, -138], [-172, -126]], 1.5),
 'arm':     ([[-186, 168], [-160, 150], [-132, 128], [-104, 110], [-72, 118], [-34, 128], [2, 120], [36, 118]], 2.0),
 'lap':     ([[36, 118], [20, 84], [4, 50], [-20, 20], [-52, -4], [-80, -16]], 1.7),
 'ribs':    ([[4, 50], [10, 18], [2, -8], [-16, -40], [-23, -80], [-22, -112]], 1.6),
 'belly':   ([[36, 118], [70, 84], [96, 44], [106, 14], [104, -4]], 1.6),
 'keep':    ([[106, 14], [140, -4], [168, -34], [200, -40], [214, -66], [226, -82], [248, -86]], 1.9),
 'knee':    ([[36, 118], [70, 142], [100, 158], [112, 186], [128, 210], [140, 212]], 1.7),
 'shin':    ([[140, 212], [170, 226], [214, 214], [262, 226], [312, 214], [362, 222], [408, 218], [452, 236], [488, 256]], 1.7),
 'fenway':  ([[214, 214], [236, 176], [262, 138], [286, 110], [314, 98]], 1.3),
 'seat':    ([[266, -72], [269, -50], [286, -38], [263, -24], [286, -9], [266, 6], [298, 8], [330, -10], [366, -36], [400, -62]], 1.5),
 'wreck':   ([[400, -62], [399, -90], [392, -116], [386, -134], [388, -150], [390, -160]], 1.3),
 'redway':  ([[4, 50], [28, 22], [34, -10], [40, -44]], 1.5),
 'sands':   ([[36, 118], [18, 160], [4, 196], [14, 232]], 1.5),
 'fold':    ([[-34, 128], [-32, 146]], 1.4),
 'sighing': ([[-344, -44], [-372, -30], [-372, 0], [-366, 34], [-374, 70], [-386, 104], [-396, 122], [-403, 132]], 1.2),
 'rosary':  ([[-22, -112], [2, -140], [10, -176], [14, -206]], 1.3),
}
road = np.zeros_like(h); rlist = {}
for k, (pts, w) in roads.items():
    sp = spline(pts, 12); y = sample(gaussian_filter(h, 1.5), sp); y0 = y.copy(); y = np.maximum(gaussian_filter(y, 5, mode='nearest'), 1.0)
    d, s, cum = carve(sp, w, 0)
    # no road on Lull is steeper than a tired pilgrim: fit the nearest profile whose grade never passes G, both ends held
    G = .66; D = np.abs(cum[:, None] - cum[None, :]); y[0], y[-1] = y0[0], y0[-1]; lo_ = (y[None, :] - G * D).max(1); hi_ = (y[None, :] + G * D).min(1); q = (lo_ + hi_) / 2; q += np.interp(cum, [0, cum[-1]], [y[0] - q[0], y[-1] - q[-1]]); y = gaussian_filter1d(q, 1.6, mode='nearest')
    gr = np.abs(np.diff(y) / np.maximum(np.diff(cum), .01)).max(); print('road', k, 'grade %.2f' % gr)
    yy = np.interp(s, cum, y); wv = w * (1 + .25 * fbm(X, Z, .06, 2, 5))
    m = sm(w + 5.5 + .8 * np.clip(np.abs(yy - h) - 2, 0, 14), w * .9, d); h = h * (1 - m * .9) + (yy - .12) * m * .9
    road = np.maximum(road, sm(wv + 1.3, wv * .45, d + .9 * fbm(X, Z, .22, 2, 99)))
    rlist[k] = [[round(float(a), 1), round(float(b), 1)] for a, b in sp[::3]] + [[round(float(sp[-1][0]), 1), round(float(sp[-1][1]), 1)]]
pad(P['keep']['p'], 29, 8, info['pad']['keep'])
# village lanes & square
for c, r in (([-190, 150], 13), ([-238, 184], 9), ([-306, 338], 5)): road = np.maximum(road, sm(r + 3, r - 2, np.hypot(X - c[0], Z - c[1]) + 2.2 * fbm(X, Z, .15, 2, 8)))
for A, B_ in (([-190, 150], [-238, 182]), ([-190, 150], [-172, 98]), ([-190, 150], [-222, 116]), ([-190, 150], [-168, 206])):
    d, _ = cap(A, B_, X + 2*np.sin(Z*.1), Z + 2*np.sin(X*.1)); road = np.maximum(road, sm(2.8, 1.2, d + .8 * fbm(X, Z, .2, 2, 4)))
h = h * .8 + gaussian_filter(h, .7) * .2

# ---------- derived ----------
gx = np.gradient(h, cell, axis=1); gz = np.gradient(h, cell, axis=0); slope = np.hypot(gx, gz)
ny = 1 / np.sqrt(1 + slope**2)
def ao_of(h):
    a = np.zeros_like(h)
    for s, w in ((1.5, .30), (4, .30), (11, .24), (28, .16)):
        a += w * np.clip((gaussian_filter(h, s) - h) / (s * cell * .42), -1, 1)
    return np.clip(1 - .85 * np.clip(a, 0, 1) + .12 * np.clip(-a, 0, 1), 0, 1.0)
ao = ao_of(h)
wet = np.zeros_like(h)
for d in (sd1, sd2, sd3): wet = np.maximum(wet, sm(9, 2, d))
fenm = sm(1.15, .7, np.hypot((X - 318) / 70, (Z - 80) / 56)); wet = np.maximum(wet, fenm)
snow = sm(126, 160, h + 22 * fbm(X, Z, .02, 4, 301)) * sm(.52, .74, ny)
warm = disc([-228, -122], 6, 16); snow *= 1 - warm                     # the snow will not settle in the armpit
rock = np.clip(sm(.80, .66, ny + .05 * fbm(X, Z, .08, 3, 401)) + .8 * sm(100, 135, h) * sm(.93, .78, ny), 0, 1)
sand = sm(3.4, 1.5, h + 1.2 * fbm(X, Z, .05, 2, 501)) * (1 - rock) * (1 - fenm)
sand = np.maximum(sand, disc(P['tithing']['p'], 42, 56) * sm(5, 3, h) * (1 - rock))
road = road * (1 - .85 * sm(64, 42, np.hypot(X - P['tithing']['p'][0], Z - P['tithing']['p'][1])))   # feet leave no lane in sand
grass = np.clip(1 - rock * 1.25 - snow * 1.3 - sand * 1.3 - road * 1.15, 0, 1) * (h > .8)
grass *= sm(-.75, -.2, fbm(X, Z, .035, 3, 611) + .15)
lakefl = (inside > -1) & (h < LY + .5); grass[lakefl] = 0
forest = np.zeros_like(h)
tressm = np.clip(sm(0, 30, ell([-468, -184], 160, 100)), 0, 1)
forest = np.maximum(forest, tressm)
np.savez(OUT + '/dbg.npz', h=h, land=land)

# macro colour, painted by hand-tuned biome logic (linear-ish sRGB values)
def C(hx): return np.array([int(hx[i:i+2], 16) for i in (0, 2, 4)], float) / 255
n1 = fbm(X, Z, .013, 4, 701); n2 = fbm(X, Z, .06, 3, 711); n3 = fbm(X, Z, .2, 2, 721)
col = C('6d7a34')[None, None] * np.ones((N, N, 1))
def mix(c, m): 
    global col; m = np.clip(m, 0, 1)[..., None]; col = col * (1 - m) + (C(c) if isinstance(c, str) else c) * m
mix('8a8a3e', sm(-.1, .5, n1)); mix('4f6a30', sm(0, .55, -n1)); mix('a39a4c', sm(.15, .6, n2) * .55); mix('5d7434', sm(.2, .6, -n2) * .5)
lapm = sm(1.1, .5, np.hypot((X - 20) / 150, (Z - 110) / 140)); mix('7f8f3a', lapm * .6); mix('b0a453', lapm * sm(.0, .5, n1 + n2 * .5) * .55)
mix('7c6a4a', sm(46, 90, h) * .45); mix('7a4f5c', sm(40, 80, h) * sm(0.05, .45, n1 * .6 + n2 * .7) * .75 * (1 - tressm))   # heather on the heights
mix('3f4a2a', tressm * .8); mix('5a4630', tressm * sm(0, .5, n2) * .6)
mix('4c5a34', wet * .5); mix('5c5a30', fenm * .7); mix('3f4b34', fenm * sm(0, .5, n2) * .7)
seat = sm(1.1, .4, np.hypot((X - 400) / 110, (Z + 70) / 100)); mix('86603f', seat * .4 * sm(-.3, .4, n1 + n2)); mix('74506a', seat * .5 * sm(0, .5, n2))
mix('958c7c', rock * (.88)); mix('77706a', rock * sm(0, .5, n2) * .55); mix('ab9672', rock * sm(.0, .5, -n1) * .5); mix('6d7352', rock * sm(.1, .5, n3 * .5 + n2) * .4 * sm(110, 60, h)); col *= (1 - .30 * rock * flow)[..., None]
red = disc(P['quarry']['p'], 16, 40); mix('8c4a36', red * (.45 + .4 * rock)); ribg = sm(26, 12, rd) * sm(.96, .7, ny); mix('8d6a58', ribg * .5)
mix('c9b48a', sand); mix('b09a72', sand * sm(0, .5, n2) * .5); mix('8f7a58', sand * sm(1.2, .2, h) * .7)
mix('8b7350', road * .95); mix('6b5638', road * sm(0, .5, n3) * .6)
mix('e9eef2', snow); mix('4a4f3a', lakefl.astype(float)); mix('b9a690', lakefl * sm(LY-6, LY-3, h) * .8)  # warm pale lid
mix('5a5f4a', (h < 0) * 1.0); mix('38504a', sm(-2, -14, h))
col *= (.80 + .20 * ao)[..., None] * (1 + .10 * n3 + .05 * n2)[..., None]
col = np.clip(col, 0, 1)

# ---------- write ----------
q = np.clip(np.round((h + 40) / 256 * 65535 / 5) * 5, 0, 65535).astype(np.uint16)   # ~2cm steps
dq = (q // 5).astype(np.int32); pred = np.zeros_like(dq)
pred[1:, 1:] = dq[1:, :-1] + dq[:-1, 1:] - dq[:-1, :-1]; pred[0, 1:] = dq[0, :-1]; pred[1:, 0] = dq[:-1, 0]
res = dq - pred; zz = np.where(res >= 0, res * 2, -res * 2 - 1).astype(np.uint16)
raw = (zz & 255).astype(np.uint8).tobytes() + (zz >> 8).astype(np.uint8).tobytes()
z = zlib.compress(raw, 9)[2:-4]; open('assets/height.bin', 'wb').write(z)
def im(a): return (np.clip(a, 0, 1) * 255).astype(np.uint8)
Image.fromarray(im(col)).save('assets/macro.jpg', quality=88)
# mask: R grass, G rock, B road/dirt ; mask2: R snow, G sand, B wet
Image.fromarray(np.dstack([im(grass), im(rock), im(road)])).save('assets/mask1.jpg', quality=86)
Image.fromarray(np.dstack([im(snow), im(sand), im(np.maximum(wet, flow * .6))])).save('assets/mask2.jpg', quality=82)
info['streams'] = streams; info['roads'] = rlist
json.dump(info, open('assets/baked.json', 'w'), separators=(',', ':'))
# CPU-side low-res masks for placement (256^2)
def lo(a): return im(a.reshape(256, 4, 256, 4).mean((1, 3)))
open('assets/lomask.bin', 'wb').write(zlib.compress(np.dstack([lo(grass), lo(rock), lo(road), lo(np.maximum(snow, sand))]).tobytes(), 9)[2:-4])
print('height', len(z), 'macro', os.path.getsize('assets/macro.jpg'), os.path.getsize('assets/mask1.jpg'), os.path.getsize('assets/mask2.jpg'), 'lo', os.path.getsize('assets/lomask.bin'))
print({k: v for k, v in info['pad'].items()}, 'max', h.max())
# preview: lit relief
l = np.array([-.55, .55, -.62]); l /= np.linalg.norm(l); nn = np.dstack([-gx, np.ones_like(gx), -gz]); nn /= np.linalg.norm(nn, axis=2, keepdims=True)
li = np.clip((nn * l).sum(2), 0, 1) * .95 + .28 * ao
sea = (h < 0) | ((inside > 0) & (h < LY)); pv = col * li[..., None] * 1.5; pv = np.where(sea[..., None], np.array([.13, .24, .3]) * (1 + np.clip(h, -20, 0) / 34)[..., None] + pv * .12, pv)
Image.fromarray(im(pv ** .9)).save(OUT + '/preview.png')
