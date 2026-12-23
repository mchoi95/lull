import * as THREE from 'three';
import { mat, U, Q } from '../gfx/common.js';
import { rng } from '../core/math.js';
import { H, N, HALF, CELL, height } from './data.js';
const C = 12;
function tuft(blades, segs, wide) { // one tuft = a few curved blades; aB: side, height t, blade id, lean
  const P = [], I = []; const r = rng(blades * 7 + segs); for (let b = 0; b < blades; b++) { const o = P.length / 4, id = r(), a = r(); for (let s = 0; s <= segs; s++) { const t = s / segs; if (s === segs) P.push(0, 1, id, a); else P.push(-1, t, id, a, 1, t, id, a); } for (let s = 0; s < segs; s++) { const k = o + s * 2; if (s === segs - 1) I.push(k, k + 1, k + 2); else I.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); } }
  return { P, I };
}
function cellGeo(n, blades, segs, seed) { const g = new THREE.InstancedBufferGeometry(), t = tuft(blades, segs); g.setAttribute('aB', new THREE.Float32BufferAttribute(t.P, 4)); g.setIndex(t.I); const r = rng(seed), a = new Float32Array(n * 4), q = Math.ceil(Math.sqrt(n)); for (let i = 0; i < n; i++) { a[i * 4] = ((i % q) + r()) / q; a[i * 4 + 1] = ((i / q | 0) + r()) / q; a[i * 4 + 2] = r(); a[i * 4 + 3] = r(); } g.setAttribute('aI', new THREE.InstancedBufferAttribute(a, 4)); g.instanceCount = n; g.boundingSphere = new THREE.Sphere(new THREE.Vector3(6, 0, 6), 30); return g; }
export class Grass {
  constructor(scene) {
    const k = Q.grass; this.n = Q.tier > 1 ? 6 : Q.tier > 0 ? 4 : 3; const near = cellGeo((1150 * k) | 0, 4, 3, 1), mid = cellGeo((520 * k) | 0, 4, 2, 2), far = cellGeo((230 * k) | 0, 3, 1, 3); this.geos = [near, mid, far];
    const M = l => mat({ side: THREE.DoubleSide, defines: { LODG: l, NO_SM: undefined }, uniforms: { uFarD: { value: this.n * C } }, vs: /* glsl */`
in vec4 aB; in vec4 aI; out vec3 vP; out vec3 vC; out vec3 vN; out float vT; out float vAw; uniform sampler2D uMacro,uMask1,uMask2; uniform float uFarD; uniform vec4 uHoles[4];
void main(){ vec2 cell=modelMatrix[3].xz; vec2 q=aI.xy; float hsh=fract(sin(dot(cell,vec2(12.99,78.23)))*4375.5); if(hsh>.5) q=q.yx; if(fract(hsh*7.)>.5) q.x=1.-q.x; vec2 w=cell+q*${C.toFixed(1)}; vec2 uv=w/1536.+.5;
 vec3 m1=textureLod(uMask1,uv,0.).rgb; vec3 m2=textureLod(uMask2,uv,0.).rgb; float d=distance(w,uCam.xz); float n=textureLod(uNoise,w*.031,0.).g; float n2=textureLod(uNoise,w*.011+.4,0.).r;
 float dens=smoothstep(.22,.75,m1.r+(aI.z-.5)*.5); float fade=1.-smoothstep(uFarD*.62,uFarD*.98,d+aI.w*6.); float ht=(.22+.62*n*n+.38*smoothstep(.55,.8,n2))*(.65+.7*aI.w)*dens*fade; ht*=1.+m2.b*.5;
 for(int i=0;i<4;i++) if(distance(w,uHoles[i].xy)<uHoles[i].z*1.36) ht=0.; if(ht<.11){ gl_Position=vec4(2.,2.,2.,1.); return; }
 float a=(aI.z*6.283)+aB.z*6.283; vec2 dir=vec2(cos(a),sin(a)); vec2 base=w+dir*aB.w*.20*(1.+float(LODG)*.7); float y=terrainH(base); vec3 vb=vec3(base.x,y,base.y);
 float t=aB.y; float W=(.015+.010*aI.w)*(1.+float(LODG)*1.15)*(1.-t*.75)*(1.+d*.011); vec3 toC=normalize(uCam-vb); vec2 side=normalize(vec2(-toC.z,toC.x)+.35*dir); 
 float h=ht*(.7+.6*aB.z); float bend=(.22+.5*aB.w)*t*t; vec3 p=vb; p.xz+=side*aB.x*W; p.y+=h*t*(1.-bend*.3); p.xz+=dir*bend*h*.8; vec3 wn=windAt(vb,1.); p+=wn*t*t*h*.95; p.xz+=vec2(sin(uTime*3.1+w.x*2.+aI.z*9.),cos(uTime*2.7+w.y*2.))*.018*t*h*uWind.z;
 vec2 pd=p.xz-uPlayer.xz; float pl=length(pd); float push=smoothstep(.95,.1,pl)*smoothstep(1.6,.2,abs(vb.y-uPlayer.y)); p.xz+=normalize(pd+1e-3)*push*.42*t; p.y-=push*h*.55*t;
 vec3 mac=textureLod(uMacro,uv,0.).rgb; mac*=mac; float dry=smoothstep(.45,.75,n2)*.6+aI.z*.25; vec3 tip=mix(mac*vec3(1.30,1.42,.90)+vec3(.008,.014,.0),mac*vec3(1.70,1.45,.80)+vec3(.020,.014,.0),dry); 
 vC=mix(mac*.62,tip,t*(.35+.65*t)); vT=t; vN=normalize(vec3(dir.x*.35,1.,dir.y*.35)+wn*.3); vP=p; vAw=awakeAt(w); gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
      fs: /* glsl */`in vec3 vP; in vec3 vC; in vec3 vN; in float vT; in float vAw; void main(){ vec3 V=normalize(uCam-vP); vec3 n=normalize(vN); float sh=sunShadow(vP,n); float nl=.32+.68*max(0.,dot(n,uSunDir)); float back=pow(max(0.,dot(-V,uSunDir)),4.)*vT; float ao=.42+.58*vT; vec3 L=uSunCol*sh*(nl*ao+back*1.15)+ambient(vec3(0,1,0))*ao*1.05+pointLights(vP,n,.8); vec3 c=vC*L; float sp=pow(max(0.,dot(reflect(-uSunDir,n),V)),18.)*vT*.10; c+=uSunCol*sp*sh; c=dreamSat(c,vAw); c=bellWave(c,vP); outColor=vec4(applyFog(c,vP),0.); }` });
    this.mats = [M(0), M(1), M(2)]; this.cells = []; const n = this.n; for (let j = -n; j <= n; j++) for (let i = -n; i <= n; i++) { const m = new THREE.Mesh(near, this.mats[0]); m.matrixAutoUpdate = false; m.userData = { i, j }; m.frustumCulled = false; scene.add(m); this.cells.push(m); }
    this.f = new THREE.Frustum(); this.m = new THREE.Matrix4(); this.s = new THREE.Sphere(new THREE.Vector3(), 10); this.on = true;
  }
  update(cam) {
    const cx = Math.floor(cam.position.x / C), cz = Math.floor(cam.position.z / C); this.f.setFromProjectionMatrix(this.m.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    for (const m of this.cells) { const X = (cx + m.userData.i) * C, Z = (cz + m.userData.j) * C, d = Math.hypot(X + 6 - cam.position.x, Z + 6 - cam.position.z); if (!this.on || d > this.n * C + 6) { m.visible = false; continue; } const y = height(X + 6, Z + 6); this.s.center.set(X + 6, y, Z + 6); this.s.radius = 9 + Math.abs(height(X, Z) - height(X + C, Z + C)); if (y < .3 && height(X, Z) < .3 && height(X + C, Z + C) < .3 || Math.abs(cam.position.y - y) > 90 || !this.f.intersectsSphere(this.s)) { m.visible = false; continue; }
      m.visible = true; const l = d < 17 ? 0 : d < 36 ? 1 : 2; m.geometry = this.geos[l]; m.material = this.mats[l]; m.matrix.makeTranslation(X, 0, Z); m.matrixWorld.copy(m.matrix); }
  }
}
