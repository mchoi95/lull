// Shared uniforms + the one lighting model every surface on Lull uses.
import * as THREE from 'three';
export const NPL = 6;
export const U = {
  uTime: { value: 0 }, uDt: { value: 0 }, uCam: { value: new THREE.Vector3() }, uPlayer: { value: new THREE.Vector4() },
  uSunDir: { value: new THREE.Vector3(.4, .5, .3) }, uSunCol: { value: new THREE.Color() }, uSkyAmb: { value: new THREE.Color() }, uHorAmb: { value: new THREE.Color() }, uGndAmb: { value: new THREE.Color() },
  uFogCol: { value: new THREE.Color() }, uFogSun: { value: new THREE.Color() }, uFog: { value: new THREE.Vector4(.002, .02, 0, 1) }, // density, height falloff, base height, max
  uMist: { value: new THREE.Vector4(0, 0, 0, 0) },                                                        // local ground mist: amount, top height
  uZen: { value: new THREE.Color() }, uHor: { value: new THREE.Color() }, uGlow: { value: new THREE.Color() },
  uMoonDir: { value: new THREE.Vector3(0, 1, 0) }, uNight: { value: 0 }, uCloud: { value: new THREE.Vector4(.5, .5, 0, 0) },
  uHT: { value: null }, uNT: { value: null }, uFar: { value: null }, uMacro: { value: null }, uMask1: { value: null }, uMask2: { value: null },
  uMats: { value: null }, uMatN: { value: null }, uNoise: { value: null }, uLeaves: { value: null },
  uShadow: { value: null }, uShadowM: { value: new THREE.Matrix4() }, uShadowOn: { value: 1 }, uShadowTx: { value: 1 / 2048 },
  uAwake: { value: Array.from({ length: 6 }, () => new THREE.Vector4(0, 0, 0, 0)) },
  uPL: { value: Array.from({ length: NPL * 2 }, () => new THREE.Vector4(0, -999, 0, 0)) },
  uWave: { value: new THREE.Vector4(0, 0, -1, 0) }, uWaveCol: { value: new THREE.Color(1, .8, .5) },
  uLant: { value: new THREE.Vector4(0, -999, 0, 0) }, uWind: { value: new THREE.Vector4(.8, .6, 1, 0) },
  uInside: { value: 0 }, uWet: { value: 0 }, uLift: { value: new THREE.Vector4(0, 0, 0, 0) }, uHoles: { value: Array.from({ length: 4 }, () => new THREE.Vector4(9999, 9999, 0, 0)) },
  uSat: { value: 1 }, uSnowfall: { value: 0 },
};
export const VS_COMMON = /* glsl */`
precision highp float; precision highp sampler2D;
uniform float uTime; uniform vec3 uCam; uniform vec4 uPlayer; uniform sampler2D uHT; uniform sampler2D uNT; uniform sampler2D uNoise;
uniform vec4 uAwake[6]; uniform vec4 uWind; uniform vec4 uLift; uniform vec4 uWave;
float handMask(vec2 p){ vec2 d=(p-vec2(-312.,346.))/vec2(1.12,1.); return smoothstep(74.,58.,length(d)); }
float terrainH(vec2 p){ vec2 h=textureLod(uHT,p/1536.+.5,0.).rg; return h.r+h.g; }
float awakeAt(vec2 p){ float a=0.; for(int i=0;i<6;i++){ vec4 q=uAwake[i]; a=max(a,q.w*smoothstep(q.z,q.z*.72-1.,distance(p,q.xy))); } return a; }
vec3 windAt(vec3 p,float k){ vec2 q=p.xz*.021-uWind.xy*uTime*.11; float g=textureLod(uNoise,q,0.).r; float f=textureLod(uNoise,p.xz*.09-uWind.xy*uTime*.31,0.).g; float s=uWind.z*(.25+1.5*g*g+.45*f)*k; return vec3(uWind.x*s,-.18*s*s,uWind.y*s); }
`;
export const FS_COMMON = /* glsl */`
precision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DShadow; precision highp sampler2DArray;
uniform float uTime; uniform vec3 uCam; uniform vec4 uPlayer;
uniform vec3 uSunDir,uSunCol,uSkyAmb,uHorAmb,uGndAmb,uFogCol,uFogSun,uZen,uHor,uGlow,uMoonDir; uniform vec4 uFog,uMist,uCloud; uniform float uNight,uInside,uWet,uSat;
uniform sampler2D uHT,uNT,uFar,uNoise; uniform sampler2DArray uMats; uniform sampler2DArray uMatN; uniform sampler2DShadow uShadow; uniform mat4 uShadowM; uniform float uShadowOn,uShadowTx;
uniform vec4 uPL[${NPL * 2}]; uniform vec4 uWave; uniform vec3 uWaveCol; uniform vec4 uLant;
float sat1(float x){ return clamp(x,0.,1.); }
float hash12(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float luma(vec3 c){ return dot(c,vec3(.299,.587,.114)); }
float terrainH(vec2 p){ vec2 h=textureLod(uHT,p/1536.+.5,0.).rg; return h.r+h.g; }
float cloudShade(vec3 p){ vec2 q=(p.xz+uSunDir.xz/max(.18,uSunDir.y)*(120.-p.y))*.00165+uCloud.zw; float n=textureLod(uNoise,q,0.).r*.65+textureLod(uNoise,q*2.7+.3,0.).r*.35; return mix(1.,.38,smoothstep(.5,.72,n)*uCloud.y); }
float sunShadow(vec3 p,vec3 n){
  float fs=textureLod(uFar,p.xz/1536.+.5,0.).r; float s=smoothstep(-1.2,2.6,p.y+.6-fs);
  #ifndef NO_SM
  vec4 q=uShadowM*vec4(p+n*.09,1.); vec2 e=abs(q.xy-.5)*2.; float edge=smoothstep(1.,.86,max(e.x,e.y))*uShadowOn;
  if(edge>0.&&s>0.&&q.z<1.){ float r=0.;
    #if SHQ>1
    float a=hash12(gl_FragCoord.xy)*6.283; vec2 rx=vec2(cos(a),sin(a))*uShadowTx*1.5, ry=vec2(-rx.y,rx.x);
    r=(texture(uShadow,vec3(q.xy+rx,q.z))+texture(uShadow,vec3(q.xy-rx,q.z))+texture(uShadow,vec3(q.xy+ry,q.z))+texture(uShadow,vec3(q.xy-ry,q.z))+texture(uShadow,q.xyz))*.2;
    #else
    r=texture(uShadow,q.xyz);
    #endif
    s*=mix(1.,r,edge); }
  #endif
  return s*cloudShade(p)*(1.-uInside);
}
vec3 pointLights(vec3 p,vec3 n,float wrap){ vec3 r=vec3(0.); for(int i=0;i<${NPL};i++){ vec4 a=uPL[i*2]; vec3 d=a.xyz-p; float l2=dot(d,d); float rr=a.w*a.w; if(l2<rr){ float l=sqrt(l2); float at=1.-l2/rr; at*=at; r+=uPL[i*2+1].rgb*at/(1.+l2*.22)*max(0.,(dot(n,d/max(l,.01))+wrap)/(1.+wrap)); } } return r; }
vec3 ambient(vec3 n){ float u=n.y*.5+.5; vec3 a=mix(uGndAmb,uSkyAmb,u*u*(3.-2.*u)); a+=uHorAmb*(1.-abs(n.y)*.7)*(.75+.35*dot(normalize(n.xz+1e-4),normalize(uSunDir.xz+1e-4))); return a; }
vec3 skyFog(vec3 v){ float s=max(0.,dot(v,uSunDir)); return mix(uFogCol,uFogSun,s*s*s*.55+pow(s,24.)*.35); }
vec3 applyFog(vec3 c,vec3 p){ vec3 d=p-uCam; float l=length(d); vec3 v=d/max(l,1e-3);
  float k=uFog.y; float h0=uCam.y-uFog.z; float dy=v.y*l; float f=uFog.x*exp(-max(h0,-20.)*k)*(abs(dy*k)>1e-3?(1.-exp(-clamp(dy*k,-30.,30.)))/(dy*k):1.)*l;
  float lk=l*.001; f+=uFog.w*lk+lk*lk*lk*.42*(1.-uNight*.4); float a=1.-exp(-f);
  if(uMist.x>0.){ float n=textureLod(uNoise,p.xz*.008+uTime*.004,0.).r; float m=smoothstep(uMist.y+3.,uMist.y-5.,p.y+n*7.-3.)*uMist.x*smoothstep(3.,42.,l); a=max(a,m*.86); }
  a*=1.-uInside*.96; return mix(c,skyFog(v),clamp(a,0.,1.)); }
vec3 bellWave(vec3 c,vec3 p){ if(uWave.z>0.){ float d=distance(p.xz,uWave.xy)-uWave.z; float w=exp(-d*d*.018)+.35*exp(-abs(d+9.)*.12)*step(d,0.); c+=uWaveCol*w*uWave.w*(.35+luma(c)*2.2); } return c; }
vec3 dreamSat(vec3 c,float awake){ float g=luma(c); return mix(mix(vec3(g)*vec3(.95,1.,1.06),c,.74),c*vec3(1.03,1.02,.99),awake); }
vec3 matN(float l,vec2 uv){ vec3 t=texture(uMatN,vec3(uv,l)).xyz; return vec3(t.xy*2.-1.,t.z); }
vec3 uvFrame(vec3 n,vec3 p,vec2 uv,vec2 g){ vec3 dx=dFdx(p),dy=dFdy(p); vec2 ux=dFdx(uv),uy=dFdy(uv); vec3 r1=cross(dy,n),r2=cross(n,dx); vec3 T=r1*ux.x+r2*uy.x,B=r1*ux.y+r2*uy.y; float m=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20)); return normalize(n+(T*g.x+B*g.y)*m); }
`;
// smoothstep with its edges the wrong way round is undefined in the GLSL spec, and some phones take that literally
export const SSTEP = `precision highp float;
float ss_(float a,float b,float x){ float t=clamp((x-a)/(b-a),0.,1.); return t*t*(3.-2.*t); }
#define smoothstep ss_
`;
export function mat(o) {
  const defines = { SHQ: Q.shq, ...(o.defines || {}) };
  const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: SSTEP + VS_COMMON + o.vs, fragmentShader: SSTEP + FS_COMMON + (o.noOut ? '' : 'layout(location=0) out vec4 outColor;\n') + o.fs, uniforms: { ...U, ...(o.uniforms || {}) }, defines,
    transparent: !!o.transparent, depthWrite: o.depthWrite ?? !o.transparent, side: o.side ?? THREE.FrontSide, blending: o.blending ?? THREE.NormalBlending, vertexColors: !!o.vertexColors, alphaToCoverage: !!o.a2c, depthTest: o.depthTest ?? true, polygonOffset: !!o.po, polygonOffsetFactor: o.po || 0, polygonOffsetUnits: o.po || 0 });
  m.toneMapped = false; if (o.blending === THREE.AdditiveBlending) m.premultipliedAlpha = true; allMats.push(m); return m;
}
export const allMats = [];
export const Q = { tier: 2, shq: 2, shadow: 2048, msaa: 4, dpr: 1.5, grass: 1, trees: 1, refl: 1, view: 1 };
