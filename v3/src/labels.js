// The label in every room, as in any exhibition: a white panel that stands by itself, with the words on one side. build/labels.py sets them.
import * as THREE from 'three';
import { U, GATE, MURK, LIGHT } from './surface.js';
import { image, texture } from './zone.js';
const W = 1.10, H = 2.10, T = .03;
//            name, x, y, floor, which way it faces (degrees, 0 = north, 90 = west), how much light of its own
export const PANELS = {
  lawn_n: [['lawn_n', 3.2, 40.0, -1.22, 0]],
  state: [['state', -4.75, 10.9, 0, -58], ['red', -7.45, -2.3, 0, 0], ['blue', 1.95, -2.3, 0, 0], ['green', 7.7, -2.3, 0, 0], ['second', 5.95, 10.1, 0, 62]],
  dining: [['dining', -15.2, 2.9, 0, -70]],
  ball: [['ball', 15.35, -3.05, 0, 33.5, null]],          // that one is part of the room
  east: [['east', 45.2, 31.2, -.75, 20]],
  wing: [['wing', 2.9, .6, -.1, 165], ['host', -3.1, 95.6, .1, 170]],
  second: [],
  ground: [['ground', -17.5, 1.52, -4.9, 90], ['messages', -8.1, 4.15, -4.9, 160], ['laundry', 12.0, 4.4, -4.9, 160], ['dip', 1.75, -4.75, -4.9, 20]],
  west: [['west', .9, 3.2, 0, 180], ['press', 2.37, 13.9, 0, -90], ['cabinet', -9.6, 37.7, 0, 160]],
  oval: [['oval', 3.05, 2.2, 0, 68]],
  lawn_s: [['lawn_s', 2.6, -134.0, -5.64, 180], ['stone', 3.6, -178.0, -5.6, 0]],
};
// whose text a label opens
export const OPENS = { host: 'wing/hall', messages: 'ground/messages', laundry: 'ground/laundry', dip: 'ground/oval', press: 'west/press', cabinet: 'west/cabinet', stone: 'lawn_s/stone' };
const VS = `precision highp float; uniform mat4 viewMatrix, projectionMatrix; in vec3 position, normal; in vec2 uv; in vec4 li, ld; out vec3 vW, vN, vD; out vec2 vU; out vec4 vL; void main(){ vW = position; vN = normal; vU = uv; vL = li; vD = ld.xyz; gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.); }`;
const FS = `precision highp float; precision highp sampler2D; in vec3 vW, vN, vD; in vec2 vU; in vec4 vL; out vec4 o; uniform sampler2D tText; uniform vec3 uEye; uniform float uFlat, uOwn, uBlack; uniform vec4 uAir, uAirK; ${GATE} ${MURK} ${LIGHT}
void main(){ if (shutout(vW)) discard; vec3 N = normalize(vN); if (vU.y > 1.5) { float d = length(max(abs(vU - vec2(0., 3.)) - vec2(${(W / 2 - .02).toFixed(3)}, .02), 0.)); o = vec4(0., 0., 0., .62 * exp(-d * 9.) + .2 * exp(-d * 2.6)); return; }
  vec3 alb = vec3(.80); if (vU.x >= 0.) alb = pow(texture(tText, vec2(vU.x, 1. - vU.y)).rgb, vec3(2.2)) * .86; float l = length(vD), r = min(l, 1.); vec3 E = vL.rgb * shape(dot(N, vD / max(l, 1e-5)), r); if (vU.x >= 0.) E += uOwn * vec3(1., .93, .82) * (.35 + .65 * pow(clamp(vU.y, 0., 1.), 1.3)) * (1. - .25 * abs(vU.x * 2. - 1.));
  vec3 c = max(alb * E, 0.); if (uBlack > .5) { vec3 V = normalize(uEye - vW), R = reflect(-V, N); float ink = 1. - texture(tText, vec2(vU.x, 1. - vU.y)).r; c = vec3(.0012) + vL.rgb * .004 + (vU.x >= 0. ? ink * (.006 + .06 * pow(1. - abs(dot(V, N)), 2.)) * (vL.rgb + .02) : vec3(0.)); }
  if (uAir.w > 0.) c = mix(c, uAir.rgb, murk(vW, uEye, uAir, uAirK)); o = vec4(uFlat > .5 ? c : c / (1. + max(c.r, max(c.g, c.b))), 1.); }`;
export class Labels {
  constructor(zone, q) {
    this.zone = zone; this.ready = []; this.group = new THREE.Group(); this.group.matrixAutoUpdate = false; this.at = (PANELS[zone.name] || []).map(([n, x, y, z, deg, own = .5]) => { const a = deg * Math.PI / 180, f = zone.floor(x, y); return { n, x, y, z: f ?? z, c: Math.cos(a), s: Math.sin(a), own }; });
    for (const p of this.at) if (p.own !== null) this.group.add(this.make(p, q)); this.wall();
  }
  make(p, q) {
    const P = [], N = [], UV = [], I = [], w = W / 2, put = (x, y, z) => [p.x + x * p.c - y * p.s, p.y + x * p.s + y * p.c, p.z + z], quad = (a, b, c, d, n, uv) => { const o = P.length / 3; for (const v of [a, b, c, d]) P.push(...put(...v)); for (let i = 0; i < 4; i++) { N.push(n[0] * p.c - n[1] * p.s, n[0] * p.s + n[1] * p.c, n[2]); UV.push(...(uv ? uv[i] : [-1, 0])); } I.push(o, o + 1, o + 2, o, o + 2, o + 3); };
    // the side with the words faces +y of its own measure; they stop two centimetres short of the edge
    const row = (y, n, s, uv) => { const K = 6; for (let k = 0; k < K; k++) { const a = H * k / K, b = H * (k + 1) / K; quad([w * s, y, a], [-w * s, y, a], [-w * s, y, b], [w * s, y, b], [0, n, 0], uv && [[0, a / H], [1, a / H], [1, b / H], [0, b / H]]); } }; row(T, 1, 1, true); row(-T, -1, -1);
    for (const s of [-1, 1]) quad([w * s, -T * s, 0], [w * s, T * s, 0], [w * s, T * s, H], [w * s, -T * s, H], [s, 0, 0]); quad([-w, -T, H], [w, -T, H], [w, T, H], [-w, T, H], [0, 0, 1]);
    const n = P.length / 3, li = new Float32Array(n * 4), ld = new Float32Array(n * 4), L = new Float32Array(6); for (let i = 0; i < n; i++) { this.zone.lightAt(P[i * 3] + N[i * 3] * .35, P[i * 3 + 1] + N[i * 3 + 1] * .35, P[i * 3 + 2] + N[i * 3 + 2] * .2 + .1, L); li.set([L[0], L[1], L[2], 1], i * 4); ld.set([L[3], L[4], L[5], 0], i * 4); }
    // its shadow on the floor
    { const o = P.length / 3, m = .9; for (const [x, y] of [[-w - m, -m], [w + m, -m], [w + m, m], [-w - m, m]]) { P.push(...put(x, y, .012)); N.push(0, 0, 1); UV.push(x, y + 3); } I.push(o, o + 1, o + 2, o, o + 2, o + 3); }
    const g = new THREE.BufferGeometry(), all = P.length / 3, pad = a => { const b = new Float32Array(all * 4); b.set(a); return b; }; g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(N), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(UV), 2)); g.setAttribute('li', new THREE.BufferAttribute(pad(li), 4)); g.setAttribute('ld', new THREE.BufferAttribute(pad(ld), 4)); g.setIndex(I);
    const text = { value: blank() }; this.ready.push(image(`${q.base}tex/labels/${p.n}${q.phone ? '_s' : ''}.webp${q.v || ''}`).then(i => { text.value = texture(i, { aniso: 8 }); }).catch(() => {}));
    const o = new THREE.Mesh(g, new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VS, fragmentShader: FS, transparent: true, side: THREE.DoubleSide, uniforms: { tText: text, uOwn: { value: p.own / (this.zone.J.exposure || 1) }, uBlack: { value: p.n === 'oval' ? 1 : 0 }, uG0: this.zone.g0, uG1: this.zone.g1, uEye: U.uEye, uFlat: U.uFlat, uAir: U.uAir, uAirK: U.uAirK }, name: 'label' })); o.frustumCulled = false; o.matrixAutoUpdate = false; o.name = 'label'; o.renderOrder = 3; return o;
  }
  // one cannot walk through it
  wall() { const n = this.zone.nav; if (!n) return; for (const p of this.at) for (let a = -W / 2 - .22; a <= W / 2 + .22; a += n.cell * .5) for (let b = -.26; b <= .26; b += n.cell * .5) { const x = p.x + a * p.c - b * p.s, y = p.y + a * p.s + b * p.c, i = Math.floor((x - n.o[0]) / n.cell), j = Math.floor((y - n.o[1]) / n.cell); if (i >= 0 && j >= 0 && i < n.w && j < n.h) n.ok[j * n.w + i] = 0; } }
  // the panel that holds the place
  hit(P) { for (const p of this.at) { const x = P.x - p.x, y = P.y - p.y, a = x * p.c + y * p.s, b = -x * p.s + y * p.c; if (Math.abs(a) < W / 2 + .03 && Math.abs(b) < T + .04 && P.z > p.z + .02 && P.z < p.z + H + .04) return p.n; } return null; }
  dispose() { this.group.traverse(o => { o.geometry?.dispose(); if (o.material) { o.material.uniforms.tText.value?.dispose?.(); o.material.dispose(); } }); }
}
let white = null; const blank = () => { if (!white) { white = new THREE.DataTexture(new Uint8Array([250, 250, 248, 255]), 1, 1); white.needsUpdate = true; } return white; };
