import * as THREE from 'three';
import { Zone, capture, planes } from './zone.js';
import { Post, NL } from './post.js';
import { U } from './surface.js';
import { People, Crowd, route } from './people.js';
import { image, texture } from './zone.js';
import { Sheets, sky } from './outdoor.js';

const Q = new URLSearchParams(location.search), phone = Q.has('phone') || (matchMedia('(pointer: coarse)').matches && Math.min(screen.width, screen.height) < 900), test = Q.has('test');
const q = { base: './', phone, tex: phone ? '512' : '1k', aniso: phone ? 4 : 8, msaa: phone ? 2 : 4, cube: phone ? 64 : 128, custom: {}, v: '' };
const canvas = document.getElementById('c'), renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', preserveDrawingBuffer: test }); renderer.autoClear = false; renderer.outputColorSpace = THREE.LinearSRGBColorSpace; renderer.info.autoReset = false; renderer.sortObjects = true;
const scene = new THREE.Scene(); scene.matrixWorldAutoUpdate = false; const cam = new THREE.PerspectiveCamera(phone ? 70 : 58, 1, .04, 1200); cam.up.set(0, 0, 1); const post = new Post(renderer, q), mir = new THREE.PerspectiveCamera(), pl = new Float32Array(24);
const me = { p: new THREE.Vector3(), yaw: 0, pitch: 0, eye: 1.64, z: 0, vz: 0, bob: 0 }; const zones = new Map(); let zone = null, room = null, ev = 1, W = 0, Hh = 0;
let mirRT = null; const S = { gain: 1, detail: phone ? .6 : 1, mirror: !phone };

let people = null, shared = null;
const share = () => shared ||= Promise.all([new People().load(q.base, q.v), image(`${q.base}tex/pages${phone ? '_s' : ''}.webp`), image(`${q.base}tex/stamp.png`)]).then(([p, a, s]) => { people = p; const t = texture(a, { aniso: q.aniso }), u = texture(s, { aniso: 4 }); q.custom.page = { defines: { PAGE: '' }, uniforms: { tPages: { value: t }, tStamp: { value: u }, uPageSeed: { value: 7 }, uPageMin: { value: 0 } } }; q.custom.paperfield = { defines: { FIELD: '' }, uniforms: { tPages: { value: t }, tStamp: { value: u }, uField: { value: new THREE.Vector4(-188.4, 13, 0, 0) } } }; });
async function populate(z) {
  const J = z.J; if (J.near || J.fly) { z.sheets = new Sheets(z, q, J.mats.page || { tint: [.93, .92, .885], rough: .85, trans: .35, uv: 1 }); z.group.add(z.sheets.group); await z.sheets.gp; } if (J.outdoor || J.sky) z.group.add(sky(J.skyLow, J.skyHigh, J.stars ?? 1)); if (!J.figs?.length) return; const paths = (J.paths || []).map(p => route(p.pts, p.loop)); z.crowd = new Crowd(people, J.figs, z, phone); z.crowd.f.forEach((f, i) => { if (f.on !== undefined) { f.path = paths[f.on]; f.s = f.s * f.path.len; } }); for (const [k, h] of Object.entries(J.held || {})) z.crowd.hold(k, { bone: h.bone, off: h.off, fix: h.fix, parts: h.parts.map(p => { const v = z.A(p.p), n = v.length / 3, P = new Uint16Array(n * 4); for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) P[i * 4 + c] = v[i * 3 + c]; return { q: p.q, color: p.color, emit: p.emit, position: new THREE.BufferAttribute(P, 4), normal: new THREE.BufferAttribute(z.A(p.n), 2, true), index: new THREE.BufferAttribute(z.A(p.i), 1) }; }) }); z.crowd.step(0); z.group.add(z.crowd.group);
}
async function open(name, progress) { let z = zones.get(name); if (!z) { z = new Zone(name, q); zones.set(name, z); z.promise = share().then(() => z.load(progress)).then(async () => { await populate(z); scene.add(z.group); return z; }); } await z.promise; if (!z.rooms[0]?.cube && !Q.has('noenv')) { const vis = [...zones.values()].map(o => [o, o.group.visible]); for (const o of zones.values()) o.group.visible = o === z; if (z.crowd) z.crowd.group.visible = false; if (z.sheets) z.sheets.group.visible = false; capture(renderer, scene, z, q.cube); if (z.crowd) z.crowd.group.visible = true; if (z.sheets) z.sheets.group.visible = true; for (const [o, v] of vis) o.group.visible = v; } return z; }
function lamps() {               // the nearest lamps light the air
  const L = []; for (const z of zones.values()) if (z.ready && z.group.visible) for (const g of z.J.glows) { const d = Math.hypot(g.p[0] - me.p.x, g.p[1] - me.p.y, g.p[2] - me.p.z); L.push([d / Math.sqrt(g.s + .01), g]); } L.sort((a, b) => a[0] - b[0]); const n = Math.min(NL, L.length), u = post.air.uniforms; u.uN.value = n;
  for (let i = 0; i < n; i++) { const g = L[i][1], k = Math.min(1, Math.max(0, (L.length > NL ? (L[NL][0] - L[i][0]) / (L[NL][0] * .25) : 1))); u.uP.value[i].set(...g.p, g.r || .12); u.uC.value[i].set(...g.c, g.s * k); if (g.d) { const l = Math.hypot(...g.d); u.uD.value[i].set(g.d[0] / l, g.d[1] / l, g.d[2] / l, Math.cos((g.a || 30) * Math.PI / 180)); } else u.uD.value[i].set(0, 0, 0, -2); }
}
function size() { const s = Q.has('scale') ? +Q.get('scale') : Math.min(devicePixelRatio, phone ? 1.35 : 1.5), w = Math.round(innerWidth * s), h = Math.round(innerHeight * s); if (w === W && h === Hh) return; W = w; Hh = h; renderer.setPixelRatio(1); renderer.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); post.size(w, h); mirRT?.dispose(); mirRT = new THREE.WebGLRenderTarget(w >> 1, h >> 1, { type: THREE.HalfFloatType, samples: 0 }); U.uMirror.value = mirRT.texture; }
const looks = { ev: 1, bloom: .06, sat: 1.12, pow: 1.18, vig: .75 };
export function draw(rt = null) {
  size(); cam.position.copy(me.p); const cp = Math.cos(me.pitch); cam.up.set(0, 0, 1); cam.lookAt(me.p.x - Math.sin(me.yaw) * cp, me.p.y + Math.cos(me.yaw) * cp, me.p.z + Math.sin(me.pitch)); cam.updateMatrixWorld(); renderer.info.reset(); let tris = 0;
  const f = zone?.J.floorz; U.uMirrorOn.value = 0;
  if (S.mirror && f !== undefined && me.p.z > f) {
    mir.copy(cam); mir.position.set(me.p.x, me.p.y, 2 * f - me.p.z); mir.up.set(0, 0, -1); const d = new THREE.Vector3(); cam.getWorldDirection(d); mir.lookAt(mir.position.x + d.x, mir.position.y + d.y, mir.position.z - d.z); mir.projectionMatrix.copy(cam.projectionMatrix); mir.projectionMatrixInverse.copy(cam.projectionMatrixInverse); mir.updateMatrixWorld(); planes(mir, pl); U.uEye.value.copy(mir.position); U.uClip.value = f + .004; for (const z of zones.values()) if (z.ready && z.group.visible) { tris += z.cull(pl, mir.position, S.detail * .5); z.crowd?.cull(pl, mir.position, S.detail * .6); } U.uMirror.value = null; renderer.setRenderTarget(mirRT); renderer.setClearColor(0, 1); renderer.clear(); renderer.render(scene, mir); U.uMirror.value = mirRT.texture; U.uMirrorM.value.multiplyMatrices(mir.projectionMatrix, mir.matrixWorldInverse); U.uMirrorZ.value = f; U.uMirrorOn.value = 1; U.uClip.value = -1e6;
  }
  planes(cam, pl); U.uEye.value.copy(cam.position); for (const z of zones.values()) if (z.ready && z.group.visible) { tris += z.cull(pl, cam.position, S.detail); if (z.crowd) tris += z.crowd.cull(pl, cam.position, S.detail); }
  renderer.setRenderTarget(post.main); renderer.setClearColor(0, 1); renderer.clear(); renderer.render(scene, cam); lamps(); post.last.uniforms.uEV.value = ev; post.run(cam, rt); S.tris = renderer.info.render.triangles; S.calls = renderer.info.render.calls; return tris;
}
function settle(dt) { for (const z of zones.values()) if (z.ready && z.group.visible) z.sheets?.step(me.p); room = zone?.roomAt(me.p) || room; const t = (room?.exposure || 1) * (zone?.J.exposure || 1); ev = dt < 0 ? t : ev + (t - ev) * Math.min(1, dt * 1.4); const a = zone?.J.air; if (a) { U.uAir.value.set(...a.c, a.k); U.uAirK.value.set(0, a.h || 0, a.z || 0, 0); } else U.uAir.value.set(0, 0, 0, 0); }
async function go(name, at) { zone = await open(name); for (const z of zones.values()) z.group.visible = z === zone; const s = at || zone.J.spawn; me.p.set(s[0], s[1], s[2] + (at ? 0 : me.eye)); me.yaw = s[3] || 0; me.pitch = s[4] || 0; settle(-1); }
const tick = dt => { U.uTime.value += dt; for (const z of zones.values()) if (z.ready && z.group.visible) z.crowd?.step(dt, me); };
window.__v3 = { tick, me, S, U, zones, scene, cam, renderer, post, open, go, draw, settle, get zone() { return zone; }, set ev(v) { ev = v; }, THREE, look: (x, y, z, tx, ty, tz) => { me.p.set(x, y, z); const dx = tx - x, dy = ty - y, dz = tz - z; me.yaw = Math.atan2(-dx, dy); me.pitch = Math.atan2(dz, Math.hypot(dx, dy)); settle(-1); } };
window.__ready = true;
