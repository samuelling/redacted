// The house redacts itself behind you. And, in the corridor, the photograph you stop at comes into focus.
import * as THREE from 'three';
import { U } from './surface.js';
import { image, texture } from './zone.js';

let clock = 0; const SKIP = /^(tree|lamp|st_)/;
export function veil(z, dt, me) {
  clock += dt; if (clock < .3) return; clock = 0; if (!z?.props?.length || z.J.outdoor || z.J.nv) return; const hx = -Math.sin(me.yaw), hy = Math.cos(me.yaw), R = z.J.repeat; let hit = false;
  for (const P of z.props) {
    if (SKIP.test(P.name) || P.n < 5) continue; const all = P.name === 'photo', n = all ? P.n : Math.min(60, Math.ceil(P.n * .016));
    for (let k = 0; k < n; k++) { const i = P.base + (all ? k : Math.random() * P.n | 0), o = i * 16; if (z.L[o + 13]) continue; const dx = z.X[o + 3] - me.p.x, dy = z.X[o + 7] - me.p.y, dz = z.X[o + 11] - me.p.z, d = Math.hypot(dx, dy); if (d < (all ? 1.1 : 2.4) || d > (all ? 9 : 17) || Math.abs(dz) > 7) continue; if ((dx * hx + dy * hy) / d > (all ? -.05 : -.2)) continue; if (all) { if (!(z.seen ||= new Uint8Array(P.n))[k]) continue; } z.L[o + 13] = 255; hit = true; }
    if (all) { const s = z.seen ||= new Uint8Array(P.n); for (let k = 0; k < P.n; k++) if (!s[k]) { const o = (P.base + k) * 16, dx = z.X[o + 3] - me.p.x, dy = z.X[o + 7] - me.p.y, d = Math.hypot(dx, dy); if (d < 6.5 && (dx * hx + dy * hy) / d > .35) s[k] = 1; } }
  }
  if (hit) z.tL.needsUpdate = true;
}

const VS = `precision highp float; uniform mat4 modelMatrix, viewMatrix, projectionMatrix; in vec3 position; in vec2 uv; out vec2 v; void main(){ v = uv; gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(position, 1.); }`;
const FS = `precision highp float; in vec2 v; out vec4 o; uniform sampler2D t; uniform vec3 uE; uniform float uK, uFlat; uniform vec4 uCrop; void main(){ vec3 c = texture(t, uCrop.xy + vec2(v.x, 1. - v.y) * uCrop.zw).rgb; c = c * c * mix(vec3(1.), c, .2) * uE; o = vec4(uFlat > .5 ? c : c / (1. + max(c.r, max(c.g, c.b))), uK); }`;
export class Focus {
  constructor(q) { this.q = q; this.cache = new Map(); this.slots = [0, 1].map(() => { const m = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VS, fragmentShader: FS, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, uniforms: { t: { value: null }, uE: { value: new THREE.Vector3() }, uK: { value: 0 }, uFlat: U.uFlat, uCrop: { value: new THREE.Vector4(0, 0, 1, 1) } } }), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-.5, 0, -.5, .5, 0, -.5, .5, 0, .5, -.5, 0, .5]), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array([1, 0, 0, 0, 0, 1, 1, 1]), 2)); g.setIndex([1, 0, 3, 1, 3, 2]); const o = new THREE.Mesh(g, m); o.matrixAutoUpdate = false; o.frustumCulled = false; o.visible = false; o.renderOrder = 5; return { o, m, f: null, k: 0 }; }); this.group = new THREE.Group(); this.slots.forEach(s => this.group.add(s.o)); }
  attach(z) { if (this.z === z) return; this.z = z; this.slots.forEach(s => { s.f = null; s.k = 0; s.o.visible = false; }); if (!z?.J.frames || z.at) return; const P = z.props.find(p => p.name === 'photo'); z.at = new Int32Array(z.J.frames.length).fill(-1); for (let i = P.base; i < P.base + P.n; i++) z.at[z.L[i * 16 + 8] + 256 * z.L[i * 16 + 9]] = i; }
  step(dt, me) {
    const z = this.z; if (!z?.J.frames) return; const cp = Math.cos(me.pitch), d = [-Math.sin(me.yaw) * cp, Math.cos(me.yaw) * cp, Math.sin(me.pitch)], L = [];
    for (let i = 0; i < z.J.frames.length; i++) { const f = z.J.frames[i], x = f.c[0] - me.p.x, y = f.c[1] - me.p.y, w = f.c[2] - me.p.z, r = Math.hypot(x, y, w); if (r > 2.7 || -(x * f.n[0] + y * f.n[1]) / r < .25) continue; const a = (x * d[0] + y * d[1] + w * d[2]) / r; if (a > .80) L.push([a - r * .03, i]); } L.sort((a, b) => b[0] - a[0]); const want = L.slice(0, 2).map(l => l[1]);
    for (const s of this.slots) if (s.f !== null && (!want.includes(s.f) || z.L[z.at[s.f] * 16 + 13])) { s.k -= dt * 4; if (s.k <= 0) { s.f = null; s.o.visible = false; } }
    for (const i of want) { if (z.L[z.at[i] * 16 + 13]) continue; let s = this.slots.find(s => s.f === i); if (!s) { s = this.slots.find(s => s.f === null); if (!s) continue; const f = z.J.frames[i], t = this.get(f.f); if (!t.tex) continue; s.f = i; s.k = 0; const o = z.at[i] * 16, X = z.X, M = s.o.matrixWorld; M.set(X[o], X[o + 1], X[o + 2], X[o + 3] + f.n[0] * .0015, X[o + 4], X[o + 5], X[o + 6], X[o + 7] + f.n[1] * .0015, X[o + 8], X[o + 9], X[o + 10], X[o + 11], 0, 0, 0, 1); const e = z.L, a = e[o + 3] / 255, k = a * a * z.J.iscale, sh = Math.max(0, (e[o + 4] / 255 * 2 - 1) * f.n[0] + (e[o + 5] / 255 * 2 - 1) * f.n[1]); s.m.uniforms.uE.value.set((e[o] / 255) ** 2, (e[o + 1] / 255) ** 2, (e[o + 2] / 255) ** 2).multiplyScalar(k * (.62 + sh * 1.1)); const ir = t.w / t.h, fr = f.w / f.h, cw = ir > fr ? fr / ir : 1, ch = ir > fr ? 1 : ir / fr; s.m.uniforms.uCrop.value.set((1 - cw) / 2, (1 - ch) / 2, cw, ch); s.m.uniforms.t.value = t.tex; s.o.visible = true; } s.k = Math.min(1, s.k + dt * 3); }
    for (const s of this.slots) s.m.uniforms.uK.value = Math.max(0, s.k);
  }
  get(f) { let t = this.cache.get(f); if (!t) { t = {}; this.cache.set(f, t); image(`../v2/data/photos/${f}.jpg`).then(i => { t.w = i.width; t.h = i.height; t.tex = texture(i, { aniso: 4 }); }).catch(() => {}); if (this.cache.size > 24) for (const [k, v] of this.cache) if (v.tex && !this.slots.some(s => s.m.uniforms.t.value === v.tex)) { v.tex.dispose(); this.cache.delete(k); break; } } return t; }
}
