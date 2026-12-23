// The words on the sheets at your feet. Farther off the print is only the look of print; near by, each sheet carries what its own page says,
// set a letter at a time by the card from a small table of letters, so that it stays sharp however close you bend or zoom.
import * as THREE from 'three';
import { U } from './surface.js';
import { hash4 } from './outdoor.js';
import { C, R, WIDE, HIGH } from './print_glsl.js';
const SLOTS = WIDE * HIGH, KEY = { state: 1 << 22, dining: 2 << 22, lawn_n: 3 << 22 }, NONE = 0xF0000000, EPOCH = Date.UTC(1980, 0, 1);
export const keyOf = z => KEY[z.name] || NONE;
const day = d => new Date(EPOCH + d * 864e5).toLocaleDateString('en-US', { timeZone: 'UTC', year: 'numeric', month: 'long', day: 'numeric' });
const rnd = (n, k) => { let h = Math.imul(n + k * 7919, 2654435761) >>> 0; h ^= h >>> 15; h = Math.imul(h, 2246822519) >>> 0; return ((h ^ h >>> 13) >>> 0) / 4294967296; }, bar = n => '\x01'.repeat(Math.max(2, Math.min(C, Math.round(n))));
const gunzip = async r => { const u = new Uint8Array(await r.arrayBuffer()); return u[0] === 31 && u[1] === 139 ? new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip'))).text() : new TextDecoder().decode(u); };
// those near you that curl are cut as shapes of their own, and all lie face up
const curled = id => hash4(id)[3] * 17.3 % 1 < .20, facedown = id => { let h = (Math.imul(id, 2654435761) + 77) >>> 0; h ^= h >>> 15; h = Math.imul(h, 2246822519) >>> 0; h ^= h >>> 13; h = Math.imul(h, 3266489917) >>> 0; h ^= h >>> 16; return (h & 1023) <= 150; };
function wrap(s) { const o = []; let l = ''; for (let w of s.split(' ')) { while (w.length > C) { if (l) { o.push(l); l = ''; } o.push(w.slice(0, C)); w = w.slice(C); } if (l && l.length + 1 + w.length > C) { o.push(l); l = w; } else l = l ? l + ' ' + w : w; } o.push(l); return o; }
// a page of it
function set(line, n) {
  const g = new Uint8Array(C * R); let L = []; const struck = k => { for (let i = 0; i < k; i++) L.push(bar(i === k - 1 ? 8 + rnd(n, 40 + i) * 26 : C - rnd(n, 40 + i) * 5)); };
  if (line === '.') return g; if (line === '=') { const a = rnd(n, 9) < .7, x0 = a ? 1 : 7, x1 = C - x0, y0 = 1, y1 = a ? 15 : 16; for (let r = y0; r < y1; r++) g.fill(2, r * C + x0, r * C + x1); return g; }
  if (line === '#') { const k = 2 + rnd(n, 9) * 3 | 0; for (let i = 0; i < k; i++) { struck(3 + rnd(n, 10 + i) * 6 | 0); L.push(''); } }
  else { const [h, x0] = line.split('\t'), cut = x0.endsWith('+'), x = (cut ? x0.slice(0, -1) : x0).replace(/~([a-z])/g, (_, c) => bar(c.charCodeAt(0) - 96)); let B = x.split('\v'); if (h[0] === 'e') { L.push('From: ' + bar(8 + rnd(n, 1) * 13)); if (h.length > 1) L.push('Sent: ' + day(parseInt(h.slice(1), 36))); L.push('To: ' + bar(7 + rnd(n, 2) * 15)); const s = B.shift(); if (s) L.push(...wrap('Subject: ' + s)); L.push(''); }
    let p = ''; const flush = () => { if (p) L.push(...wrap(p)); p = ''; }; for (const b of B) { if (p.length > 44 && /^[a-z\x01\d(]/.test(b)) p += ' ' + b; else { flush(); p = b; } } flush(); if (cut) struck(2 + rnd(n, 7) * 9 | 0); }
  L.slice(0, R).forEach((l, r) => { for (let c = 0; c < l.length && c < C; c++) { const k = l.charCodeAt(c); g[r * C + c] = k === 32 ? 0 : k > 126 ? 0 : k; } }); return g;
}
export class Print {
  constructor(q) {
    this.q = q; this.w = new Uint8Array(C * WIDE * R * HIGH); this.o = new Uint32Array(64 * 64 * 4); const near = t => { t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; t.unpackAlignment = 1; t.needsUpdate = true; return t; };
    this.tW = near(new THREE.DataTexture(this.w, C * WIDE, R * HIGH, THREE.RedIntegerFormat, THREE.UnsignedByteType)); this.tW.internalFormat = 'R8UI'; this.tO = near(new THREE.DataTexture(this.o, 64, 64, THREE.RGBAIntegerFormat, THREE.UnsignedIntType)); this.tO.internalFormat = 'RGBA32UI';
    const c = this.c = document.createElement('canvas'); c.width = c.height = 1024; const t = this.tG = new THREE.CanvasTexture(c); t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.anisotropy = q.aniso; this.letters(); document.fonts?.load('400 100px "Courier Prime"').then(() => this.letters()).catch(() => {});
    this.uniforms = { tWords: { value: this.tW }, tOwn: { value: this.tO }, tGlyph: { value: t }, uOwnT: { value: 0 } }; this.free = Array.from({ length: SLOTS }, (_, i) => SLOTS - 1 - i); this.at = new Map(); this.blocks = new Map(); this.rest = 0;
  }
  letters() { const x = this.c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, 1024, 1024); x.fillStyle = '#141414'; x.font = '400 106px "Courier Prime", "Courier New", monospace'; x.strokeStyle = '#141414'; x.lineWidth = 4.5; x.lineJoin = 'round'; x.textAlign = 'center'; x.textBaseline = 'alphabetic'; for (let i = 33; i < 127; i++) for (const f of ['fillText', 'strokeText']) x[f](String.fromCharCode(i), (i % 16 + .5) * 64, (i >> 4) * 128 + 92); this.tG.needsUpdate = true; }
  has(z) { return !!z && !!KEY[z.name]; }
  get(name) { let b = this.blocks.get(name); if (!b) { b = { L: null, used: 0 }; this.blocks.set(name, b); fetch(`${this.q.base}data/files/${name}.gz${this.q.v}`).then(r => { if (!r.ok) throw 0; return gunzip(r); }).then(t => { b.L = t.split('\n'); }).catch(() => { b.L = []; }); if (this.blocks.size > 26) { let o = null; for (const [k, v] of this.blocks) if (v !== b && v.L && (!o || v.used < o[1].used)) o = [k, v]; if (o) this.blocks.delete(o[0]); } } b.used = performance.now(); return b.L; }
  // what a sheet of the lawn says, if it is to hand
  lawn(id) { const x = id % 1884, y = Math.floor(id / 1884), L = this.get(`lawn/${Math.floor(x / 40)}_${Math.floor(y / 32)}`); return L && (L[(y % 32) * 40 + x % 40] || ''); }
  loose(z) { if (z.loose) return z.loose; const o = z.loose = []; let k = 0; for (const P of z.props) if (/^sheet\d|^ream$/.test(P.name)) for (let i = 0; i < P.n; i++) { const a = (P.base + i) * 16; o.push({ i: P.base + i, k: k++, x: z.X[a + 3], y: z.X[a + 7], z: z.X[a + 11] }); } z.looseAt = new Map(o.map(s => [s.i, s])); return o; }
  hall(z, iid) { this.loose(z); const s = z.looseAt.get(iid), L = this.get(z.name); return s && L && (L[s.k] || ''); }
  step(zones, me, fov, dt, numberAt, pageNo) {
    if (dt < 0) { dt = 0; this.rest = 1; } this.uniforms.uOwnT.value += dt; this.rest += dt; if (this.rest < .1) return; this.rest = 0; const zoom = Math.min(2.8, Math.max(1, 60 / fov)), far = 2.9 * zoom, cp = Math.cos(me.pitch), dx = -Math.sin(me.yaw) * cp, dy = Math.cos(me.yaw) * cp, dz = Math.sin(me.pitch), want = [];
    for (const z of zones) {
      if (z.J.near && !z.J.withheld) { const F = U.uField.value, h = me.p.z - (z.J.gz ?? -1.2), l = dz < -.04 ? Math.min(far * .8, h / -dz) : far * .55, gx = me.p.x + dx * l, gy = me.p.y + dy * l, ci = Math.floor((me.p.x - F.x) / .2), cj = Math.floor((me.p.y - F.y) / .26), ri = Math.ceil(far / .2), rj = Math.ceil(far / .26);
        if (me.p.y > F.y - far) for (let j = -rj; j <= rj; j++) for (let i = -ri; i <= ri; i++) { const a = ci + i, b = cj + j; if (a < 0 || b < 0 || a >= 1884) continue; const x = F.x + (a + .5) * .2, y = F.y + (b + .5) * .26, d = Math.hypot(x - me.p.x, y - me.p.y); if (d > far) continue; const s = Math.hypot(x - gx, y - gy); if (s > 2.1) continue; const id = b * 1884 + a; if (id < F.z) want.push([s, id, z, id, 1]); } }
      if (KEY[z.name]) for (const s of this.loose(z)) { const x = s.x - me.p.x, y = s.y - me.p.y, w = s.z - me.p.z, d = Math.hypot(x, y, w); if (d > far + .6) continue; const a = (x * dx + y * dy + w * dz) / d; if (a < .55 && d > 1.2) continue; want.push([d * (1.6 - a), KEY[z.name] + s.i, z, s.i, 0]); }
    }
    want.sort((a, b) => a[0] - b[0]); want.length = Math.min(want.length, SLOTS - 26); const keep = new Set(want.map(w => w[1])); let ch = false; for (const [k, s] of this.at) if (!keep.has(k)) { this.o[s.c * 4] = 0; this.free.push(s.s); this.at.delete(k); ch = true; }
    let n = 0, wr = false; for (const [, key, z, i, field] of want) { if (this.at.has(key)) continue; if (field && facedown(i) && !curled(i)) continue; let c = (Math.imul(key, 2654435761) >>> 0) >>> 20; if (this.o[c * 4] && this.o[(c ^= 1365) * 4]) continue; const l = field ? this.lawn(i) : this.hall(z, i); if (!l) continue; const s = this.free.pop(); if (s === undefined) break; const g = set(l, field ? numberAt(i) : pageNo(i)), ox = (s % WIDE) * C, oy = (s / WIDE | 0) * R; for (let r = 0; r < R; r++) this.w.set(g.subarray(r * C, r * C + C), (oy + r) * C * WIDE + ox); this.o.set([key + 1, s, this.uniforms.uOwnT.value * 64 | 0, 0], c * 4); this.at.set(key, { s, c }); wr = ch = true; if (++n > 40) break; }
    if (wr) this.tW.needsUpdate = true; if (ch) this.tO.needsUpdate = true;
  }
}
