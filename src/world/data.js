import * as THREE from 'three';
import { inflateSync } from 'fflate';
import heightBin from '../../assets/height.bin';
import lomaskBin from '../../assets/lomask.bin';
import LAY from '../../assets/layout.json';
import BK from '../../assets/baked.json';
import macroURL from '../../assets/macro.jpg';
import mask1URL from '../../assets/mask1.jpg';
import mask2URL from '../../assets/mask2.jpg';
import matsURL from '../../assets/mats.webp';
import leavesURL from '../../assets/leaves.webp';
import hgtsURL from '../../assets/hgts.webp';
import { U, Q } from '../gfx/common.js';
import { rng } from '../core/math.js';
export const SIZE = 1536, N = 1024, CELL = SIZE / N, HALF = SIZE / 2;
export const PLACES = LAY.places, BAKED = BK, LIDY = BK.lidmereY;
export const H = new Float32Array(N * N);
let LO = null;
export function decodeHeight() {
  const raw = inflateSync(heightBin), n = N * N, q = new Int32Array(n);
  for (let j = 0, k = 0; j < N; j++) for (let i = 0; i < N; i++, k++) { const z = raw[k] | (raw[k + n] << 8), r = (z & 1) ? -((z + 1) >> 1) : z >> 1;
    const p = j && i ? q[k - 1] + q[k - N] - q[k - N - 1] : j ? q[k - N] : i ? q[k - 1] : 0; q[k] = p + r; H[k] = q[k] * 5 / 65535 * 256 - 40; }
  LO = inflateSync(lomaskBin);
}
export function height(x, z) { let u = (x + HALF) / CELL - .5, v = (z + HALF) / CELL - .5; if (u < 0) u = 0; if (v < 0) v = 0; if (u > N - 1.001) u = N - 1.001; if (v > N - 1.001) v = N - 1.001;
  const i = u | 0, j = v | 0, a = u - i, b = v - j, k = j * N + i; return (H[k] * (1 - a) + H[k + 1] * a) * (1 - b) + (H[k + N] * (1 - a) + H[k + N + 1] * a) * b; }
export function normalAt(x, z, e = 1.2, out = new THREE.Vector3()) { return out.set(height(x - e, z) - height(x + e, z), 2 * e, height(x, z - e) - height(x, z + e)).normalize(); }
export function mask(x, z) { let i = Math.floor((x + HALF) / 6), j = Math.floor((z + HALF) / 6); if (i < 0 || j < 0 || i > 255 || j > 255) return [0, 0, 0, 1]; const k = (j * 256 + i) * 4; return [LO[k] / 255, LO[k + 1] / 255, LO[k + 2] / 255, LO[k + 3] / 255]; }
export function flatten(cx, cz, r, blend, y) { // runtime tweak used by places that need an exact floor
  const i0 = Math.max(1, Math.floor((cx - r - blend + HALF) / CELL)), i1 = Math.min(N - 2, Math.ceil((cx + r + blend + HALF) / CELL)), j0 = Math.max(1, Math.floor((cz - r - blend + HALF) / CELL)), j1 = Math.min(N - 2, Math.ceil((cz + r + blend + HALF) / CELL));
  for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const x = (i + .5) * CELL - HALF, z = (j + .5) * CELL - HALF, d = Math.hypot(x - cx, z - cz), t = Math.max(0, Math.min(1, (r + blend - d) / blend)), s = t * t * (3 - 2 * t); H[j * N + i] += (y - H[j * N + i]) * s; } }
const loadImg = u => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = u; });
function tex(img, o = {}) { const t = new THREE.Texture(img); t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = o.mip ?? true; t.minFilter = o.mip === false ? THREE.LinearFilter : THREE.LinearMipmapLinearFilter; t.wrapS = t.wrapT = o.wrap || THREE.ClampToEdgeWrapping; t.anisotropy = o.an || 1; t.flipY = !!o.flip; t.needsUpdate = true; return t; }
export function noiseTex() {
  const S = 256, d = new Uint8Array(S * S * 4);
  const per = (f0, oct, seed, gain, rid) => { const lat = []; for (let o = 0; o < oct; o++) { const f = f0 << o, r = rng(seed + o * 7), g = new Float32Array(f * f * 2); for (let i = 0; i < f * f; i++) { const a = r() * 6.2832; g[i * 2] = Math.cos(a); g[i * 2 + 1] = Math.sin(a); } lat.push([f, g]); }
    const out = new Float32Array(S * S); let mn = 9, mx = -9; for (let y = 0, k = 0; y < S; y++) for (let x = 0; x < S; x++, k++) { let r = 0, a = 1; for (const [f, g] of lat) { const u = x / S * f, v = y / S * f, i = u | 0, j = v | 0, p = u - i, q = v - j, i1 = (i + 1) % f, j1 = (j + 1) % f, P = p * p * p * (p * (p * 6 - 15) + 10), W = q * q * q * (q * (q * 6 - 15) + 10);
      const G = (ii, jj, dx, dy) => { const m = (jj * f + ii) * 2; return g[m] * dx + g[m + 1] * dy; }; let n = (G(i, j, p, q) * (1 - P) + G(i1, j, p - 1, q) * P) * (1 - W) + (G(i, j1, p, q - 1) * (1 - P) + G(i1, j1, p - 1, q - 1) * P) * W; if (rid) n = .5 - Math.abs(n) * 1.6; r += n * a; a *= gain; } out[k] = r; if (r < mn) mn = r; if (r > mx) mx = r; }
    for (let k = 0; k < out.length; k++) out[k] = (out[k] - mn) / (mx - mn); return out; };
  const a = per(4, 6, 3, .55), b = per(8, 4, 19, .5), c = per(4, 5, 41, .5, true), e = per(32, 3, 77, .6);
  for (let k = 0; k < S * S; k++) { d[k * 4] = a[k] * 255; d[k * 4 + 1] = b[k] * 255; d[k * 4 + 2] = c[k] * 255; d[k * 4 + 3] = e[k] * 255; }
  const t = new THREE.DataTexture(d, S, S, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}
let mask1;
// trodden earth indoors: no grass, packed floor
export function treadFloors(list) { const c = mask1.getContext('2d'), k = mask1.width / (HALF * 2), im = c.getImageData(0, 0, mask1.width, mask1.height), d = im.data, W = mask1.width; for (const [p, r] of list) { const R = (r * 1.22 + 1.7) * k, cx = (p.x + HALF) * k, cy = (p.z + HALF) * k; for (let y = Math.max(0, cy - R | 0); y <= Math.min(W - 1, cy + R + 1); y++) for (let x = Math.max(0, cx - R | 0); x <= Math.min(W - 1, cx + R + 1); x++) { const q = Math.hypot(x + .5 - cx, y + .5 - cy) / R; if (q > 1) continue; const f = Math.min(1, (1 - q) * 4), i = (y * W + x) * 4; d[i] *= 1 - f; d[i + 2] = Math.max(d[i + 2], 215 * f); } } c.putImageData(im, 0, 0); U.uMask1.value.needsUpdate = true; }
export async function loadTextures(onStep) {
  const [mac, m1, m2, mats, leaves, hgts] = await Promise.all([macroURL, mask1URL, mask2URL, matsURL, leavesURL, hgtsURL].map(loadImg)); onStep?.();
  U.uMacro.value = tex(mac); mask1 = document.createElement('canvas'); mask1.width = m1.width; mask1.height = m1.height; mask1.getContext('2d').drawImage(m1, 0, 0); U.uMask1.value = tex(mask1); U.uMask2.value = tex(m2); U.uLeaves.value = tex(leaves, { an: 4 });
  const TS = Q.tier > 0 ? 512 : 256, cv = document.createElement('canvas'); cv.width = cv.height = TS; const cx = cv.getContext('2d', { willReadFrequently: true }), data = new Uint8Array(TS * TS * 4 * 16);
  for (let i = 0; i < 16; i++) { cx.drawImage(mats, (i % 4) * 512, (i >> 2) * 512, 512, 512, 0, 0, TS, TS); data.set(cx.getImageData(0, 0, TS, TS).data, i * TS * TS * 4); }
  const A = new THREE.DataArrayTexture(data, TS, TS, 16); A.format = THREE.RGBAFormat; A.type = THREE.UnsignedByteType; A.wrapS = A.wrapT = THREE.RepeatWrapping; A.minFilter = THREE.LinearMipmapLinearFilter; A.magFilter = THREE.LinearFilter; A.generateMipmaps = true; A.anisotropy = Q.tier > 1 ? 4 : 2; A.needsUpdate = true; U.uMats.value = A;
  // real relief: per-material normals from the painted height fields, so nothing depends on screen derivatives
  const NS = [1.5, 1.1, .5, .8, .75, 1.0, 1.0, 1.5, .5, 1.4, .6, .45, 1.9, .85, .7, .8], nd = new Uint8Array(TS * TS * 4 * 16), hh = new Float32Array(TS * TS);
  for (let i = 0; i < 16; i++) { cx.drawImage(hgts, (i % 4) * 512, (i >> 2) * 512, 512, 512, 0, 0, TS, TS); const s = cx.getImageData(0, 0, TS, TS).data, o = i * TS * TS * 4, K = NS[i] * TS / 512 * 7; for (let k = 0; k < TS * TS; k++) hh[k] = s[k * 4] / 255;
    for (let y = 0, k = 0; y < TS; y++) { const u = ((y + TS - 1) % TS) * TS, d = ((y + 1) % TS) * TS; for (let x = 0; x < TS; x++, k++) { const l = (x + TS - 1) % TS, r = (x + 1) % TS; let gx = (hh[y * TS + l] - hh[y * TS + r]) * K, gy = (hh[u + x] - hh[d + x]) * K; const m = 1 / Math.sqrt(1 + gx * gx + gy * gy); nd[o + k * 4] = (gx * m * .5 + .5) * 255; nd[o + k * 4 + 1] = (gy * m * .5 + .5) * 255; nd[o + k * 4 + 2] = hh[k] * 255; nd[o + k * 4 + 3] = 255; } } }
  const B = new THREE.DataArrayTexture(nd, TS, TS, 16); B.format = THREE.RGBAFormat; B.type = THREE.UnsignedByteType; B.wrapS = B.wrapT = THREE.RepeatWrapping; B.minFilter = THREE.LinearMipmapLinearFilter; B.magFilter = THREE.LinearFilter; B.generateMipmaps = true; B.anisotropy = Q.tier > 1 ? 4 : 1; B.needsUpdate = true; U.uMatN.value = B;
  U.uNoise.value = noiseTex(); onStep?.();
}
export function buildHeightTextures() {
  const f = THREE.DataUtils.toHalfFloat, d = new Uint16Array(N * N * 2), nt = new Uint8Array(N * N * 4), blur = new Float32Array(N * N);
  for (let k = 0; k < N * N; k++) { const h = H[k], a = Math.round(h / 4) * 4; d[k * 2] = f(a); d[k * 2 + 1] = f(h - a); }
  // cheap large-scale occlusion: compare with a wide box blur
  const tmp = new Float32Array(N * N), R = 7; for (let j = 0; j < N; j++) { let s = 0; for (let i = -R; i < N; i++) { if (i + R < N) s += H[j * N + i + R]; if (i - R - 1 >= 0) s -= H[j * N + i - R - 1]; if (i >= 0) tmp[j * N + i] = s / (Math.min(N - 1, i + R) - Math.max(0, i - R) + 1); } }
  for (let i = 0; i < N; i++) { let s = 0; for (let j = -R; j < N; j++) { if (j + R < N) s += tmp[(j + R) * N + i]; if (j - R - 1 >= 0) s -= tmp[(j - R - 1) * N + i]; if (j >= 0) blur[j * N + i] = s / (Math.min(N - 1, j + R) - Math.max(0, j - R) + 1); } }
  for (let j = 0, k = 0; j < N; j++) for (let i = 0; i < N; i++, k++) { const l = H[i ? k - 1 : k], r = H[i < N - 1 ? k + 1 : k], u = H[j ? k - N : k], b = H[j < N - 1 ? k + N : k]; let nx = l - r, nz = u - b, ny = 2 * CELL; const q = 1 / Math.hypot(nx, ny, nz); nx *= q; nz *= q;
    nt[k * 4] = (nx * .5 + .5) * 255; nt[k * 4 + 1] = (nz * .5 + .5) * 255; const o = (blur[k] - H[k]); nt[k * 4 + 2] = Math.max(0, Math.min(1, 1 - Math.max(0, o) * .085)) * 255; nt[k * 4 + 3] = Math.max(0, Math.min(255, 128 - o * 14)); }
  const t = new THREE.DataTexture(d, N, N, THREE.RGFormat, THREE.HalfFloatType); t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true; U.uHT.value = t;
  const n = new THREE.DataTexture(nt, N, N, THREE.RGBAFormat); n.magFilter = THREE.LinearFilter; n.minFilter = THREE.LinearMipmapLinearFilter; n.generateMipmaps = true; n.needsUpdate = true; U.uNT.value = n;
}
