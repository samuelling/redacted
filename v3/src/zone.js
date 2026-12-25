// A zone: one file of shapes and light, drawn as rooms, with its props culled and coarsened by distance.
import * as THREE from 'three';
import { surface, U, BLACKCUBE } from './surface.js';
import { keyOf } from './print.js';
import { drape, isSheet } from './drape.js';

const T = { u1: Uint8Array, i1: Int8Array, u2: Uint16Array, i2: Int16Array, u4: Uint32Array, i4: Int32Array, f4: Float32Array };
export function unpack(raw, [o, n, w, t, dl]) {
  const z = +t[1], out = new T[t](n * w);
  if (!dl) { const b = new Uint8Array(out.buffer); for (let c = 0; c < w * z; c++) for (let i = 0, p = o + c * n, q = c; i < n; i++, q += w * z) b[q] = raw[p + i]; return out; }
  for (let c = 0; c < w; c++) { let a = 0; const p = o + c * z * n; if (z === 1) for (let i = 0, q = c; i < n; i++, q += w) { const v = raw[p + i]; a = a + ((v >>> 1) ^ -(v & 1)) | 0; out[q] = a; } else if (z === 2) for (let i = 0, q = c; i < n; i++, q += w) { const v = raw[p + i] | raw[p + n + i] << 8; a = a + ((v >>> 1) ^ -(v & 1)) | 0; out[q] = a; } else for (let i = 0, q = c; i < n; i++, q += w) { const v = (raw[p + i] | raw[p + n + i] << 8 | raw[p + 2 * n + i] << 16 | raw[p + 3 * n + i] << 24) >>> 0; a = a + ((v >>> 1) ^ -(v & 1)) | 0; out[q] = a; } }
  return out;
}
export async function gunzip(url) { const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status); const b = new Uint8Array(await r.arrayBuffer()); if (b[0] !== 31 || b[1] !== 139) return b; return new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()); }
export async function image(url) { const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status); return createImageBitmap(await r.blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }); }
export function texture(img, { repeat = false, mips = true, aniso = 1 } = {}) { const t = new THREE.Texture(img); t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = mips; t.minFilter = mips ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = repeat ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; t.anisotropy = aniso; t.needsUpdate = true; return t; }
const pad4 = (a, C) => { const n = a.length / 3, b = new C(n * 4); for (let i = 0; i < n; i++) { b[i * 4] = a[i * 3]; b[i * 4 + 1] = a[i * 3 + 1]; b[i * 4 + 2] = a[i * 3 + 2]; } return b; };

const surf = new Map();
export function scan(name, q) { const k = name + q.tex; if (!surf.has(k)) surf.set(k, Promise.all(['a', 'n'].map(c => image(`${q.base}tex/${q.tex}/${name}_${c}.webp`).then(i => texture(i, { repeat: true, aniso: q.aniso }))))); return surf.get(k).then(([a, n]) => ({ a, n })); }

// where loose sheets lie flat: the floor, and the tables of the State Dining Room
const LEVEL = { state: [[-1, 0]], dining: [[.5, .76], [-1, 0]] };
export class Zone {
  constructor(name, q) { this.name = name; this.q = q; this.group = new THREE.Group(); this.group.matrixAutoUpdate = false; this.gain = { value: 1 }; this.g0 = { value: new THREE.Vector4() }; this.g1 = { value: new THREE.Vector4() }; this.ready = false; this.props = []; this.surfaces = []; }
  // the corners of a piece, in metres; a wide place keeps those near its paths on a finer grid (lib/scene.py, fine)
  corners(c) { const p = this.A(c.p), { q, q2 } = this.J, w = q2 ? 4 : 3, n = p.length / w, P = new Float32Array(n * 3), [ax, ay, az, au, av = au, aw = au] = q, [bx, by, bz, bu, bv, bw] = q2 || q; for (let i = 0, a = 0, b = 0; i < n; i++, a += w, b += 3) if (q2 && p[a + 3]) { P[b] = bx + p[a] * bu; P[b + 1] = by + p[a + 1] * bv; P[b + 2] = bz + p[a + 2] * bw; } else { P[b] = ax + p[a] * au; P[b + 1] = ay + p[a + 1] * av; P[b + 2] = az + p[a + 2] * aw; } return P; }
  async load(progress = () => {}) {
    const { q, name } = this, dir = `${q.base}data/${name}/`, J = this.J = await (await fetch(dir + 'zone.json' + (q.v || ''))).json(); progress(.1); const lmS = q.phone ? '_s' : '';
    const [raw, e, d] = await Promise.all([gunzip(dir + 'zone.bin' + (q.v || '')), J.lm ? image(`${dir}lm${lmS}.webp${q.v || ''}`) : null, J.lm ? image(`${dir}lmd${lmS}.webp${q.v || ''}`) : null]); progress(.55); const A = i => unpack(raw, J.bin[i]); this.A = A; this.raw = raw;
    const names = [...new Set(Object.values(J.mats).map(m => m.tex).filter(t => t && t !== 'atlas'))], tex = Object.fromEntries(await Promise.all(names.map(async n => [n, await scan(n, q)]))); progress(.8); if (J.atlas) { const im = await image(`${q.base}data/${J.atlas}${q.phone ? '_s' : ''}.webp${q.v || ''}`); tex.atlas = { a: texture(im, { aniso: 4 }), n: null }; } this.tex = tex;
    const pics = this.pics = {}; if (J.pics) await Promise.all(Object.entries(J.pics).map(async ([k, v]) => { const t = (await Promise.all(v.src.map(s => image(`${q.base}data/${s}${q.phone ? '_s' : ''}.webp${q.v || ''}`)))).map(i => texture(i, { aniso: q.aniso })); let r = null; if (v.rects) { r = new THREE.DataTexture(new Float32Array(v.rects.flat()), v.rects.length, 1, THREE.RGBAFormat, THREE.FloatType); r.needsUpdate = true; } pics[k] = { tex: t, defines: { PIC: v.mode, ...(v.rod ? { ROD: '' } : {}) }, uniforms: { tPic: { value: t[0] }, tPic2: { value: t[1] || t[0] }, tRect: { value: r }, uCells: { value: new THREE.Vector2(...(v.cells || [1, 1])) }, uBackC: { value: new THREE.Vector3(...(v.back || [.9, .9, .9])) } } }; }));
    if (J.lm) { this.tE = texture(e, { mips: false }); this.tD = texture(d, { mips: false }); }
    this.rooms = J.rooms.map(r => ({ ...r, cube: null, uEnv: { value: BLACKCUBE }, uLo: { value: new THREE.Vector3(...r.lo) }, uHi: { value: new THREE.Vector3(...r.hi) }, uP: { value: new THREE.Vector3(...r.probe) }, uL: { value: r.L || .3 } }));
    const byRoom = (mat, r) => { const R = this.rooms[r]; if (!R || !mat.uniforms.uEnv) return; const u = mat.uniforms; u.uEnv = R.uEnv; u.uRoomLo = R.uLo; u.uRoomHi = R.uHi; u.uProbe = R.uP; u.uProbeL = R.uL; };
    let k = 0, mid = 0; this.meshes = []; if (J.repeat) for (const c of J.chunks) if (c.tag === 'c' && Math.abs(c.hi[0] - c.lo[0] - J.repeat.pitch) < .01) mid = (c.lo[0] + c.hi[0]) / 2;          // each length of the corridor is drawn a hair too long: a pixel of light stood in the joints
    for (const c of J.chunks) {
      const m = J.mats[c.mat], lm = c.l !== undefined, g = J.repeat ? new THREE.InstancedBufferGeometry() : new THREE.BufferGeometry(); g.setAttribute('position', J.q2 ? new THREE.BufferAttribute(this.corners(c), 3) : new THREE.BufferAttribute(pad4(A(c.p), Uint16Array), 4)); g.setAttribute('normal', new THREE.BufferAttribute(A(c.n), 2, true)); g.setIndex(new THREE.BufferAttribute(A(c.i), 1)); if (c.uv !== undefined) g.setAttribute('uv', new THREE.BufferAttribute(A(c.uv), 2));
      let custom = q.custom?.[c.tag || c.mat] || pics[c.mat]; if (custom?.only && !custom.only.includes(this.name)) custom = null; custom?.need?.(q); const mat = custom?.replace ? custom.replace(this, c, m, g) : surface(m, lm ? 'LM' : 'VTX', tex[m.tex], { uv: c.uv !== undefined, phone: q.phone, gain: this.gain, name: c.mat, groups: !!J.groups, defines: c.mat === 'heap_' ? { FADE: '' } : custom?.defines, repeat: J.repeat && mid.toFixed(3) });
      if (mat.uniforms.uQ) J.q2 ? mat.uniforms.uQ.value.set(0, 0, 0, 1) : mat.uniforms.uQ.value.set(...J.q); if (mat.uniforms.uG0) { mat.uniforms.uG0 = this.g0; mat.uniforms.uG1 = this.g1; } byRoom(mat, c.room);
      if (custom?.replace) { /* it brings its own */ } else if (lm) { g.setAttribute('luv', new THREE.BufferAttribute(A(c.l), 2, true)); mat.uniforms.tE = { value: this.tE }; mat.uniforms.tD = { value: this.tD }; mat.uniforms.uLs.value = J.lm.scale; mat.uniforms.uLg.value = J.lm.g; } else { g.setAttribute('lite', new THREE.BufferAttribute(A(c.e), 4, true)); g.setAttribute('ldir', new THREE.BufferAttribute(pad4(A(c.d), Int8Array), 4, true)); mat.uniforms.uLs.value = J.vscale; }
      custom?.uniforms && Object.assign(mat.uniforms, custom.uniforms); custom?.more?.(mat, tex); const lo = new THREE.Vector3(...c.lo), hi = new THREE.Vector3(...c.hi); g.boundingSphere = new THREE.Sphere(lo.clone().add(hi).multiplyScalar(.5), lo.distanceTo(hi) / 2); g.boundingBox = new THREE.Box3(lo, hi);
      const o = new THREE.Mesh(g, mat); o.matrixAutoUpdate = false; o.userData = c; o.name = c.tag || c.mat; if (J.repeat) { const n = c.tag === 'v' ? J.repeat.n * 2 : 170, t = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); t.setUsage(THREE.DynamicDrawUsage); g.setAttribute('off', t); g.instanceCount = 0; o.frustumCulled = false; o.userData.off = t; } if (m.void) o.renderOrder = -1; this.group.add(o); this.meshes.push(o); if (++k % 24 === 0) await new Promise(r => setTimeout(r, 0));
    }
    if (J.kinds) this.makeProps(J, A, tex, byRoom);
    if (J.nav) { const im = await image(`${dir}nav.png${q.v || ''}`), c = new OffscreenCanvas(J.nav.w, J.nav.h), x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0); const px = x.getImageData(0, 0, J.nav.w, J.nav.h).data, n = J.nav.w * J.nav.h, ok = new Uint8Array(n), h = new Float32Array(n), dz = J.nav.z[1] - J.nav.z[0]; for (let i = 0; i < n; i++) { ok[i] = px[i * 4] > 127; h[i] = J.nav.z[0] + (px[i * 4 + 1] * 256 + px[i * 4 + 2]) / 65535 * dz; } this.nav = { ...J.nav, ok, h }; }
    progress(1); this.ready = true; return this;
  }
  makeProps(J, A, tex, byRoom) {
    const ks = Object.entries(J.kinds); let N = 0; for (const [, K] of ks) { K.base = N; N += K.n; } const rows = Math.max(1, Math.ceil(N * 4 / 1024)), X = new Float32Array(1024 * rows * 4), L = new Uint8Array(1024 * rows * 4); this.X = X; this.L = L; this.N = N;
    const tX = this.tX = new THREE.DataTexture(X, 1024, rows, THREE.RGBAFormat, THREE.FloatType), tL = this.tL = new THREE.DataTexture(L, 1024, rows, THREE.RGBAFormat, THREE.UnsignedByteType);
    const later = []; let paper = null;
    for (const [name, K] of ks) {
      const t = A(K.t), r = A(K.r4), s = A(K.s), e = A(K.e), d = A(K.d), c4 = A(K.c4), rm = A(K.rm), P = { name, K, n: K.n, base: K.base, cl: null, lods: [], on: true }, [tx, ty, tz, su, sv = su, sw = su] = K.tq; const cs = K.n <= 512 ? 1 : K.n <= 4096 ? 8 : 48, nc = Math.ceil(K.n / cs), cl = P.cl = new Float32Array(nc * 4);
      for (let i = 0; i < K.n; i++) {
        const x = tx + t[i * 3] * su, y = ty + t[i * 3 + 1] * sv, z = tz + t[i * 3 + 2] * sw; let qx = r[i * 4] / 32767, qy = r[i * 4 + 1] / 32767, qz = r[i * 4 + 2] / 32767, qw = r[i * 4 + 3] / 32767; const ql = 1 / Math.hypot(qx, qy, qz, qw); qx *= ql; qy *= ql; qz *= ql; qw *= ql; const a = s[i * 3] / 4096, b = s[i * 3 + 1] / 4096, c = s[i * 3 + 2] / 4096, o = (K.base + i) * 16;
        X[o] = (1 - 2 * (qy * qy + qz * qz)) * a; X[o + 1] = 2 * (qx * qy - qw * qz) * b; X[o + 2] = 2 * (qx * qz + qw * qy) * c; X[o + 3] = x; X[o + 4] = 2 * (qx * qy + qw * qz) * a; X[o + 5] = (1 - 2 * (qx * qx + qz * qz)) * b; X[o + 6] = 2 * (qy * qz - qw * qx) * c; X[o + 7] = y; X[o + 8] = 2 * (qx * qz - qw * qy) * a; X[o + 9] = 2 * (qy * qz + qw * qx) * b; X[o + 10] = (1 - 2 * (qx * qx + qy * qy)) * c; X[o + 11] = z; X[o + 12] = Math.max(Math.abs(a), Math.abs(b), Math.abs(c));
        for (let j = 0; j < 4; j++) { L[o + j] = e[i * 4 + j]; L[o + 8 + j] = c4[i * 4 + j]; } for (let j = 0; j < 3; j++) L[o + 4 + j] = Math.round((d[i * 3 + j] / 127 * .5 + .5) * 255); L[o + 12] = rm[i]; L[o + 13] = 0;
      }
      for (let c = 0; c < nc; c++) { const i0 = c * cs, i1 = Math.min(K.n, i0 + cs); let x = 0, y = 0, z = 0; const ctr = i => { const o = (K.base + i) * 16, [a, b, g] = K.c; return [X[o] * a + X[o + 1] * b + X[o + 2] * g + X[o + 3], X[o + 4] * a + X[o + 5] * b + X[o + 6] * g + X[o + 7], X[o + 8] * a + X[o + 9] * b + X[o + 10] * g + X[o + 11]]; }; const C = []; for (let i = i0; i < i1; i++) { const p = ctr(i); C.push(p); x += p[0]; y += p[1]; z += p[2]; } const m = i1 - i0; x /= m; y /= m; z /= m; let R = 0; for (let i = 0; i < m; i++) R = Math.max(R, Math.hypot(C[i][0] - x, C[i][1] - y, C[i][2] - z) + K.r * X[(K.base + i0 + i) * 16 + 12]); cl.set([x, y, z, R], c * 4); }
      P.cs = cs; const room = K.n ? rm[0] : 0;
      later.push(() => { K.lods.forEach((parts, li) => {
        const ids = new THREE.InstancedBufferAttribute(new Uint32Array(K.n), 1); ids.setUsage(THREE.DynamicDrawUsage); const lod = { ids, n: 0, meshes: [] };
        for (const p of parts) {
          const m = J.mats[p.mat], loose = paper && isSheet(name), g = loose ? paper.net(li) : new THREE.InstancedBufferGeometry(); if (!loose) { g.setAttribute('position', new THREE.BufferAttribute(pad4(A(p.p), Uint16Array), 4)); g.setAttribute('normal', new THREE.BufferAttribute(A(p.n), 2, true)); g.setIndex(new THREE.BufferAttribute(A(p.i), 1)); if (p.uv !== undefined) g.setAttribute('uv', new THREE.BufferAttribute(A(p.uv), 2)); if (p.col !== undefined) g.setAttribute('col', new THREE.BufferAttribute(pad4(A(p.col), Uint8Array), 4, true)); if (p.ao !== undefined) g.setAttribute('ao', new THREE.BufferAttribute(A(p.ao), 1, true)); } g.setAttribute('iid', ids); g.instanceCount = 0;
          const custom = this.q.custom?.[name + '/' + p.mat] || this.q.custom?.[p.mat] || this.pics[p.mat]; const mat = surface(m, 'INST', tex[m.tex], { uv: p.uv !== undefined, ao: p.ao !== undefined, col: p.col !== undefined, phone: this.q.phone, gain: this.gain, name: name + '/' + p.mat, groups: !!J.groups, defines: loose ? { ...custom?.defines, DRAPE: '' } : custom?.defines }); if (loose) { mat.uniforms.uQ.value.set(0, 0, 0, 1); Object.assign(mat.uniforms, paper.uniforms); } else mat.uniforms.uQ.value.set(...p.q); mat.uniforms.tX.value = tX; mat.uniforms.tL.value = tL; mat.uniforms.uLs.value = J.iscale; mat.uniforms.uG0 = this.g0; mat.uniforms.uG1 = this.g1; byRoom(mat, room); this.pics[p.mat] && Object.assign(mat.uniforms, this.pics[p.mat].uniforms); custom?.uniforms && Object.assign(mat.uniforms, custom.uniforms); if (custom?.defines && 'PAGE' in custom.defines) mat.uniforms.uPageKey = { value: keyOf(this) };
          const o = new THREE.Mesh(g, mat); o.frustumCulled = false; o.matrixAutoUpdate = false; o.visible = false; o.name = name; this.group.add(o); lod.meshes.push(o);
        }
        P.lods.push(lod);
      });
      this.props.push(P); P.dist = K.dist; });
    }
    this.paper = paper = drape(ks, X, A, LEVEL[this.name], this.q.phone); later.forEach(f => f());
    tX.needsUpdate = tL.needsUpdate = true;
  }
  // the same cell over and over, either side of a line
  again(pl, eye, detail) {
    const R = this.J.repeat, reach = { c: 44, r: 9, n: 6, x: 0 }, c0 = Math.floor(eye.x / R.pitch + R.n / 2); let tris = 0; const vis = k => { const x = (k + .5 - R.n / 2) * R.pitch; for (let p = 0; p < 24; p += 4) if (pl[p] * x + pl[p + 2] * (R.z + 1.5) + pl[p + 3] < -5.4) return false; return true; };
    const near = []; for (let k = Math.max(0, c0 - 44); k <= Math.min(R.n - 1, c0 + 44); k++) if (vis(k)) near.push(k); const exit = this.exit;
    for (const o of this.meshes) { const t = o.userData.tag, a = o.userData.off, A = a.array; let n = 0; const put = (k, s) => { const i = n++ * 4; A[i] = (k + .5 - R.n / 2) * R.pitch * 1; A[i + 1] = 0; A[i + 2] = R.z; A[i + 3] = s; };
      if (t === 'v') { for (let k = 0; k < R.n; k++) if (Math.abs(k - c0) > 44 * detail && vis(k)) { put(k, 1); put(k, -1); } } else { const r = (reach[t] ?? 6) * (t === 'c' ? detail : 1); for (const k of near) if (Math.abs(k - c0) <= r) { put(k, 1); put(k, -1); } }
      o.visible = n > 0; o.geometry.instanceCount = n; if (n) { a.clearUpdateRanges(); a.addUpdateRange(0, n * 4); a.needsUpdate = true; } tris += n * o.geometry.index.count / 3; }
    return tris;
  }
  cull(planes, eye, detail = 1) {
    let tris = this.J.repeat ? this.again(planes, eye, detail) : 0; if (this.hang) tris += this.hang.cull(planes, eye, detail);
    for (const P of this.props) {
      const { cl, cs, base, n, lods, K } = P; for (const l of lods) l.n = 0;
      if (P.on) for (let c = 0, nc = cl.length / 4; c < nc; c++) {
        const x = cl[c * 4], y = cl[c * 4 + 1], z = cl[c * 4 + 2], R = cl[c * 4 + 3]; let out = false; for (let p = 0; p < 24; p += 4) if (planes[p] * x + planes[p + 1] * y + planes[p + 2] * z + planes[p + 3] < -R) { out = true; break; } if (out) continue;
        const d = Math.max(0, Math.hypot(x - eye.x, y - eye.y, z - eye.z) - R * .6) / detail; if (d > K.far) continue; let l = 0; while (l < P.dist.length && d > P.dist[l]) l++; const L = lods[l], a = L.ids.array; let k = L.n; for (let i = c * cs, e = Math.min(n, i + cs); i < e; i++) a[k++] = base + i; L.n = k;
      }
      for (const l of lods) { for (const m of l.meshes) { m.visible = l.n > 0; m.geometry.instanceCount = l.n; tris += l.n * m.geometry.index.count / 3; } if (l.n) { l.ids.clearUpdateRanges(); l.ids.addUpdateRange(0, l.n); l.ids.needsUpdate = true; } }
    }
    return tris;
  }
  // the light at a point: out = [r, g, b, direction x, y, z]
  lightAt(x, y, z, out = new Float32Array(6)) {
    if (!this.J.grids) { out.set([.3, .27, .22, 0, 0, .3]); return out; } if (!this.gr) this.gr = this.J.grids.map(g => ({ ...g, sh: this.A(g.sh) }));
    let g = this.gr[0]; for (const q of this.gr) if (x >= q.o[0] && y >= q.o[1] && z >= q.o[2] - .5 && x <= q.o[0] + q.d[0] * (q.n[0] - 1) && y <= q.o[1] + q.d[1] * (q.n[1] - 1)) { g = q; break; } const f = [x, y, z].map((v, i) => Math.min(Math.max((v - g.o[i]) / g.d[i], 0), g.n[i] - 1.001)), i0 = f.map(Math.floor), a = f.map((v, i) => v - i0[i]), S = new Float32Array(12);
    for (let c = 0; c < 8; c++) { const o = [c & 1, c >> 1 & 1, c >> 2], w = o.reduce((p, b, i) => p * (b ? a[i] : 1 - a[i]), 1); if (w < 1e-4) continue; const k = ((i0[2] + o[2]) * g.n[1] + i0[1] + o[1]) * g.n[0] + i0[0] + o[0]; for (let j = 0; j < 12; j++) S[j] += g.sh[k * 12 + j] * w; }
    const l = j => .2126 * S[j] + .7152 * S[j + 1] + .0722 * S[j + 2], m = Math.max(l(0), 1e-5); if (this.J.groups) { const a = U.uMixA.value, b = U.uMixB.value, [x, y] = S; S[0] = a.x * x + b.x * y; S[1] = a.y * x + b.y * y; S[2] = a.z * x + b.z * y; } out[0] = S[0] * this.gain.value; out[1] = S[1] * this.gain.value; out[2] = S[2] * this.gain.value; out[3] = l(3) / m; out[4] = l(6) / m; out[5] = l(9) / m; return out;
  }
  // height of the floor, or null where there is none
  floor(x, y) { const n = this.nav, R = this.J.repeat; if (!n) return null; if (R) { const k = Math.floor(x / R.pitch); if (Math.abs(x) > R.n / 2 * R.pitch - 1) return null; x -= (k + .5) * R.pitch; if (y < 0) { x = -x; y = -y; } } const i = Math.floor((x - n.o[0]) / n.cell), j = Math.floor((y - n.o[1]) / n.cell); if (i < 0 || j < 0 || i >= n.w || j >= n.h) return null; const k = j * n.w + i; return n.ok[k] ? n.h[k] + (R ? R.z : 0) : null; }
  roomAt(p) { if (this.J.repeat) return this.rooms[0]; let b = null, v = 1e18; for (const r of this.rooms) if (p.x >= r.lo[0] && p.x <= r.hi[0] && p.y >= r.lo[1] && p.y <= r.hi[1] && p.z >= r.lo[2] - .5 && p.z <= r.hi[2] + .5) { const w = (r.hi[0] - r.lo[0]) * (r.hi[1] - r.lo[1]); if (w < v) { v = w; b = r; } } return b; }
  dispose() { this.group.traverse(o => { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); }); this.hang?.dispose(); this.tE?.dispose(); this.tD?.dispose(); this.tX?.dispose(); this.tL?.dispose(); for (const p of Object.values(this.pics || {})) p.tex.forEach(t => t.dispose()); for (const r of this.rooms) r.cube?.dispose(); this.group.clear(); this.ready = false; }
}

const FACES = [[[1, 0, 0], [0, -1, 0]], [[-1, 0, 0], [0, -1, 0]], [[0, 1, 0], [0, 0, 1]], [[0, -1, 0], [0, 0, -1]], [[0, 0, 1], [0, -1, 0]], [[0, 0, -1], [0, -1, 0]]];
export function capture(renderer, scene, zone, size, extra, only) {               // the room as its own surfaces will reflect it
  const cam = new THREE.PerspectiveCamera(90, 1, .05, 600), pl = new Float32Array(24); U.uFlat.value = 1; const mo = U.uMirrorOn.value; U.uMirrorOn.value = 0;
  for (const r of zone.rooms) {
    if (r.cube || r.noprobe || (only && r !== only)) continue; const rt = new THREE.WebGLCubeRenderTarget(size, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter }); rt.texture.colorSpace = THREE.NoColorSpace;
    cam.position.set(...r.probe); U.uEye.value.copy(cam.position);
    for (let f = 0; f < 6; f++) { cam.up.set(...FACES[f][1]); cam.lookAt(cam.position.x + FACES[f][0][0], cam.position.y + FACES[f][0][1], cam.position.z + FACES[f][0][2]); cam.updateMatrixWorld(); planes(cam, pl); zone.cull(pl, cam.position, .5); extra?.(cam); rt.texture.generateMipmaps = f === 5; renderer.setRenderTarget(rt, f); renderer.setClearColor(0, 1); renderer.clear(); renderer.render(scene, cam); }
    renderer.setRenderTarget(null); r.cube = rt; r.uEnv.value = rt.texture;
  }
  U.uFlat.value = 0; U.uMirrorOn.value = mo; for (const m of zone.group.children) if (m.material?.uniforms?.uEnvLod) m.material.uniforms.uEnvLod.value = Math.log2(size) - 1;
}
const vp = new THREE.Matrix4();
export function planes(cam, out) { vp.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); const e = vp.elements; for (let i = 0; i < 6; i++) { const s = i & 1 ? 1 : -1, a = i >> 1; let x = e[3] + s * e[a], y = e[7] + s * e[4 + a], z = e[11] + s * e[8 + a], w = e[15] + s * e[12 + a]; const l = 1 / Math.hypot(x, y, z); out[i * 4] = x * l; out[i * 4 + 1] = y * l; out[i * 4 + 2] = z * l; out[i * 4 + 3] = w * l; } return out; }
