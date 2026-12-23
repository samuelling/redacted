// The people. Every one is flat black: no light falls on them, no air comes between. Bones and motion live in a texture, so a thousand cost little.
import * as THREE from 'three';
import { unpack, gunzip } from './zone.js';
import { U, LIGHT, OCT } from './surface.js';

const HEAD = /* glsl */`precision highp float; precision highp int; precision highp sampler2D;
uniform mat4 viewMatrix, projectionMatrix; uniform vec4 uQ; uniform sampler2D tM; uniform float uTime, uBody;
in vec4 iA, iB, iC;            // where and which way; clip start, length, phase, speed; size, and spare
vec3 turn(vec4 q, vec3 v){ return v + 2. * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
void bone(float f, int b, out vec4 q, out vec3 t){ int i = int(f); ivec2 p = ivec2((i & 15) * 64 + b * 2, i >> 4); q = texelFetch(tM, p, 0); t = texelFetch(tM, p + ivec2(1, 0), 0).xyz; }
void frames(out float a, out float b, out float k){ float f = mod(uTime * iB.w * 15. + iB.z, iB.y); float i = floor(f); k = f - i; a = uBody + iB.x + i; b = uBody + iB.x + mod(i + 1., iB.y); }
vec3 stand(vec3 p){ float c = cos(iA.w), s = sin(iA.w); p *= iC.x; return vec3(p.x * c - p.y * s, p.x * s + p.y * c, p.z) + iA.xyz; }
`;
const VS = HEAD + /* glsl */`
in vec4 position; in vec4 bones; in vec4 weights;
void main(){ vec3 p = uQ.xyz + position.xyz * uQ.w; float a, b, k; frames(a, b, k); vec3 o = vec3(0.); float w = 0.;
  for (int i = 0; i < NI; i++) { float g = weights[i]; if (g < .02) continue; vec4 q, r; vec3 t, u; bone(a, int(bones[i]), q, t); if (SMOOTH) { bone(b, int(bones[i]), r, u); if (dot(q, r) < 0.) r = -r; q = normalize(mix(q, r, k)); t = mix(t, u, k); } o += (turn(q, p) + t) * g; w += g; }
  gl_Position = projectionMatrix * viewMatrix * vec4(stand(o / w), 1.); }`;
const FS = `precision highp float; out vec4 o; uniform float uClip; void main(){ o = vec4(0., 0., 0., 1.); }`;
// things in their hands keep their own light
const HVS = HEAD + OCT + /* glsl */`
in vec4 position; in vec2 normal; in vec3 ihL; in vec3 ihD; uniform vec3 uJ, uOff; uniform float uBone, uFix; out vec3 vN, vW, vO, vON, vL, vD;
void main(){ vec3 p = uQ.xyz + position.xyz * uQ.w, n = unoct(normal); vO = p; vON = n; float a, b, k; frames(a, b, k); vec4 q, r; vec3 t, u; bone(a, int(uBone), q, t); bone(b, int(uBone), r, u); vec3 h = mix(turn(q, uJ) + t, turn(r, uJ) + u, k); h.z *= 1. - uFix; p += h + uOff; float c = cos(iA.w), s = sin(iA.w); vN = vec3(n.x * c - n.y * s, n.x * s + n.y * c, n.z); vW = stand(p); vL = ihL; vD = ihD; gl_Position = projectionMatrix * viewMatrix * vec4(vW, 1.); }`;
const HFS = /* glsl */`precision highp float; in vec3 vN, vW, vO, vON, vL, vD; out vec4 o; uniform vec3 uCol, uEmit, uEye; uniform float uFlat; uniform vec4 uAir; ${LIGHT}
void main(){ vec3 n = normalize(vN); float r = length(vD); vec3 e = vL * shape(dot(n, r > 1e-3 ? vD / r : n), r * 1.3); vec3 c = uCol * e + uEmit; vec3 q = abs(vO); if (uAir.w > 0.) c = mix(c, uAir.rgb, 1. - exp(-length(vW - uEye) * uAir.w)); o = vec4(uFlat > .5 ? c : c / (1. + max(c.r, max(c.g, c.b))), 1.); }`;

export class People {
  async load(base, v = '') {
    const [J, raw] = await Promise.all([fetch(`${base}data/people/people.json${v}`).then(r => r.json()), gunzip(`${base}data/people/people.bin${v}`)]); this.J = J; const A = i => unpack(raw, J.bin[i]), N = J.frames, NB = J.bones.length, q16 = A(J.q), p16 = A(J.p), nb = J.bodies.length, rows = Math.ceil(N / 16) * nb, D = new Uint16Array(1024 * rows * 4), H = THREE.DataUtils.toHalfFloat, X = new Float32Array(NB * 3), Q = new Float32Array(N * NB * 4);
    for (let i = 0; i < Q.length; i += 4) { const a = q16[i] / 32767, b = q16[i + 1] / 32767, c = q16[i + 2] / 32767, d = q16[i + 3] / 32767, l = 1 / Math.hypot(a, b, c, d); Q[i] = a * l; Q[i + 1] = b * l; Q[i + 2] = c * l; Q[i + 3] = d * l; }
    const hq = new Uint16Array(Q.length); for (let i = 0; i < Q.length; i++) hq[i] = H(Q[i]);
    const rot = (o, x, y, z) => { const qx = Q[o], qy = Q[o + 1], qz = Q[o + 2], w = Q[o + 3], cx = qy * z - qz * y + w * x, cy = qz * x - qx * z + w * y, cz = qx * y - qy * x + w * z; return [x + 2 * (qy * cz - qz * cy), y + 2 * (qz * cx - qx * cz), z + 2 * (qx * cy - qy * cx)]; };
    J.bodies.forEach((B, bi) => { B.base = bi * Math.ceil(N / 16) * 16; for (let f = 0; f < N; f++) { const row = (B.base + f) >> 4, col = ((B.base + f) & 15) * 64; X[0] = p16[f * 3] / 8192; X[1] = p16[f * 3 + 1] / 8192; X[2] = p16[f * 3 + 2] / 8192 * B.hip; for (let b = 0; b < NB; b++) { const o = (f * NB + b) * 4, j = B.J[b]; if (b) { const p = J.parent[b], k = B.J[p], r = rot((f * NB + p) * 4, j[0] - k[0], j[1] - k[1], j[2] - k[2]); X[b * 3] = X[p * 3] + r[0]; X[b * 3 + 1] = X[p * 3 + 1] + r[1]; X[b * 3 + 2] = X[p * 3 + 2] + r[2]; } const r = rot(o, j[0], j[1], j[2]), t = (row * 1024 + col + b * 2) * 4; D[t] = hq[o]; D[t + 1] = hq[o + 1]; D[t + 2] = hq[o + 2]; D[t + 3] = hq[o + 3]; D[t + 4] = H(X[b * 3] - r[0]); D[t + 5] = H(X[b * 3 + 1] - r[1]); D[t + 6] = H(X[b * 3 + 2] - r[2]); } } });
    this.tM = new THREE.DataTexture(D, 1024, rows, THREE.RGBAFormat, THREE.HalfFloatType); this.tM.needsUpdate = true; this.geo = J.bodies.map(B => B.lods.map(L => { const v = A(L.v), n = v.length / 3, p = new Uint16Array(n * 4); for (let i = 0; i < n; i++) { p[i * 4] = v[i * 3]; p[i * 4 + 1] = v[i * 3 + 1]; p[i * 4 + 2] = v[i * 3 + 2]; } return { q: L.q, p: new THREE.BufferAttribute(p, 4), b: new THREE.BufferAttribute(A(L.b), 4), w: new THREE.BufferAttribute(A(L.w), 4, true), i: new THREE.BufferAttribute(A(L.i), 1) }; })); return this;
  }
  index(name) { return typeof name === 'number' ? name : this.J.bodies.findIndex(b => b.name === name); }
}
const DIST = [7.5, 26];
export class Crowd {                       // the people of one zone
  constructor(people, list, zone, phone) {
    this.P = people; this.zone = zone; this.group = new THREE.Group(); this.group.matrixAutoUpdate = false; const J = people.J; this.f = list.map((d, i) => { const c = J.clips[d.c]; return { ...d, b: people.index(d.b), clip: c, x: d.p[0], y: d.p[1], z: d.p[2] || 0, yaw: d.r || 0, ph: (d.ph ?? (i * .618034 % 1)) * c.n, k: d.k || 1, sp: d.sp ?? 1, s: d.s || 0 }; }); this.dist = phone ? DIST.map(d => d * .6) : DIST;
    this.sets = people.geo.map((L, b) => L.map((g, l) => { const n = this.f.filter(f => f.b === b).length; if (!n) return null; const G = new THREE.InstancedBufferGeometry(); G.setAttribute('position', g.p); G.setAttribute('bones', g.b); G.setAttribute('weights', g.w); G.setIndex(g.i); const a = ['iA', 'iB', 'iC'].map(k => { const t = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); t.setUsage(THREE.DynamicDrawUsage); G.setAttribute(k, t); return t; }); const m = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VS, fragmentShader: FS, defines: { NI: l === 2 ? 2 : 4, SMOOTH: l < 2 ? 'true' : 'false' }, uniforms: { uQ: { value: new THREE.Vector4(...g.q) }, tM: { value: people.tM }, uTime: U.uTime, uBody: { value: J.bodies[b].base }, uClip: U.uClip }, side: THREE.DoubleSide }); const o = new THREE.Mesh(G, m); o.frustumCulled = false; o.matrixAutoUpdate = false; o.visible = false; o.renderOrder = -2; this.group.add(o); return { o, G, a, n: 0 }; }));
    this.held = {}; this.on = true;
  }
  hold(kind, { parts, bone, off, fix }) {  // give those marked with it the thing they carry
    const J = this.P.J, who = this.f.filter(f => f.held === kind); if (!who.length) return; const list = [];
    J.bodies.forEach((B, b) => { const n = who.filter(f => f.b === b).length; if (!n) return; const bi = J.bones.indexOf(bone); for (const p of parts) { const G = new THREE.InstancedBufferGeometry(); G.setAttribute('position', p.position); G.setAttribute('normal', p.normal); G.setIndex(p.index); const a = [['iA', 4], ['iB', 4], ['iC', 4], ['ihL', 3], ['ihD', 3]].map(([k, w]) => { const t = new THREE.InstancedBufferAttribute(new Float32Array(n * w), w); t.setUsage(THREE.DynamicDrawUsage); G.setAttribute(k, t); return t; }); const m = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: HVS, fragmentShader: HFS, uniforms: { uQ: { value: new THREE.Vector4(...p.q) }, tM: { value: this.P.tM }, uTime: U.uTime, uEye: U.uEye, uFlat: U.uFlat, uAir: U.uAir, uBody: { value: B.base }, uBone: { value: bi }, uJ: { value: new THREE.Vector3(...B.J[bi]) }, uOff: { value: new THREE.Vector3(...off) }, uFix: { value: fix || 0 }, uCol: { value: new THREE.Vector3(...p.color) }, uEmit: { value: new THREE.Vector3(...(p.emit || [0, 0, 0])) } } }); const o = new THREE.Mesh(G, m); o.frustumCulled = false; o.matrixAutoUpdate = false; o.visible = false; this.group.add(o); list.push({ o, G, a, b, n: 0 }); } }); this.held[kind] = list;
  }
  step(dt, me) {
    for (const f of this.f) if (f.path) { const P = f.path; f.s += f.clip.v * f.k * f.sp * dt; let L = P.len; if (P.loop) f.s = ((f.s % L) + L) % L; else if (f.s > L) f.s -= L; let i = f.i || 0; if (P.at[i] > f.s) i = 0; while (i < P.at.length - 2 && P.at[i + 1] < f.s) i++; f.i = i; const a = P.pts[i], b = P.pts[i + 1], t = (f.s - P.at[i]) / Math.max(P.at[i + 1] - P.at[i], 1e-6); f.x = a[0] + (b[0] - a[0]) * t; f.y = a[1] + (b[1] - a[1]) * t; f.z = (a[2] || 0) + ((b[2] || 0) - (a[2] || 0)) * t; const yaw = Math.atan2(-(b[0] - a[0]), b[1] - a[1]); let d = yaw - f.yaw; d -= Math.round(d / 6.28318) * 6.28318; f.yaw += d * Math.min(1, dt * 5); }
  }
  cull(pl, eye, detail = 1) {
    let tris = 0; for (const L of this.sets) for (const s of L) if (s) s.n = 0; for (const k in this.held) for (const h of this.held[k]) h.n = 0;
    if (this.on) for (const f of this.f) { if (f.off) continue; const z = f.z + .9 * f.k; let out = false; for (let p = 0; p < 24; p += 4) if (pl[p] * f.x + pl[p + 1] * f.y + pl[p + 2] * z + pl[p + 3] < -1.15) { out = true; break; } if (out) continue; const d = Math.hypot(f.x - eye.x, f.y - eye.y, z - eye.z) / detail, l = d < this.dist[0] ? 0 : d < this.dist[1] ? 1 : 2, s = this.sets[f.b][l], i = s.n++ * 4, [A, B, C] = s.a; A.array[i] = f.x; A.array[i + 1] = f.y; A.array[i + 2] = f.z; A.array[i + 3] = f.yaw; B.array[i] = f.clip.o; B.array[i + 1] = f.clip.n; B.array[i + 2] = f.ph; B.array[i + 3] = f.sp; C.array[i] = f.k;
      if (f.held && this.held[f.held]) for (const h of this.held[f.held]) if (h.b === f.b) { const j = h.n++, [a, b, c, e, g] = h.a; for (let q = 0; q < 4; q++) { a.array[j * 4 + q] = A.array[i + q]; b.array[j * 4 + q] = B.array[i + q]; } c.array[j * 4] = f.k; const L = f.light || (f.light = this.zone.lightAt(f.x, f.y, f.z + 1.1)); if (f.path && (f.lt = (f.lt || 0) + 1) % 6 === 0) this.zone.lightAt(f.x, f.y, f.z + 1.1, L); e.array.set(L.subarray(0, 3), j * 3); g.array.set(L.subarray(3, 6), j * 3); } }
    for (const L of this.sets) for (const s of L) if (s) { s.o.visible = s.n > 0; s.G.instanceCount = s.n; if (s.n) { for (const a of s.a) { a.clearUpdateRanges(); a.addUpdateRange(0, s.n * 4); a.needsUpdate = true; } tris += s.n * s.G.index.count / 3; } }
    for (const k in this.held) for (const h of this.held[k]) { h.o.visible = h.n > 0; h.G.instanceCount = h.n; if (h.n) for (const a of h.a) a.needsUpdate = true; } return tris;
  }
  dispose() { this.group.traverse(o => { o.geometry?.dispose(); o.material?.dispose(); }); }
}
export function route(pts, loop) { const P = pts.map(p => [...p]); if (loop) P.push([...P[0]]); const Q = []; for (let i = 0; i < P.length; i++) { const a = P[Math.max(0, i - 1)], b = P[i], c = P[Math.min(P.length - 1, i + 1)]; if (i === 0 || i === P.length - 1) { Q.push(b); continue; } const l1 = Math.hypot(b[0] - a[0], b[1] - a[1]), l2 = Math.hypot(c[0] - b[0], c[1] - b[1]), r = Math.min(.8, l1 / 2.2, l2 / 2.2); for (let k = 0; k <= 6; k++) { const t = k / 6, p = [0, 1, 2].map(j => { const u = (b[j] || 0) + ((a[j] || 0) - (b[j] || 0)) * r / l1, v = (b[j] || 0) + ((c[j] || 0) - (b[j] || 0)) * r / l2; return u * (1 - t) ** 2 + 2 * (b[j] || 0) * t * (1 - t) + v * t * t; }); Q.push(p); } } const at = [0]; for (let i = 1; i < Q.length; i++) at.push(at[i - 1] + Math.hypot(Q[i][0] - Q[i - 1][0], Q[i][1] - Q[i - 1][1], (Q[i][2] || 0) - (Q[i - 1][2] || 0))); return { pts: Q, at, len: at[at.length - 1], loop }; }
