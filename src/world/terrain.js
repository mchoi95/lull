import * as THREE from 'three';
import { mat, U, Q } from '../gfx/common.js';
import { H, N, SIZE, HALF, CELL } from './data.js';
const G = 32, LEAF = 48, LV = 5;
export class Terrain {
  constructor(scene) {
    const g = new THREE.InstancedBufferGeometry(), pos = [], idx = [];
    for (let j = 0; j <= G; j++) for (let i = 0; i <= G; i++) pos.push(i / G, 0, j / G);
    for (let j = 0; j < G; j++) for (let i = 0; i < G; i++) { const a = j * (G + 1) + i, b = a + 1, c = a + G + 1, d = c + 1; if ((i + j) & 1) idx.push(a, c, b, b, c, d); else idx.push(a, c, d, a, d, b); }
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx);
    this.max = 320; this.inst = new THREE.InstancedBufferAttribute(new Float32Array(this.max * 4), 4); this.inst.setUsage(THREE.DynamicDrawUsage); g.setAttribute('aNode', this.inst); g.instanceCount = 0;
    this.geo = g; this.mat = terrainMat(); this.mesh = new THREE.Mesh(g, this.mat); this.mesh.frustumCulled = false; scene.add(this.mesh);
    this.levels = []; // min/max pyramid
    let s = LEAF; for (let l = 0; l < LV; l++, s *= 2) { const n = SIZE / s, mm = new Float32Array(n * n * 2), c = s / CELL; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { let mn = 1e9, mx = -1e9; if (!l) { for (let y = Math.max(0, j * c - 1); y <= Math.min(N - 1, (j + 1) * c); y++) for (let x = Math.max(0, i * c - 1); x <= Math.min(N - 1, (i + 1) * c); x++) { const h = H[y * N + x]; if (h < mn) mn = h; if (h > mx) mx = h; } } else { const p = this.levels[l - 1]; for (let q = 0; q < 4; q++) { const k = ((j * 2 + (q >> 1)) * p.n + i * 2 + (q & 1)) * 2; mn = Math.min(mn, p.mm[k]); mx = Math.max(mx, p.mm[k + 1]); } } mm[(j * n + i) * 2] = mn; mm[(j * n + i) * 2 + 1] = mx; } this.levels.push({ n, s, mm }); }
    this.fr = new THREE.Frustum(); this.m4 = new THREE.Matrix4(); this.box = new THREE.Box3(); this.ranges = [];
  }
  update(cam) {
    const r0 = [70, 92, 118][Q.tier] * Q.view; for (let l = 0; l < LV; l++) this.ranges[l] = r0 * Math.pow(2, l) * (l == LV - 1 ? 10 : 1);
    U_ranges.value.set(this.ranges[0], 0, 0, 0);
    this.fr.setFromProjectionMatrix(this.m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); this.count = 0; this.c = cam.position;
    const top = this.levels[LV - 1]; for (let j = 0; j < top.n; j++) for (let i = 0; i < top.n; i++) this.sel(LV - 1, i, j);
    this.geo.instanceCount = this.count; this.inst.needsUpdate = true;
  }
  near(l, i, j, r) { const L = this.levels[l], x0 = i * L.s - HALF, z0 = j * L.s - HALF, k = (j * L.n + i) * 2, c = this.c, dx = Math.max(x0 - c.x, 0, c.x - x0 - L.s), dz = Math.max(z0 - c.z, 0, c.z - z0 - L.s), dy = Math.max(L.mm[k] - c.y, 0, c.y - L.mm[k + 1]); return dx * dx + dz * dz + dy * dy < r * r; }
  sel(l, i, j) {
    const L = this.levels[l], k = (j * L.n + i) * 2, lift = U.uLift.value.x; this.box.min.set(i * L.s - HALF, L.mm[k], j * L.s - HALF); this.box.max.set((i + 1) * L.s - HALF, L.mm[k + 1] + lift, (j + 1) * L.s - HALF);
    if (L.mm[k + 1] < -30 || !this.fr.intersectsBox(this.box)) return;
    if (l > 0 && this.near(l, i, j, this.ranges[l - 1])) { for (let q = 0; q < 4; q++) this.sel(l - 1, i * 2 + (q & 1), j * 2 + (q >> 1)); return; }
    if (this.count >= this.max) return; const o = this.count++ * 4, a = this.inst.array; a[o] = i * L.s - HALF; a[o + 1] = j * L.s - HALF; a[o + 2] = L.s; a[o + 3] = l;
  }
}
const U_ranges = { value: new THREE.Vector4() };
function terrainMat() {
  return mat({
    uniforms: { uRange: U_ranges, uAv: { value: AVG } },
    vs: /* glsl */`
in vec4 aNode; out vec3 vP; out float vAw; uniform vec4 uRange;
void main(){ vec2 g=position.xz; vec2 w=aNode.xy+g*aNode.z; float h=terrainH(w); float r=uRange.x*exp2(aNode.w); float d=distance(vec3(w.x,h,w.y),uCam);
 float k=smoothstep(.72,.97,d/r); if(aNode.w>3.5)k=0.; vec2 fr=fract(g*16.)*2./32.; w-=fr*k*aNode.z; h=terrainH(w); h+=uLift.x*handMask(w);
 vP=vec3(w.x,h,w.y); vAw=awakeAt(w); gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }`,
    fs: /* glsl */`
in vec3 vP; in float vAw; uniform sampler2D uMacro,uMask1,uMask2; uniform vec4 uHoles[4]; uniform vec3 uAv[16]; uniform vec4 uLift;
vec3 tx(float l,vec2 uv){ vec3 c=texture(uMats,vec3(uv,l)).rgb; return c*c; }
void main(){
 for(int i=0;i<4;i++) if(distance(vP.xz,uHoles[i].xy)<uHoles[i].z && abs(vP.y-uHoles[i].w)<14.) discard;
 vec2 uv=vP.xz/1536.+.5; vec3 V=uCam-vP; float D=length(V); V/=D; vec4 nt=texture(uNT,uv); vec3 n=vec3(nt.x*2.-1.,0.,nt.y*2.-1.); n.y=sqrt(max(.03,1.-dot(n.xz,n.xz)));
 float dn=texture(uNoise,vP.xz*.043).g-.5, dn2=texture(uNoise,vP.xz*.31).a-.5; vec2 wuv=uv+vec2(dn,dn2)*.0011;
 vec3 mac=texture(uMacro,wuv).rgb; mac*=mac; vec3 m1=texture(uMask1,wuv).rgb, m2=texture(uMask2,wuv).rgb;
 float near=smoothstep(130.,18.,D), nr2=smoothstep(420.,90.,D);
 float rk=m1.g; vec3 an=abs(n);
 vec3 det=vec3(1.); float hg=.5; vec3 dN=vec3(0.);
 // turf
 vec3 t0=tx(14.,vP.xz*.29)/uAv[14]; vec3 t1=tx(14.,vP.zx*.057+.3)/uAv[14]; vec3 turf=mix(t1,t0*mix(vec3(1.),t1,.5),near); turf=mix(vec3(1.),turf,.25+.75*nr2);
 det=turf; if(near>.01){ vec3 q=matN(14.,vP.xz*.29); dN.xz=q.xy*.55*near; hg=mix(.5,q.z,near); }
 // bare earth where grass thins
 float ds=1.-smoothstep(.12,.5,m1.r+dn2*.25); if(ds>0.01){ vec3 e=tx(13.,vP.xz*.21)/uAv[13]; vec3 q=matN(13.,vP.xz*.21); det=mix(det,mix(vec3(1.),e,.3+.7*near),ds); dN=mix(dN,vec3(q.x,0.,q.y)*nr2,ds); hg=mix(hg,q.z,ds); }
 float sd=smoothstep(.35,.62,m2.g+dn2*.2); if(sd>.01){ vec2 su=(vP.xz+dn*1.2)*.12; vec3 e=tx(15.,su)/uAv[15]; vec3 q=matN(15.,su); vec3 q2=matN(12.,vP.zx*.045); det=mix(det,mix(vec3(1.),e,near*.45),sd); dN=mix(dN,vec3(q.x+q2.x*.25,0.,q.y+q2.y*.25)*(.26*near+.10*nr2)*(.25+.75*smoothstep(.36,.66,texture(uNoise,vP.xz*.013+.4).r)),sd); hg=mix(hg,.35+.3*q.z,sd); }
 float rd=smoothstep(.28,.62,m1.b+dn2*.22); if(rd>.01){ float cob=smoothstep(46.,30.,distance(vP.xz,vec2(-190.,150.))+dn*16.); vec3 e=tx(13.,vP.xz*.19)/uAv[13]; vec3 q=matN(13.,vP.xz*.19); if(cob>.01){ vec3 c=tx(7.,vP.xz*.31)/uAv[7]; vec3 qc=matN(7.,vP.xz*.31); e=mix(e,mix(vec3(1.),c,.7),cob); q=mix(q,qc*vec3(.62,.62,1.),cob); mac=mix(mac,vec3(.17,.145,.115),cob*rd*.8);} det=mix(det,mix(vec3(1.),e,.2+.8*near),rd); dN=mix(dN,vec3(q.x,0.,q.y)*nr2*.8,rd); hg=mix(hg,q.z,rd); }
 float gl=0.;
 rk=smoothstep(.22,.55,rk+(luma(t0)-1.)*.12+dn2*.25); if(rk>.01){ vec3 b=an*an*an*an; b/=b.x+b.y+b.z; vec3 q=vP+dn*.4; float kf=smoothstep(190.,30.,D), ff=smoothstep(7.,60.,D); vec3 sg=sign(n);
  // two sizes of broken stone: cliffs from afar, chisel marks at your nose
  #define RK(S,E,G) if(b.x>.04){ E+=tx(12.,q.zy*S)*b.x; vec3 g=matN(12.,q.zy*S); G+=vec3(0.,g.y,g.x)*b.x; hs+=g.z*b.x; } if(b.z>.04){ E+=tx(12.,q.xy*S)*b.z; vec3 g=matN(12.,q.xy*S); G+=vec3(g.x,g.y,0.)*b.z; hs+=g.z*b.z; } if(b.y>.04){ E+=tx(12.,q.xz*S)*b.y; vec3 g=matN(12.,q.xz*S); G+=vec3(g.x,0.,g.y)*b.y; hs+=g.z*b.y; }
  float hs=0.; vec3 ef=vec3(0.),gf=vec3(0.); RK(.0185,ef,gf) float hf=hs; hs=0.; vec3 en=vec3(0.),gn=vec3(0.); if(kf>.01){ RK(.21,en,gn) }
  ef/=uAv[12]; en/=uAv[12]; vec2 hh=vec2(b.x>b.z?vP.z:vP.x,vP.y+dn*3.4); float s1=texture(uNoise,hh*vec2(.0045,.021)).r, s2=texture(uNoise,vP.xz*.0061+vP.y*.004).g;
  vec3 e2=vec3(.62+.5*s1+.3*s2); e2*=mix(vec3(1.10,1.,.88),vec3(.93,1.,1.07),s2); vec3 r=e2*mix(vec3(1.),ef,.35+.55*ff)*mix(vec3(1.),en,kf*.85); r*=.72+.56*smoothstep(.2,.8,nt.a); det=mix(det,r,rk); dN=mix(dN,gf*1.25*smoothstep(900.,120.,D)*(.22+.78*ff)+gn*kf*.95,rk); hg=mix(hg,mix(hf,hs*.75+mix(.5,hf,ff)*.25,kf),rk); mac=mix(mac,vec3(luma(mac))*vec3(1.06,1.,.90),rk*.3); }
 float sn=smoothstep(.3,.6,m2.r+dn2*.25+dn*.2+(hg-.5)*.25*rk); if(sn>.01){ mac=mix(mac,vec3(.46,.535,.64)*(.90+.2*hg),sn); vec3 q=matN(13.,vP.xz*.05); det=mix(det,vec3(1.),sn*.88); dN=mix(dN,vec3(q.x,0.,q.y)*.34+dN*.16,sn); hg=mix(hg,.55,sn); gl=sn*.4; }
 vec3 alb=mac*det; float wet=max(m2.b*.8,uWet*.8); alb*=1.-.42*wet*(1.-sn);
 vec3 gnm=n; n=normalize(n+dN-n*dot(n,dN)*.6);
 float ao=nt.b*mix(1.,.45+.55*smoothstep(.05,.7,hg),mix(.35*rk,.8,near));
 // shore: damp line and caustics
 float wl=(distance(vP.xz,vec2(-438.,24.))<92.&&vP.y>30.)?44.:0.; float under=wl-(vP.y-uLift.x*0.); if(uLift.x<.5||vP.y<1.){ alb*=mix(1.,.62,smoothstep(-.55,.05,under)*(1.-smoothstep(30.,40.,abs(under)))); }
 float sh=sunShadow(vP,n); float nl=max(0.,dot(n,uSunDir));
 vec3 L=uSunCol*nl*sh+ambient(n)*ao+pointLights(vP+n*.05,n,.25);
 if(under>0.&&under<9.){ float c=texture(uNoise,vP.xz*.11+uTime*.021).b*texture(uNoise,vP.xz*.13-uTime*.017).b; L+=uSunCol*sh*smoothstep(.30,.52,c)*exp(-under*.5)*.8; }
 vec3 c=alb*L;
 float sp=pow(max(0.,dot(n,normalize(V+uSunDir))),mix(18.,70.,wet))*(wet*.5+gl*.5+.02)*sh; c+=uSunCol*sp*.35;
 if(sn>.2&&D<40.){ float s=hash12(floor(vP.xz*26.)); float tw=pow(sat1(sin(s*90.+dot(V,vec3(31.,17.,23.)))),40.); c+=uSunCol*tw*step(.93,s)*sn*sh*1.6; }
 c=dreamSat(c,max(vAw,sn*.5)); c=bellWave(c,vP); c=applyFog(c,vP); outColor=vec4(c,0.);
}` });
}
import avg from '../../assets/matavg.json';
export const AVG = avg.map(a => new THREE.Vector3(a[0] * a[0] * 1.06, a[1] * a[1] * 1.06, a[2] * a[2] * 1.06));
