export const TAU = Math.PI * 2;
export const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const damp = (a, b, k, dt) => lerp(a, b, 1 - Math.exp(-k * dt));
export const angDiff = (a, b) => { let d = (b - a) % TAU; if (d > Math.PI) d -= TAU; if (d < -Math.PI) d += TAU; return d; };
export const dampAng = (a, b, k, dt) => a + angDiff(a, b) * (1 - Math.exp(-k * dt));
export const dist2 = (ax, az, bx, bz) => Math.hypot(ax - bx, az - bz);
export function rng(seed) { let s = (seed * 2654435761) >>> 0 || 1; const f = () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; };
  f(); f(); f.r = (a, b) => a + (b - a) * f(); f.i = (a, b) => Math.floor(f.r(a, b + 1)); f.pick = a => a[Math.floor(f() * a.length)]; f.n = () => (f() + f() + f() - 1.5) / 1.5; return f; }
function h2(x, y, s) { let n = Math.imul(x, 374761393) + Math.imul(y, 668265263) + Math.imul(s, 1274126177); n = Math.imul(n ^ (n >>> 13), 1274126177); return ((n ^ (n >>> 16)) >>> 0) / 4294967296; }
export function noise2(x, y, s = 0) { const xi = Math.floor(x), yi = Math.floor(y), u = x - xi, v = y - yi, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v);
  return (h2(xi, yi, s) * (1 - a) + h2(xi + 1, yi, s) * a) * (1 - b) + (h2(xi, yi + 1, s) * (1 - a) + h2(xi + 1, yi + 1, s) * a) * b; }
export function fbm2(x, y, o = 4, s = 0) { let r = 0, a = .5, t = 0; for (let i = 0; i < o; i++) { r += a * noise2(x, y, s + i * 17); t += a; x *= 2.03; y *= 2.03; a *= .5; } return r / t; }
export function noise3(x, y, z, s = 0) { const zi = Math.floor(z), w = z - zi, c = w * w * (3 - 2 * w); return noise2(x + zi * 37.17, y + zi * 91.31, s) * (1 - c) + noise2(x + (zi + 1) * 37.17, y + (zi + 1) * 91.31, s) * c; }
export const hashStr = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return h >>> 0; };
