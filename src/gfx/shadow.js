import * as THREE from 'three';
import { U, Q, FS_COMMON, VS_COMMON } from './common.js';
import { FSQuad } from './fsq.js';
// near: one sun map that follows the player. far: terrain "shadow height" field, so mountains shade the whole isle.
export class Shadows {
  constructor() {
    this.scene = new THREE.Scene(); this.scene.matrixWorldAutoUpdate = true; this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 1, 600); this.size = Q.shadow; this.ext = 58;
    this.rt = new THREE.WebGLRenderTarget(this.size, this.size, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, format: THREE.RedFormat, type: THREE.UnsignedByteType }); const d = new THREE.DepthTexture(this.size, this.size, THREE.UnsignedIntType); d.compareFunction = THREE.LessEqualCompare; d.minFilter = d.magFilter = THREE.LinearFilter; this.rt.depthTexture = d; U.uShadow.value = d; U.uShadowTx.value = 1 / this.size;
    this.far = new THREE.WebGLRenderTarget(512, 512, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }); U.uFar.value = this.far.texture;
    this.fq = new FSQuad(`uniform sampler2D uHT; uniform vec3 uSunDir; float th(vec2 p){ vec2 h=textureLod(uHT,p/1536.+.5,0.).rg; return h.r+h.g; }
      void main(){ vec2 p=(vUv-.5)*1536.; vec2 d=uSunDir.xz; float l=length(d); d/=max(l,1e-3); float tn=uSunDir.y/max(l,1e-3); float m=-60.; float t=5.; for(int i=0;i<56;i++){ m=max(m,th(p+d*t)-t*tn); t*=1.092; t+=1.2; } o=vec4(m,0.,0.,1.); }`, { uHT: U.uHT, uSunDir: U.uSunDir });
    this.last = new THREE.Vector3(9, 9, 9); this.lastF = new THREE.Vector3(9, 9, 9); this.v = new THREE.Vector3(); this.tick = 0; this.b = new THREE.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1);
  }
  update(r, focus, force) {
    const s = U.uSunDir.value; if (force || this.lastF.distanceToSquared(s) > .00006) { this.lastF.copy(s); this.fq.render(r, this.far); }
    this.tick++; if (!force && Q.tier < 2 && this.tick % 2) return; const c = this.cam, e = this.ext; c.left = c.bottom = -e; c.right = c.top = e; c.near = 1; c.far = 420; c.updateProjectionMatrix();
    c.position.copy(focus).addScaledVector(s, 210); c.up.set(0, 1, 0); c.lookAt(focus); c.updateMatrixWorld(); // snap to texels so edges do not swim
    const tx = 2 * e / this.size, v = this.v.copy(focus).applyMatrix4(c.matrixWorldInverse), ox = v.x - Math.round(v.x / tx) * tx; const q = this.v.set(0, 0, 0).applyMatrix4(c.matrixWorldInverse); const dx = q.x - Math.round(q.x / tx) * tx, dy = q.y - Math.round(q.y / tx) * tx; c.translateX(dx); c.translateY(dy); c.updateMatrixWorld();
    U.uShadowM.value.copy(this.b).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse); r.setRenderTarget(this.rt); r.clear(true, true, false); r.render(this.scene, c); r.setRenderTarget(null);
  }
  add(mesh, m) { const k = mesh.isInstancedMesh ? new THREE.InstancedMesh(mesh.geometry, m || depthMat(), mesh.count) : new THREE.Mesh(mesh.geometry, m || depthMat()); if (mesh.isInstancedMesh) k.instanceMatrix = mesh.instanceMatrix; k.matrixAutoUpdate = false; k.matrix = mesh.matrix; k.matrixWorldAutoUpdate = false; k.matrixWorld = mesh.matrixWorld; k.frustumCulled = mesh.frustumCulled; k.userData.src = mesh; this.scene.add(k); return k; }
}
let dm = null;
export function depthMat() { return dm || (dm = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1.6, polygonOffsetUnits: 3, colorWrite: false, vertexShader: `void main(){ vec4 p=vec4(position,1.);
#ifdef USE_INSTANCING
 p=instanceMatrix*p;
#endif
 gl_Position=projectionMatrix*viewMatrix*modelMatrix*p; }`, fragmentShader: `precision mediump float; layout(location=0) out vec4 o; void main(){ o=vec4(1.); }` })); }
