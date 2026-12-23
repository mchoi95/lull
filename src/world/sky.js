import * as THREE from 'three';
import { mat, U } from '../gfx/common.js';
import { lerp, clamp, smooth, TAU } from '../core/math.js';
const h = s => { const c = [parseInt(s.slice(0, 2), 16), parseInt(s.slice(2, 4), 16), parseInt(s.slice(4, 6), 16)].map(v => Math.pow(v / 255, 2.2)); return c; };
// hand-mixed palette, keyed by hour
const K = [
  //  t     zenith       horizon      glow         sun rgb (linear)     sky amb          horizon amb       ground amb       fog          fog toward sun  fogD   night
  [0,    h('0a1430'), h('1b2d52'), h('2a3f66'), [.20, .29, .50],   [.085, .13, .25], [.045, .065, .12], [.018, .022, .03], h('182742'), h('2c4468'), 1.15, 1],
  [4.4,  h('101c40'), h('33406a'), h('4a4668'), [.14, .20, .34],   [.065, .09, .17],  [.04, .05, .085], [.02, .024, .032], h('2a3757'), h('4b4a6c'), 1.6, .85],
  [5.5,  h('34506f'), h('c79a8c'), h('f2aa74'), [.95, .42, .20],   [.24, .28, .42],   [.21, .14, .14], [.05, .045, .045], h('8f8aa6'), h('f2a87c'), 1.6, .18],
  [6.6,  h('3f79bb'), h('f7cf9f'), h('ffc07c'), [3.3, 1.85, .88],  [.33, .42, .58],   [.30, .21, .15], [.12, .095, .07], h('b4bccb'), h('ffd29a'), 1.25, 0],
  [9,    h('3a78c0'), h('c9dbe0'), h('ffe9c4'), [3.1, 2.55, 1.85], [.30, .40, .54],   [.12, .13, .13], [.13, .12, .085], h('b4c9d4'), h('f3e4c6'), 1.0, 0],
  [12.5, h('2f74c4'), h('bcd8e4'), h('fff4dc'), [3.3, 3.0, 2.45],  [.32, .44, .60],   [.12, .14, .15], [.15, .14, .10], h('accadb'), h('e6e6d4'), .85, 0],
  [16,   h('3472b8'), h('e4d8b8'), h('ffdf9e'), [3.3, 2.5, 1.5],   [.34, .42, .56],   [.21, .17, .12], [.14, .115, .075], h('b4c6cf'), h('ffdf9f'), .85, 0],
  [18.2, h('4a6d9a'), h('f3c08c'), h('ffb25e'), [3.0, 1.45, .58],  [.36, .37, .50],   [.32, .19, .12], [.11, .075, .055], h('b9a6a6'), h('ffb566'), 1.15, 0],
  [19.3, h('2f4568'), h('c99a86'), h('ff9a5e'), [1.25, .58, .30],  [.27, .30, .43],   [.21, .14, .13], [.06, .045, .05], h('7d7c8c'), h('dc9a78'), 1.6, .15],
  [20.3, h('152442'), h('4a4d6c'), h('7d5f70'), [.10, .13, .24],   [.15, .17, .32],  [.10, .08, .14], [.028, .028, .04], h('34405c'), h('5f5068'), 1.5, .7],
  [21.5, h('0b1634'), h('1f3058'), h('2e4068'), [.20, .29, .50],   [.09, .135, .255], [.045, .065, .12], [.018, .022, .03], h('1a2a46'), h('2e466a'), 1.15, 1],
  [24,   h('0a1430'), h('1b2d52'), h('2a3f66'), [.20, .29, .50],   [.085, .13, .25], [.045, .065, .12], [.018, .022, .03], h('182742'), h('2c4468'), 1.15, 1],
];
export class Sky {
  constructor(scene) {
    this.t = 6.4; this.rate = 24 / 1500; this.cover = .5; this.fogMul = 1; this.tint = new THREE.Color(1, 1, 1); this.zone = { fog: 1, mist: 0, mistY: 0, dark: 0, snow: 0 };
    this.mat = mat({ side: THREE.BackSide, depthWrite: false, vs: /* glsl */`out vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position*400.,1.); gl_Position=p.xyww; gl_Position.z=p.w*.999999; }`,
      fs: /* glsl */`in vec3 vD;
float st(vec3 d,float s,float k){ vec3 a=abs(d); vec2 q; float f; if(a.y>a.x&&a.y>a.z){q=d.xz/a.y;f=1.;}else if(a.x>a.z){q=d.yz/a.x;f=2.;}else{q=d.xy/a.z;f=3.;} q=q*s; vec2 i=floor(q); vec2 r=vec2(hash12(i+f*17.),hash12(i+f*31.+7.)); float m=hash12(i+f*53.+3.); if(m<k) return 0.; vec2 o=fract(q)-.2-.6*r; float tw=.65+.35*sin(uTime*(1.+m*3.)+m*90.); return smoothstep(.11,.0,length(o))*tw*pow((m-k)/(1.-k),3.)*1.8; }
void main(){ vec3 v=normalize(vD); float y=max(v.y,0.); float t=pow(y,.46); vec3 c=mix(uHor,uZen,t); float s=max(0.,dot(v,uSunDir)); float low=pow(1.-y,5.);
 c+=uGlow*(pow(s,3.)*.16*(.4+low)+pow(s,12.)*.30+pow(s,90.)*.5)*(1.-uNight*.86);
 float day=1.-uNight; c+=uSunCol*smoothstep(.99955,.99985,s)*9.*day;
 if(uNight>.05){ float n=st(v,46.,.86)+st(v,92.,.93)*.7; vec3 mw=normalize(vec3(.35,.25,.9)); float b=exp(-pow(dot(v,mw)*3.6,2.)); float dn=textureLod(uNoise,v.xz/(abs(v.y)+.5)*.6,0.).r; n+=st(v,150.,.8)*b*.8; c+=vec3(.85,.92,1.)*n*uNight*smoothstep(.0,.25,v.y)*.9; c+=vec3(.10,.12,.22)*b*dn*dn*uNight*.7*smoothstep(0.,.3,v.y);
  float md=dot(v,uMoonDir); float d=smoothstep(.99935,.99955,md); if(md>.98){ vec2 q=(v-uMoonDir*md).xz*18.; float cr=textureLod(uNoise,q*.5+.2,0.).r; c=mix(c,vec3(1.5,1.55,1.5)*(.72+.45*cr),d*uNight); } c+=vec3(.22,.32,.5)*(pow(max(md,0.),160.)*.55+pow(max(md,0.),14.)*.12)*uNight;
  vec2 aq=v.xz/(v.y+.22); float au=textureLod(uNoise,vec2(aq.x*.07+uTime*.0025,aq.y*.02),0.).b; float cur=smoothstep(.66,.95,au)*smoothstep(.10,.34,v.y)*smoothstep(.95,.42,v.y)*smoothstep(.2,-.55,v.z); float ray=.55+.45*textureLod(uNoise,vec2(aq.x*.55+uTime*.01,.3),0.).a; c+=mix(vec3(.05,.55,.38),vec3(.32,.18,.62),smoothstep(.25,.62,v.y))*cur*ray*uNight*uCloud.x*.0+mix(vec3(.05,.55,.38),vec3(.32,.18,.62),smoothstep(.25,.62,v.y))*cur*ray*uNight*.55*uAur; }
 // two decks of cloud, lit by looking toward the sun
 if(v.y>.0){ float hz=smoothstep(.0,.16,v.y); vec2 q=v.xz/(v.y+.13)*.072+uCloud.zw*.55; vec2 sd=normalize(uSunDir.xz+1e-4)*.013;
  float n=texture(uNoise,q).r*.62+texture(uNoise,q*2.9+.17).g*.26+texture(uNoise,q*7.3).a*.12; float n2=texture(uNoise,q+sd).r*.66+texture(uNoise,(q+sd)*2.9+.17).g*.34; float cv=1.-uCloud.x; n=n*1.25-.12; float d=smoothstep(cv*.55+.22,cv*.55+.44,n);
  float li=sat1(.62+(n-n2)*4.2); vec3 lit=uSunCol*(.24+.35*pow(s,4.))+uHor*.42, dk=uZen*.42+uHor*.26+uSkyAmb*.25; vec3 cc=mix(dk,lit,li*(1.-d*.38)); cc+=uGlow*pow(s,10.)*.7*(1.-d*.7)*(1.-uNight); c=mix(c,cc,d*hz*.92);
  vec2 q2=v.xz/(v.y+.3)*.05+uCloud.zw*.22; float ci=texture(uNoise,q2*vec2(1.,3.4)).r*.6+texture(uNoise,q2*vec2(3.,9.)).a*.4; c=mix(c,uSunCol*.18+uHor*.6,smoothstep(.52,.86,ci)*hz*.34*(1.-d)); }
 float hf=exp(-max(v.y,0.)*mix(9.,4.,sat1(uFog.w)))*sat1(.55+uFog.w*.2); c=mix(c,skyFog(v),hf*sat1(uFog.x*160.+.35)); if(v.y<0.) c=skyFog(v);
 c=mix(c,vec3(.004,.005,.007),uInside); outColor=vec4(c,1.); }`, uniforms: { uAur: { value: .6 } } });
    // splice the aurora uniform decl
    this.mat.fragmentShader = this.mat.fragmentShader.replace('in vec3 vD;', 'in vec3 vD; uniform float uAur;');
    this.mesh = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 3), this.mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = 100; scene.add(this.mesh);
    // the Kneeling Woman: a constellation that is not in any almanac
    const S = [[0, 9], [-1.6, 8.2], [1.3, 7.7], [-2.6, 6.2], [2.2, 5.6], [-3.4, 3.8], [3.6, 4.6], [5.2, 3.6], [6.6, 2.2], [7.4, .6], [-3.0, 1.2], [-1.2, -.6], [1.4, -1.4], [3.8, -1.0], [-4.4, -1.6], [-2.2, -3.0], [.8, -3.4], [8.4, -.6]], P = [], Z = [], ax = new THREE.Vector3(-.2, .62, .76).normalize(), rx = new THREE.Vector3(1, 0, .26).normalize(), ry = new THREE.Vector3().crossVectors(ax, rx).multiplyScalar(-1);
    for (const [x, y] of S) { const v = ax.clone().addScaledVector(rx, x * .043).addScaledVector(ry, -y * .043).normalize(); P.push(v.x, v.y, v.z); Z.push(1 + (x * 7 + y * 3) % 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aS', new THREE.Float32BufferAttribute(Z, 1));
    this.con = new THREE.Points(g, mat({ transparent: true, blending: THREE.AdditiveBlending, uniforms: { uPx: { value: 1 } }, vs: `in float aS; out float vT; uniform float uPx; void main(){ vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position*400.,1.); gl_Position=p.xyww; gl_Position.z=p.w*.99999; vT=.8+.2*sin(uTime*1.3+aS*40.); gl_PointSize=uPx*(5.+aS*2.); }`, fs: `in float vT; void main(){ float d=length(gl_PointCoord-.5)*2.; float g=exp(-d*d*9.)+exp(-d*d*2.5)*.18; outColor=vec4(vec3(1.,.90,.72)*g*vT*uNight*1.5*(1.-uInside),0.); }` })); this.con.frustumCulled = false; this.con.renderOrder = 101; scene.add(this.con);
    this.night = 0; this.cur = K[0].map(v => Array.isArray(v) ? v.slice() : v);
  }
  sample(t) { t = ((t % 24) + 24) % 24; let i = 0; while (i < K.length - 2 && K[i + 1][0] <= t) i++; const a = K[i], b = K[i + 1], f = clamp((t - a[0]) / (b[0] - a[0])), s = f * f * (3 - 2 * f); return a.map((v, k) => Array.isArray(v) ? v.map((x, q) => lerp(x, b[k][q], s)) : lerp(v, b[k], s)); }
  sunDirAt(t, out) { const a = (t - 6) / 12 * Math.PI, el = Math.sin(a) * .98 + .04, az = a; out.set(Math.cos(az), Math.max(-.6, el * .86), .34 + .38 * Math.sin(a)).normalize(); return out; }
  update(dt, cam) {
    this.t = (this.t + dt * this.rate) % 24; const t = this.t, c = this.sample(t), z = this.zone, set = (u, v, m = 1) => u.value.setRGB(v[0] * m, v[1] * m, v[2] * m), night = c[11];
    const day = t > 5.05 && t < 19.75; if (day) this.sunDirAt(t, U.uSunDir.value); else { const nt = ((t < 12 ? t + 24 : t) - 19.75) / 9.3; const a = clamp(nt) * Math.PI; U.uSunDir.value.set(Math.cos(a + .25) * .7, .30 + .62 * Math.sin(a), .42).normalize(); }
    if (day && U.uSunDir.value.y < .055) { U.uSunDir.value.y = .055; U.uSunDir.value.normalize(); }
    if (!day) U.uMoonDir.value.copy(U.uSunDir.value); else U.uMoonDir.value.set(-.7, .3, .42).normalize();
    const gap = day ? Math.min(smooth(5.05, 5.6, t), smooth(19.75, 19.2, t)) : Math.min(smooth(19.75, 20.7, t < 12 ? t + 24 : t), smooth(5.05, 4.5, t < 12 ? t : 0)); const ov = 1 - .55 * z.dark;
    set(U.uZen, c[1], ov); set(U.uHor, c[2], ov); set(U.uGlow, c[3], 1 - .7 * z.dark); set(U.uSunCol, c[4], gap * (1 - .72 * z.dark)); set(U.uSkyAmb, c[5], 1.12); set(U.uHorAmb, c[6]); set(U.uGndAmb, c[7], 1.2);
    set(U.uFogCol, c[8], ov); set(U.uFogSun, c[9], 1 - .6 * z.dark); U.uNight.value = night;
    U.uFog.value.set(.00125 * c[10] * z.fog * this.fogMul, .0135, 0, .55 * c[10] * z.fog * this.fogMul); U.uMist.value.set(z.mist, z.mistY, 0, 0);
    U.uCloud.value.x = clamp(this.cover + z.dark * .35, 0, .95); U.uCloud.value.y = clamp(.25 + this.cover * .9); U.uCloud.value.z += dt * .0011; U.uCloud.value.w += dt * .0006;
    this.night = night; this.con.visible = night > .1;
  }
}
