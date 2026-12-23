import * as THREE from 'three';
import { U, Q } from './common.js';
import { FSQuad } from './fsq.js';
export class Post {
  constructor(r) {
    this.r = r; this.g = { uExp: { value: 1 }, uLift3: { value: new THREE.Vector3(0, 0, 0) }, uGain3: { value: new THREE.Vector3(1, 1, 1) }, uSatG: { value: 1.08 }, uVig: { value: .9 }, uFade: { value: 0 }, uFadeCol: { value: new THREE.Color(0, 0, 0) }, uDream: { value: 0 }, uBloom: { value: .9 }, uRays: { value: 0 }, uSunSS: { value: new THREE.Vector2(.5, .5) }, uBars: { value: 0 }, uPulse: { value: 0 }, uFlash: { value: 0 } };
    const T = n => ({ value: n }); this.uSrc = T(null); this.uTx = T(new THREE.Vector2()); this.uRad = T(1);
    this.down = new FSQuad(`uniform sampler2D uSrc; uniform vec2 uTx; void main(){ vec3 a=texture(uSrc,vUv+uTx*vec2(-1.,-1.)).rgb,b=texture(uSrc,vUv+uTx*vec2(1.,-1.)).rgb,c=texture(uSrc,vUv+uTx*vec2(-1.,1.)).rgb,d=texture(uSrc,vUv+uTx*vec2(1.,1.)).rgb,e=texture(uSrc,vUv).rgb;
#ifdef FIRST
 #define K(x) x/(1.+max(x.r,max(x.g,x.b))*.35)
 vec3 s=(K(a)+K(b)+K(c)+K(d))*.18+K(e)*.28; float l=max(s.r,max(s.g,s.b)); s*=smoothstep(.55,1.5,l)+.05; s=min(s,vec3(9.)); o=vec4(s,texture(uSrc,vUv).a);
#else
 o=vec4((a+b+c+d)*.18+e*.28,1.);
#endif
 }`, { uSrc: this.uSrc, uTx: this.uTx }); this.down1 = new FSQuad(this.down.mat.fragmentShader.split('#define smoothstep ss_\n')[1], { uSrc: this.uSrc, uTx: this.uTx }, { defines: { FIRST: 1 } });
    this.up = new FSQuad(`uniform sampler2D uSrc; uniform vec2 uTx; uniform float uRad; void main(){ vec2 d=uTx*uRad; vec3 c=texture(uSrc,vUv).rgb*4.; c+=(texture(uSrc,vUv+vec2(d.x,0.)).rgb+texture(uSrc,vUv-vec2(d.x,0.)).rgb+texture(uSrc,vUv+vec2(0.,d.y)).rgb+texture(uSrc,vUv-vec2(0.,d.y)).rgb)*2.; c+=texture(uSrc,vUv+d).rgb+texture(uSrc,vUv-d).rgb+texture(uSrc,vUv+vec2(d.x,-d.y)).rgb+texture(uSrc,vUv+vec2(-d.x,d.y)).rgb; o=vec4(c/16.,1.); }`, { uSrc: this.uSrc, uTx: this.uTx, uRad: this.uRad }, { blending: THREE.AdditiveBlending });
    this.ray = new FSQuad(`uniform sampler2D uSrc; uniform vec2 uSunSS; uniform float uRad; void main(){ vec2 d=(uSunSS-vUv)*uRad/10.; vec2 p=vUv; vec3 c=vec3(0.); float w=1.,t=0.; for(int i=0;i<10;i++){ vec4 s=texture(uSrc,p); c+=(uRad>.5?s.rgb*smoothstep(.2,1.,s.a)*exp(-dot(uSunSS-p,uSunSS-p)*5.):s.rgb)*w; t+=w; w*=.93; p+=d; } o=vec4(c/t,1.); }`, { uSrc: this.uSrc, uSunSS: this.g.uSunSS, uRad: this.uRad });
    this.comp = new FSQuad(`uniform sampler2D uSrc,uBl,uRy; uniform float uExp,uSatG,uVig,uFade,uDream,uBloom,uRays,uTime,uAsp,uBars,uPulse,uFlash; uniform vec3 uLift3,uGain3,uFadeCol; uniform vec2 uSunSS; uniform vec2 uTx;
 vec3 film(vec3 x){ mat3 a=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777); mat3 b=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602); x=a*x; x=(x*(x+.0245786)-.000090537)/(x*(.983729*x+.4329510)+.238081); return clamp(b*x,0.,1.); }
 float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
 void main(){ vec2 uv=vUv; vec2 c=uv-.5; float r2=dot(c*vec2(uAsp,1.)/max(uAsp,1.),c*vec2(uAsp,1.)/max(uAsp,1.))*2.6; if(uPulse>0.){ float d=length(c*vec2(uAsp,1.)); float w=uPulse*1.5-d; uv-=normalize(c+1e-4)*exp(-w*w*60.)*.022*(1.-uPulse); }
 vec3 x; float ca=(.0010+uDream*.006)*r2; if(ca>.0004){ x.r=texture(uSrc,uv+c*ca).r; x.g=texture(uSrc,uv).g; x.b=texture(uSrc,uv-c*ca).b; } else x=texture(uSrc,uv).rgb;
 #ifdef SHARP
 vec3 nb=texture(uSrc,uv+vec2(uTx.x,0.)).rgb+texture(uSrc,uv-vec2(uTx.x,0.)).rgb+texture(uSrc,uv+vec2(0.,uTx.y)).rgb+texture(uSrc,uv-vec2(0.,uTx.y)).rgb; x=max(x+(x-nb*.25)*.32/(1.+abs(x-nb*.25)*2.),0.);
 #endif
 vec3 bl=texture(uBl,uv).rgb; x+=bl*uBloom*.16*(1.+uDream); x+=texture(uRy,uv).rgb*uRays;
 x*=uExp*(1.-uVig*.55*smoothstep(.18,1.25,r2)); x+=uFlash*vec3(1.,.86,.6)*(.2+bl*.3);
 x=film(x*1.12); float l=dot(x,vec3(.2126,.7152,.0722)); { float mx=max(x.r,max(x.g,x.b)),mn=min(x.r,min(x.g,x.b)),s=(mx-mn)/(mx+1e-4),gw=smoothstep(.62,.98,x.g/(x.r+1e-4))*smoothstep(1.02,.7,x.b/(x.g+1e-4)); float k=smoothstep(.04,.30,l); x=mix(vec3(l),x,uSatG*(1.-gw*(.05+.17*k)*smoothstep(.35,.85,s)-.10*smoothstep(.75,1.,s)*k)); x*=mix(vec3(1.),vec3(.97,.94,.98),gw*k); } x=x*uGain3+uLift3*(1.-x)*(1.-l); x=pow(max(x,0.),vec3(1./2.2)); x=mix(x,x*x*(3.-2.*x),.34);
 x+=(h(gl_FragCoord.xy+fract(uTime)*61.)-.5)*.018; x=mix(x,uFadeCol,uFade); float b=uBars*.5*max(0.,1.-uAsp/2.35)*1.; if(abs(c.y)>.5-b) x=vec3(0.); o=vec4(x,1.); }`, { uSrc: T(null), uBl: T(null), uRy: T(null), uTime: U.uTime, uAsp: T(1), uTx: T(new THREE.Vector2()), ...this.g }, { defines: Q.tier > 0 ? { SHARP: 1 } : {} });
    this.dbs = new THREE.Vector2(); this.w = 0;
  }
  resize(w, h) {
    w = Math.max(2, w | 0); h = Math.max(2, h | 0); if (w === this.w && h === this.h) return; this.w = w; this.h = h; for (const t of [this.rt, ...(this.ch || []), this.ry1, this.ry2]) t?.dispose(); const o = { type: THREE.HalfFloatType, format: THREE.RGBAFormat, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter };
    this.rt = new THREE.WebGLRenderTarget(w, h, { ...o, depthBuffer: true, samples: Q.msaa }); this.ch = []; let a = w, b = h; for (let i = 0; i < 6; i++) { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); this.ch.push(new THREE.WebGLRenderTarget(a, b, o)); } const c = this.ch[1]; this.ry1 = new THREE.WebGLRenderTarget(c.width, c.height, o); this.ry2 = new THREE.WebGLRenderTarget(c.width, c.height, o);
  }
  render(scene, cam, target) {
    const r = this.r; r.setRenderTarget(this.rt); r.clear(); r.render(scene, cam); const n = this.ch.length;
    let src = this.rt; for (let i = 0; i < n; i++) { this.uSrc.value = src.texture; this.uTx.value.set(1 / src.width, 1 / src.height); (i ? this.down : this.down1).render(r, this.ch[i]); src = this.ch[i]; }
    const S = U.uSunDir.value, v = this._v || (this._v = new THREE.Vector3()); v.copy(S).multiplyScalar(300).add(cam.position).project(cam); const fr = S.dot(cam.getWorldDirection(this._d || (this._d = new THREE.Vector3()))), on = fr > .05 && Q.tier > 0 && U.uInside.value < .5; const off = Math.max(Math.abs(v.x), Math.abs(v.y)); this.g.uRays.value = on ? .34 * Math.min(1, fr * 2) * Math.max(0, 1 - Math.max(0, off - 1) * .9) * (1 - U.uNight.value * .6) : 0; this.g.uSunSS.value.set(v.x * .5 + .5, v.y * .5 + .5);
    if (this.g.uRays.value > .01) { this.uSrc.value = this.ch[0].texture; this.uRad.value = .9; this.ray.render(r, this.ry1); this.uSrc.value = this.ry1.texture; this.uRad.value = .12; this.ray.render(r, this.ry2); }
    const ac = r.autoClear; r.autoClear = false; for (let i = n - 1; i > 0; i--) { const s = this.ch[i]; this.uSrc.value = s.texture; this.uTx.value.set(1 / s.width, 1 / s.height); this.uRad.value = 1; this.up.render(r, this.ch[i - 1]); } r.autoClear = ac;
    const u = this.comp.mat.uniforms; u.uSrc.value = this.rt.texture; u.uBl.value = this.ch[0].texture; u.uRy.value = this.ry2.texture; u.uAsp.value = this.w / this.h; u.uTx.value.set(1 / this.w, 1 / this.h); this.comp.render(r, target || null);
  }
}
