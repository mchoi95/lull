import * as THREE from 'three';
import { mat, U, Q } from '../gfx/common.js';
import { BAKED, LIDY, height, PLACES } from './data.js';
const FS = /* glsl */`
in vec3 vP; in vec2 vUv; in float vAw; uniform float uLevel; uniform vec3 uDeep,uShal; uniform sampler2D uMacro; uniform float uKind; uniform float uGlowE;
vec3 skyRef(vec3 r){ float t=pow(sat1(r.y),.42); vec3 c=mix(uHor,uZen,t); float s=max(0.,dot(r,uSunDir)); c+=uGlow*(pow(s,6.)*.45+pow(s,60.)*.8);
  vec2 q=r.xz/(r.y+.16)*.13+uCloud.zw*.6; float n=textureLod(uNoise,q,2.).r; c=mix(c,(uHor*.8+uSunCol*.16),smoothstep(.45,.75,n)*uCloud.x*.7*smoothstep(.0,.25,r.y)); return c; }
void main(){
 vec3 V=uCam-vP; float D=length(V); V/=D;
 #if KIND==0
 float dp=uLevel-terrainH(vP.xz); if(dp<-.12) discard;
 #ifdef LIDW
 if(length((vP.xz-vec2(-455.,8.))/vec2(86.,40.))>1.) discard;
 #endif
 #else
 float dp=vUv.y;
 #endif
 float nf=1./(1.+D*.012); vec2 f=vP.xz;
 #if KIND==2
 vec2 fl=vec2(vUv.x*3.,vUv.y); 
 #endif
 #if KIND==1
 f=vec2(vUv.x*1.6,vUv.y*.35-uTime*.55);
 vec2 a=textureLod(uNoise,f*.35,0.).ga-.5, b=textureLod(uNoise,f*vec2(.8,.5)+.4,0.).ag-.5; vec2 nn=(a+b)*.55; dp=mix(.05,.55,1.-abs(vUv.x*2.-1.));
 #else
 vec2 a=texture(uNoise,f*.021+vec2(uTime*.009,uTime*.006)).rg-.5, b=texture(uNoise,f*.047-vec2(uTime*.013,-uTime*.008)).gr-.5, c2=texture(uNoise,f*.17+vec2(-uTime*.03,uTime*.024)).ag-.5; vec2 nn=(a*.55+b*.5+c2*.34*smoothstep(90.,10.,D))*uAmp*(.10+.90*nf*nf);
 #endif
 vec3 n=normalize(vec3(nn.x,1.,nn.y)); vec3 r=reflect(-V,n); r.y=sqrt(r.y*r.y+.0045);
 float fr=.025+.975*pow(1.-max(0.,dot(n,V)),5.); fr=mix(fr,1.,.0);
 vec3 rc=skyRef(normalize(r));
 #if REFL>0 && KIND==0
 { float st=3.5; vec3 q=vP; float hit=0.; vec3 qh=q; float j=hash12(gl_FragCoord.xy)*.7+.6; q+=r*st*j; for(int i=0;i<REFL;i++){ float th=terrainH(q.xz); float dq=th-q.y; if(th>uLevel+.3){ float hh=sat1(dq*.5/(1.+.02*distance(q,vP))+.35); if(hh>hit){ hit=hh; qh=q; } } if(hit>.99) break; q+=r*st; st*=1.42; if(q.y>205.) break; }
   if(hit>0.01){ q=qh; vec3 m=texture(uMacro,q.xz/1536.+.5).rgb; vec4 nt=textureLod(uNT,q.xz/1536.+.5,1.); vec3 tn=vec3(nt.x*2.-1.,0.,nt.y*2.-1.); tn.y=sqrt(max(.03,1.-dot(tn.xz,tn.xz))); float fs=textureLod(uFar,q.xz/1536.+.5,0.).r; vec3 cc=m*m*(uSunCol*max(0.,dot(tn,uSunDir))*smoothstep(-1.,2.,q.y-fs+.5)+ambient(tn)); rc=mix(rc,applyFog(cc,q),hit); } }
 #endif
 float sh=sunShadow(vP+vec3(0,.4,0),vec3(0,1,0));
 vec3 hv=normalize(V+uSunDir); float sp=pow(max(0.,dot(normalize(vec3(nn.x*1.3,1.,nn.y*1.3)),hv)),420.)*3.6+pow(max(0.,dot(n,hv)),90.)*.10*nf; 
 float a1=1.-exp(-max(dp,0.)*uAbs); vec3 body=mix(uShal,uDeep,1.-exp(-max(dp,0.)*uAbs*.45))*(ambient(vec3(0,1,0))*.9+uSunCol*sh*max(.1,uSunDir.y)*.55);
 vec3 c=mix(body,rc,fr); c+=uSunCol*sp*sh; float al=mix(a1,1.,fr);
 #if KIND==0
 float fm=texture(uNoise,vP.xz*.13+nn*.12).a*.6+texture(uNoise,vP.xz*.045-uTime*.01).g*.55; float w1=sin(dp*3.4-uTime*.9+fm*3.2)*.5+.5; float foam=smoothstep(1.5,.0,dp)*smoothstep(.52,.86,fm*.62+w1*.42+smoothstep(.5,.0,dp)*.33)*uFoam; foam=max(foam,smoothstep(.20,.0,dp)*.55*uFoam);
 c=mix(c,(uSunCol*sh*max(.2,uSunDir.y)*.9+ambient(vec3(0,1,0)))*.85,sat1(foam)); al=max(al,foam);
 al*=smoothstep(-.1,.05,dp);
 #endif
 #if KIND==1
 float fo=texture(uNoise,f*vec2(.7,.6)).a*.6+texture(uNoise,f*vec2(1.6,.9)+.3).g*.5; vec3 gn=normalize(cross(dFdx(vP),dFdy(vP))); float stp=1.-abs(gn.y); float e=smoothstep(.72,1.02,fo+pow(abs(vUv.x*2.-1.),3.)*.22+smoothstep(.12,.5,stp)*.55); c=mix(c,(uSunCol*sh*.5+ambient(vec3(0,1,0)))*.95,e*.8); al=max(.62,e)*smoothstep(1.,.82,abs(vUv.x*2.-1.))*smoothstep(.0,.5,vP.y);
 #endif
 #if KIND==2
 float y=vUv.y*6.-uTime*2.6; float s=texture(uNoise,vec2(vUv.x*1.4,y*.10)).a*.65+texture(uNoise,vec2(vUv.x*3.1+.4,y*.19)).g*.55; float e=smoothstep(.42,.86,s); c=(uSunCol*sh*.55+ambient(vec3(0,.4,1))*1.1)*mix(vec3(.55,.72,.78),vec3(1.),e); al=(.35+.65*e)*smoothstep(1.,.62,abs(vUv.x*2.-1.))*smoothstep(0.,.05,vUv.y);
 #endif
 c+=pointLights(vP,n,.6)*.35+uGlowE*vec3(1.,.72,.34)*exp(-abs(dp-3.)*.3);
 c=dreamSat(c,vAw); c=bellWave(c,vP); vec3 fc=applyFog(c,vP); outColor=vec4(fc,al);
}`;
const VS = /* glsl */`
out vec3 vP; out vec2 vUv; out float vAw; uniform float uLevel;
void main(){ vec4 w=modelMatrix*vec4(position,1.); 
#if KIND==0
 float d=distance(w.xz,uCam.xz); w.y=uLevel+(textureLod(uNoise,w.xz*.012+uTime*.012,0.).r-.5)*uAmp*.55*smoothstep(260.,20.,d);
#endif
 vP=w.xyz; vUv=uv; vAw=awakeAt(w.xz); gl_Position=projectionMatrix*viewMatrix*w; }`;
export function waterMat(kind, o) { return mat({ transparent: true, depthWrite: false, side: THREE.DoubleSide, defines: { ...(o.lid ? { LIDW: 1 } : {}), KIND: kind, REFL: kind === 0 && Q.refl ? (Q.tier > 1 ? 16 : 9) : 0, uAmp: (o.amp ?? 1).toFixed(3), uAbs: (o.abs ?? .5).toFixed(3), uFoam: (o.foam ?? 1).toFixed(3) }, uniforms: { uLevel: { value: o.y || 0 }, uDeep: { value: new THREE.Color(...o.deep) }, uShal: { value: new THREE.Color(...o.shal) }, uKind: { value: kind }, uGlowE: { value: 0 } }, vs: VS, fs: FS }); }
export class Water {
  constructor(scene) {
    this.items = [];
    // sea: polar grid that follows the camera
    const g = new THREE.BufferGeometry(), p = [], idx = [], A = 72, R = 34; for (let r = 0; r <= R; r++) { const rr = r === 0 ? 0 : 3 * Math.pow(1.232, r); for (let a = 0; a < A; a++) { const t = a / A * 6.28318; p.push(Math.cos(t) * rr, 0, Math.sin(t) * rr); } }
    for (let r = 0; r < R; r++) for (let a = 0; a < A; a++) { const b = (a + 1) % A, i = r * A + a, j = r * A + b, k = i + A, l = j + A; idx.push(i, j, k, j, l, k); }
    g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(p.length / 3 * 2), 2)); g.setIndex(idx);
    this.sea = new THREE.Mesh(g, waterMat(0, { y: 0, deep: [.012, .055, .075], shal: [.06, .20, .19], amp: 1.05, abs: .42 })); this.sea.frustumCulled = false; this.sea.renderOrder = 2; scene.add(this.sea);
    const plane = (x, z, w, h, o) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h, 24, 24).rotateX(-Math.PI / 2), waterMat(0, o)); m.position.set(x, o.y, z); m.renderOrder = 3; scene.add(m); return m; };
    this.lid = plane(-438, 24, 160, 64, { lid: 1, y: LIDY, deep: [.02, .05, .06], shal: [.12, .17, .14], amp: .22, abs: .30, foam: .35 });
    this.fen = plane(318, 82, 150, 124, { y: BAKED.fenY + .12, deep: [.02, .03, .018], shal: [.07, .075, .035], amp: .16, abs: 1.1, foam: .12 });
    const smat = waterMat(1, { deep: [.02, .07, .08], shal: [.08, .16, .14], abs: 1.4, foam: 1 }); this.streams = [];
    for (const k in BAKED.streams) { let s = BAKED.streams[k]; { const e = s.findIndex((q, i) => i > 6 && q[2] < .12); if (e > 0) s = s.slice(0, e + 1); } const P = [], Uv = [], I = []; let L = 0; const w = k === 'tear' ? 2.6 : k === 'nan' ? 2.3 : 2.4;
      for (let i = 0; i < s.length; i++) { const a = s[Math.max(0, i - 1)], b = s[Math.min(s.length - 1, i + 1)], dx = b[0] - a[0], dz = b[1] - a[1], q = 1 / Math.hypot(dx, dz), nx = -dz * q, nz = dx * q; if (i) L += Math.hypot(s[i][0] - s[i - 1][0], s[i][1] - s[i - 1][1], s[i][2] - s[i - 1][2]); const y = Math.max(s[i][2] - .06, -.05), ww = w * (1 + .25 * Math.sin(i * 1.7)); P.push(s[i][0] - nx * ww, y, s[i][1] - nz * ww, s[i][0] + nx * ww, y, s[i][1] + nz * ww); Uv.push(0, L, 1, L); if (i) { const o = i * 2; I.push(o - 2, o - 1, o, o - 1, o + 1, o); } }
      const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); sg.setAttribute('uv', new THREE.Float32BufferAttribute(Uv, 2)); sg.setIndex(I); const m = new THREE.Mesh(sg, smat); m.renderOrder = 3; scene.add(m); this.streams.push(m); }
  }
  setLid(y) { this.lid.material.uniforms.uLevel.value = y; this.lid.position.y = y; }
  update(cam) { this.sea.position.set(cam.position.x, 0, cam.position.z); const c = cam.position; this.lid.visible = Math.hypot(c.x + 438, c.z - 24) < 520 && c.y > 20; this.fen.visible = Math.hypot(c.x - 318, c.z - 82) < 420; }
}
