// The furniture that hangs in the East Room: 2,766 pieces, each on its cables, each with a card. Two sets of lamps light it, the sheet's and its own,
// and the viewer mixes them; for a moment of each night, when the jail's clock leaves out a minute, the lamps go out and everything sinks by an inch.
import * as THREE from 'three';
import { unpack, gunzip, image, texture, scan } from './zone.js';
import { U, GATE, MURK, LIGHT } from './surface.js';
const HEAD = /* glsl */`precision highp float; precision highp int; precision highp sampler2D; precision highp usampler2D;
uniform mat4 viewMatrix, projectionMatrix; uniform vec4 uSink; uniform sampler2D tP, tM, tL; uniform vec2 uLsc;
vec4 row(sampler2D t, int i){ return texelFetch(t, ivec2(i & 1023, i >> 10), 0); }
// everything sinks a little when the lamps go, and is wound up again; and all the time it breathes, by less than a finger's breadth
float sink(vec3 p, float s){ return -uSink.x * (.82 + .36 * s) + uSink.y * sin(uSink.z * (.42 + .16 * s) + s * 39. + p.x * .31 + p.y * .23); }
// what comes from the sheet and what from the lamps, between the eight corners at which it was worked out
void lit(int id, vec3 t, out vec4 A, out vec4 B){ A = vec4(0.); B = vec4(0.); t = clamp(t * 1.163 - .081, 0., 1.); for (int c = 0; c < 8; c++) { vec3 o = vec3(c & 1, (c >> 1) & 1, c >> 2), w = mix(1. - t, t, o); float k = w.x * w.y * w.z; if (k < 1e-4) continue; int j = id * 16 + c; vec4 a = row(tL, j), b = row(tL, j + 8); float x = a.a * a.a, y = b.a * b.a; x *= x * k; y *= y * k; A += vec4((a.rgb * 2. - 1.) * x, x); B += vec4((b.rgb * 2. - 1.) * y, y); } A *= uLsc.x; B *= uLsc.y; }
`;
const VERT = HEAD + /* glsl */`in vec3 position; in uint iid;
#ifdef COARSE
in vec4 col, nor; out vec4 vC; out vec3 vNn; flat out int vCode;
#else
in vec2 uv; out vec2 vU;
#endif
 out vec3 vW, vO; out vec4 vA, vB; flat out vec4 vT, vM, vBu; flat out int vI;
void main(){ int i = int(iid); vec4 a = row(tP, i * 2), b = row(tP, i * 2 + 1); int m = int(a.w) * 4; vec4 lo = row(tM, m), st = row(tM, m + 1); vec3 o = lo.xyz + position * st.xyz, w = a.xyz + o; w.z += sink(a.xyz, b.w);
#ifdef COARSE
  vC = col; vNn = nor.xyz * 2. - 1.; vCode = int(nor.a * 255. / 16. + .5);
#else
  vU = uv;
#endif
  vO = o; vW = w; vT = b; vM = vec4(lo.w, st.w, 0., 0.); vBu = row(tM, m + 2); vI = i; lit(i, position / 65535., vA, vB); gl_Position = projectionMatrix * viewMatrix * vec4(w, 1.); }`;
const FOOT = /* glsl */`uniform vec3 uEye, uMixA, uMixB; uniform vec4 uAir, uAirK, uLamp; uniform float uFlat, uTime; ${LIGHT} ${MURK} ${GATE}
vec3 done(vec3 c){ return uFlat > .5 ? min(c, vec3(60.)) : c / (1. + max(c.r, max(c.g, c.b))); }
vec3 air(vec3 col, vec3 w){ return uAir.w > 0. ? mix(col, uAir.rgb, murk(w, uEye, uAir, uAirK)) : col; }
float on(float s){ return uLamp.x > .5 ? smoothstep(0., .05, uLamp.y - s * .75) * (uLamp.y < s * .75 + .22 ? .45 + .55 * step(.5, fract(uLamp.y * 17. + s * 7.)) : 1.) : 0.; }
`;
const FRAG = /* glsl */`precision highp float; precision highp int; precision highp sampler2D; precision highp samplerCube;
#ifdef COARSE
in vec4 vC; in vec3 vNn; flat in int vCode;
#else
in vec2 vU;
#endif
in vec3 vW, vO; in vec4 vA, vB; flat in vec4 vT, vM, vBu; flat in int vI; out vec4 outC; uniform sampler2D tA, tN, tCloth, tHide, tWood; uniform samplerCube uEnv; uniform float uEnvLod, uProbeL; uniform vec3 uRoomLo, uRoomHi, uProbe; uniform vec4 uMixK;
${FOOT}
vec3 env(vec3 p, vec3 r, float rough){ vec3 ir = 1. / (abs(r) + 1e-5) * sign(r + 1e-6); vec3 m = max((uRoomHi - p) * ir, (uRoomLo - p) * ir); float t = max(min(min(m.x, m.y), m.z), 0.); return textureLod(uEnv, p + r * t - uProbe, clamp(sqrt(rough) * uEnvLod, 0., uEnvLod)).rgb * mix(.05 + .6 * smoothstep(.1, .9, r.x), 1., uMixK.y); }
float ggx(float nh, float r){ float a = r * r, a2 = a * a, d = nh * nh * (a2 - 1.) + 1.; return a2 / (3.1416 * d * d); }
vec2 brdf(float r, float nv){ vec4 c0 = vec4(-1., -.0275, -.572, .022), c1 = vec4(1., .0425, 1.04, -.04), t = r * c0 + c1; float a = min(t.x * t.x, exp2(-9.28 * nv)) * t.x + t.y; return vec2(-1.04, 1.04) * a + t.zw; }
vec3 grain(sampler2D t, vec3 o, vec3 n, float tile){ vec3 a = abs(n); vec2 u = a.z > a.x && a.z > a.y ? o.xy : a.x > a.y ? o.yz : o.xz; vec3 q = texture(t, u / tile).rgb; vec2 b = q.rg * 2. - 1.; vec3 x = a.z > a.x && a.z > a.y ? vec3(b, 0.) : a.x > a.y ? vec3(0., b) : vec3(b.x, 0., b.y); return x; }
void main(){
  if (shutout(vW)) discard;
#ifdef COARSE
  vec4 ta = vC, tn = vec4(vNn * .5 + .5, 0.); int code = vCode;
#else
  vec4 ta = texture(tA, vU), tn = texture(tN, vU); int code = int(texelFetch(tN, ivec2(vU * vec2(textureSize(tN, 0))), 0).a * 255. / 16. + .5);
#endif
  vec3 V = uEye - vW; float dist = length(V); V /= dist;
  vec3 Ng = normalize(cross(dFdx(vW), dFdy(vW))); if (dot(Ng, V) < 0.) Ng = -Ng; vec3 N = normalize(tn.xyz * 2. - 1.); bool behind = dot(N, Ng) < -.2; if (behind) N = -N; if (dot(N, V) < 0.) N = normalize(N - 1.02 * dot(N, V) * V);
  vec3 alb = pow(ta.rgb, vec3(2.2)); if (code < 6) alb = min(alb * vT.rgb, vec3(.92)); float rough = clamp(ta.a, .08, 1.);
  bool glassy = false; if (vM.x > 4.5 && vM.x < 5.5) { glassy = ta.a < .235 && !behind; if (!glassy && code == 8) code = 10; if (behind && ta.a < .235) { alb = vec3(.16, .105, .062); rough = .9; code = 11; } }          // a mirror's edge is read from the smooth picture of the roughness; its back is board
#ifndef COARSE
  float fine = 1. - smoothstep(1.2, 4.2, dist); if (fine > .01) { vec3 g = vec3(0.); if (code == 2 || code == 12 || code == 6) g = grain(tCloth, vO, N, .30) * .55; else if (code == 3) g = grain(tHide, vO, N, .42) * .5; else if (code == 1 || code == 11) g = grain(tWood, vO, N, .8) * .35; N = normalize(N + g * fine); }
#endif
  float la = length(vA.xyz), lb = length(vB.xyz), ra = min(la / max(vA.w, 1e-6), 1.), rb = min(lb / max(vB.w, 1e-6), 1.); vec3 La = la > 1e-6 ? vA.xyz / la : N, Lb = lb > 1e-6 ? vB.xyz / lb : N, Ea = uMixA * (vA.w * shape(dot(N, La), ra * 1.25)), Eb = uMixB * (vB.w * shape(dot(N, Lb), rb * 1.25)), E = Ea + Eb;
  float metal = code == 4 || code == 5 ? 1. : 0., nv = min(abs(dot(N, V)) + 1e-3, 1.); vec3 F0 = mix(vec3(.04), alb, metal), col = alb * (1. - metal) * E; float cav = clamp(dot(E, vec3(.3, .6, .1)) / max(uProbeL, .004), 0., 1.6); cav = min(1., .20 + .80 * sqrt(cav)); vec3 R = reflect(-V, N); vec2 ab = brdf(rough, nv); vec3 e = env(vW, R, rough);
  col += e * (F0 * ab.x + ab.y) * cav * .8 + metal * alb * E * .40;
  { vec3 h = normalize(V + La); col += Ea * ra * ra * max(dot(N, La), 0.) * min(ggx(max(dot(N, h), 0.), max(rough, .17)), 40.) * (F0 + (1. - F0) * pow(1. - max(dot(V, h), 0.), 5.)) * .25; h = normalize(V + Lb); col += Eb * rb * rb * max(dot(N, Lb), 0.) * min(ggx(max(dot(N, h), 0.), max(rough, .20)), 26.) * (F0 + (1. - F0) * pow(1. - max(dot(V, h), 0.), 5.)) * .25; }
  if (code == 2 || code == 12) col += E * alb * .55 * pow(1. - nv, 3.);
  if (glassy) col = env(vW, R, .015) * vec3(.80, .83, .82) * (.35 + .65 * cav);
  else if (code == 9) col = alb * E * .35 + e * (.05 + .95 * pow(1. - nv, 4.)) * cav;
  if (code == 6) { float h = vBu.w > 0. ? (vO.z - vBu.z) / vBu.w : 0., f = vBu.w > 0. ? .46 + .90 * exp(-h * h * 1.5) : .95; f *= behind ? 1.25 : 1.; col = alb * (E * .5 + uLamp.z * vec3(1., .70, .40) * f * on(vT.w)); }
  else if (code == 7) col = alb * E * .4 + uLamp.z * vec3(1., .72, .42) * 5.5 * on(vT.w);
  outC = vec4(done(max(air(col, vW), 0.)), 1.);
}`;
// cables: a hair's breadth, so that they are drawn at the width of a dot and thinned instead
const WIRE = { v: HEAD + /* glsl */`in vec4 wire; in vec2 own; in vec3 shine; uniform vec2 uRes; uniform vec3 uEye; out float vK; out vec3 vW, vC; uniform vec3 uMixA, uMixB; void main(){ int k = gl_VertexID; float e = float(k >> 1), s = float(k & 1) * 2. - 1.; vec3 w = vec3(wire.xy, mix(wire.z, wire.w, e)); w.z += sink(w, own.y) * (wire.w > 15.4 ? 1. - e : 1.); vW = w; vec4 a = projectionMatrix * viewMatrix * vec4(w, 1.), b = projectionMatrix * viewMatrix * vec4(wire.xy, w.z + (e > .5 ? -.2 : .2), 1.); vec2 d = (b.xy / max(b.w, .01) - a.xy / max(a.w, .01)) * uRes * (e > .5 ? -1. : 1.); d = length(d) > 1e-5 ? normalize(d) : vec2(0., 1.); float px = .0024 / max(a.w, .05) * projectionMatrix[1][1] * uRes.y * .5; vK = min(px, 1.); float half_ = max(px, 1.) * .5 + .0; a.xy += vec2(-d.y, d.x) * s * half_ / uRes * 2. * a.w; vC = (uMixA * shine.x + uMixB * shine.y) * (.30 + .30 * shine.z); gl_Position = a; }`,
  f: 'precision highp float; precision highp int; in float vK; in vec3 vW, vC; out vec4 outC; ' + FOOT + 'void main(){ if (shutout(vW)) discard; vec3 c = done(air(vC, vW)); outC = vec4(c * vK * .9, vK * .9); }' };
// the cards: on one, the file number, or a bar where the photograph has not been looked at; what the thing is called; which one of its kind
const CARD = { v: HEAD + /* glsl */`in vec3 tag; in uint iid; in vec4 info; uniform float uTime; out vec2 vU; out vec3 vW; out vec4 vA, vB; flat out vec4 vF; flat out vec3 vN; uniform vec3 uEye; void main(){ int i = int(iid); vec4 a = row(tP, i * 2), b = row(tP, i * 2 + 1); int m = int(a.w) * 4; vec4 lo = row(tM, m), st = row(tM, m + 1); vec2 q = vec2(gl_VertexID & 1, gl_VertexID >> 1); bool line = gl_InstanceID < 0; float r = (b.w - .5) * .9 + .16 * sin(uTime * (.5 + b.w) + b.w * 50.) * (1. + uSink.w * 3.); vec3 T = vec3(sin(r), -cos(r), 0.); vN = vec3(-cos(r), -sin(r), 0.); vec3 w = tag + vec3(-.010, 0., -.052) + T * (q.x - .5) * .092 - vec3(0., 0., q.y * .058); w.z += sink(a.xyz, b.w); vU = q; vW = w; vF = info; lit(i, clamp((tag - a.xyz - lo.xyz) / (st.xyz * 65535.), 0., 1.), vA, vB); gl_Position = projectionMatrix * viewMatrix * vec4(w, 1.); }`,
  f: /* glsl */`precision highp float; precision highp int; precision highp sampler2D; in vec2 vU; in vec3 vW; in vec4 vA, vB; flat in vec4 vF; flat in vec3 vN; out vec4 outC; uniform sampler2D tStamp, tWord; ${FOOT}
float cell(vec2 s, int g, vec2 dx, vec2 dy, vec2 k){ return s.x < 0. || s.x > 1. || s.y < 0. || s.y > 1. ? 1. : textureGrad(tStamp, vec2((float(g) + s.x) / 14., s.y), dx * k / vec2(14., 1.), dy * k / vec2(14., 1.)).r; }
void main(){ if (shutout(vW)) discard; vec3 V = normalize(uEye - vW), N = vN; vec2 u = vU; if (dot(N, V) < 0.) { N = -N; u.x = 1. - u.x; } vec2 dx = dFdx(vU), dy = dFdy(vU); vec2 h = (u - vec2(.5, .10)) * vec2(.092, .058); float hole = length(h); if (hole < .0026) discard; float t = 1., foot = max(length(dx), length(dy));
  if (foot < .12) { uint n = uint(vF.x + .5); { vec2 k = vec2(1. / .070, 1. / .19), s = (u - vec2(.08, .22)) * k; if (s.y > 0. && s.y < 1. && s.x > 0. && s.x < 12.) { if (n == 0u) t = min(t, s.y > .12 && s.y < .90 ? .02 : 1.); else { int c = int(s.x), g = c < 4 ? 10 + c : 0; if (c >= 4) { uint v = n; for (int i = 11; i > c; i--) v /= 10u; g = int(v % 10u); } t = min(t, cell(vec2(fract(s.x), s.y), g, dx, dy, k)); } } }
    { vec2 s = (u - vec2(.075, .50)) / vec2(.84, .20); if (s.x > 0. && s.x < 1. && s.y > 0. && s.y < 1.) { float k = vF.y; vec2 o = vec2(mod(k, 2.), floor(k * .5)); t = min(t, textureGrad(tWord, (o + s) / vec2(2., 12.), dx / vec2(.84 * 2., .20 * 12.), dy / vec2(.84 * 2., .20 * 12.)).r); } }
    { vec2 k = vec2(1. / .052, 1. / .145), s = (u - vec2(.08, .755)) * k; if (s.y > 0. && s.y < 1. && s.x > 0. && s.x < 8.) { int c = int(s.x), a = int(vF.z + .5), b = int(vF.w + .5), da = a > 99 ? 3 : a > 9 ? 2 : 1, db = b > 99 ? 3 : b > 9 ? 2 : 1; if (c < da) { int v = a; for (int i = da - 1; i > c; i--) v /= 10; t = min(t, cell(vec2(fract(s.x), s.y), v % 10, dx, dy, k)); } else if (c == da) { float d = abs((fract(s.x) - .5) + (s.y - .5) * .55); t = min(t, s.y > .1 && s.y < .95 ? smoothstep(.05, .10, d) : 1.); } else if (c <= da + db) { int v = b; for (int i = da + db; i > c; i--) v /= 10; t = min(t, cell(vec2(fract(s.x), s.y), v % 10, dx, dy, k)); } } } t = mix(t, .8, smoothstep(.04, .12, foot)); }
  else t = .8;
  float ea = max(abs(u.x - .5) - .5, abs(u.y - .5) - .5); vec3 alb = vec3(.86, .82, .73) * (.06 + .94 * t); alb *= hole < .0045 ? .55 : 1.;
  float la = length(vA.xyz), lb = length(vB.xyz); vec3 La = vA.xyz / max(la, 1e-6), Lb = vB.xyz / max(lb, 1e-6); float ra = min(la / max(vA.w, 1e-6), 1.), rb = min(lb / max(vB.w, 1e-6), 1.); vec3 E = uMixA * vA.w * (shape(dot(N, La), ra) + .55 * shape(-dot(N, La), ra)) + uMixB * vB.w * (shape(dot(N, Lb), rb) + .4 * shape(-dot(N, Lb), rb)); outC = vec4(done(max(air(alb * E, vW), 0.)), 1.); }` };
// two of the downloaded pictures become one: the colour with how rough it is, which way it faces with what it is made of
const weld = (R, side, a, b, chan, aniso) => { const rt = new THREE.WebGLRenderTarget(side, side, { depthBuffer: false, stencilBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter }); rt.texture.colorSpace = THREE.NoColorSpace; rt.texture.anisotropy = aniso; const m = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: 'void main(){ gl_Position = vec4(vec2((gl_VertexID << 1) & 2, gl_VertexID & 2) * 2. - 1., 0., 1.); }', fragmentShader: `precision highp float; precision highp sampler2D; uniform sampler2D a, b; out vec4 o; void main(){ ivec2 p = ivec2(gl_FragCoord.xy); o = vec4(texelFetch(a, p, 0).rgb, texelFetch(b, p, 0).${chan}); }`, uniforms: { a: { value: a }, b: { value: b } }, depthTest: false, depthWrite: false }), g = new THREE.BufferGeometry(); g.setDrawRange(0, 3); const s = new THREE.Scene(), o = new THREE.Mesh(g, m); o.frustumCulled = false; s.add(o); const was = R.getRenderTarget(); R.setRenderTarget(rt); R.render(s, new THREE.Camera()); R.setRenderTarget(was); m.dispose(); g.dispose(); return rt; };
const table = (a, w, h, type, f = THREE.RGBAFormat) => { const t = new THREE.DataTexture(a, w, h, f, type); t.needsUpdate = true; return t; };

// The lamps of the ballroom, which also show through the sheet from outside. When the jail's clock leaves out its minute they go out for two seconds and more; the cables give an inch, with a jolt that dies away; then all of it is wound up again, a tooth at a time.
export const lamps = { t: 1e3, back: 1e3, low: 0, v: 0, swing: 0, dark: false, cut() { this.t = 0; },
  step(dt, S) { this.t += dt; const dark = this.dark = this.t < 2.4, calm = S.calm, K = U.uMixK.value; this.back = dark ? 0 : this.back + dt; if (dark && !calm) { const h = Math.min(dt, .02); this.v += (-(this.low - .0254) * 420 - this.v * 9) * h; this.low += this.v * h; this.swing = 1; } else { this.v = 0; this.low = Math.max(0, this.low - (Math.floor(this.back * 3.2) % 2 ? .0032 : 0) * dt); this.swing = Math.max(0, this.swing - dt * .12); } const on = Math.min(1, this.back / (calm ? 1.2 : .9)); K.y = dark ? Math.max(0, 1 - this.t * 14) : on * on * (3 - 2 * on); } };
export class Hang {
  constructor(zone, q) { this.zone = zone; this.q = q; this.group = new THREE.Group(); this.group.matrixAutoUpdate = false; }
  async load(R) {
    const { zone, q } = this, H = this.H = zone.J.hang, dir = `${q.base}data/${zone.name}/`, s = q.phone ? '_s' : '', pic = n => image(`${dir}${n}${s}.webp${q.v}`).then(i => { const t = texture(i, { mips: false }); t.minFilter = t.magFilter = THREE.NearestFilter; return t; });
    const [raw, a, n, m, w, cloth, hide, wood] = await Promise.all([gunzip(dir + 'hang.bin' + q.v), pic('hang_a'), pic('hang_n'), pic('hang_m'), image(`${q.base}tex/tags.webp${q.v}`), scan('linen', q), scan('leather', q), scan('oak', q)]), A = i => unpack(raw, H.dir[i]); this.A = A; const side = a.image.width; this.ta = weld(R, side, a, m, 'g', q.phone ? 2 : 4); this.tn = weld(R, side, n, m, 'r', q.phone ? 2 : 4); for (const t of [a, n, m]) { t.dispose(); t.image.close?.(); }
    const N = H.n, p = A(H.p), k = A(H.k), tint = A(H.t), P = this.P = new Float32Array(N * 3), rows = Math.ceil(N * 2 / 1024), X = new Float32Array(1024 * rows * 4); this.k = k; this.f = A(H.f); this.ds = A(H.ds); this.seen = A(H.s); this.o = A(H.o); this.seed = new Float32Array(N); this.sph = new Float32Array(N * 4);
    for (let i = 0; i < N; i++) { const o = i * 8, M = H.models[k[i]]; for (let c = 0; c < 3; c++) { P[i * 3 + c] = X[o + c] = H.q[c] + p[i * 3 + c] * H.q[3 + c]; X[o + 4 + c] = (tint[i * 3 + c] / 255) ** 2 * 6.25; } X[o + 3] = k[i]; this.seed[i] = X[o + 7] = (i * .61803398875) % 1; const c = [0, 1, 2].map(j => M.q[j] + M.q[3 + j] * 32767.5); this.sph.set([P[i * 3] + c[0], P[i * 3 + 1] + c[1], P[i * 3 + 2] + c[2], Math.hypot(...M.z) / 2], i * 4); }
    const mt = new Float32Array(1024 * 4); H.models.forEach((M, i) => { mt.set([M.q[0], M.q[1], M.q[2], M.k, M.q[3], M.q[4], M.q[5], 0, ...(M.b ? M.b.slice(0, 4) : [0, 0, 0, 0])], i * 16); }); const l = A(H.l), lr = Math.ceil(N * 16 / 1024), lt = new Uint8Array(1024 * lr * 4); lt.set(l);
    const mean = this.mean = new Float32Array(N * 2); for (let i = 0; i < N; i++) for (let g = 0; g < 2; g++) { let v = 0; for (let c = 0; c < 8; c++) v += (l[i * 64 + g * 32 + c * 4 + 3] / 255) ** 4 / 8; mean[i * 2 + g] = v * H.ls[g]; }
    const room = zone.rooms[0], u = this.u = { tP: { value: table(X, 1024, rows, THREE.FloatType) }, tM: { value: table(mt, 1024, 1, THREE.FloatType) }, tL: { value: table(lt, 1024, lr, THREE.UnsignedByteType) }, uLsc: { value: new THREE.Vector2(...H.ls) }, uSink: { value: new THREE.Vector4() }, uLamp: { value: new THREE.Vector4(1, 1e3, 2.1, 0) }, tA: { value: this.ta.texture }, tN: { value: this.tn.texture }, tCloth: { value: cloth.n }, tHide: { value: hide.n }, tWood: { value: wood.n }, uEnv: room.uEnv, uRoomLo: room.uLo, uRoomHi: room.uHi, uProbe: room.uP, uProbeL: room.uL, uEnvLod: { value: Math.log2(q.cube) - 1 }, uG0: zone.g0, uG1: zone.g1, uEye: U.uEye, uMixA: U.uMixA, uMixB: U.uMixB, uMixK: U.uMixK, uAir: U.uAir, uAirK: U.uAirK, uFlat: U.uFlat, uTime: U.uTime, uRes: U.uRes, tStamp: q.custom.page.uniforms.tStamp, tWord: { value: texture(w, { aniso: 4 }) } };
    const mk = (S, o) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: S.v, fragmentShader: S.f, uniforms: u, ...o }), mat = this.mat = mk({ v: VERT, f: FRAG }, { side: THREE.DoubleSide, name: 'hang' }), far = this.far = mk({ v: VERT, f: FRAG }, { side: THREE.DoubleSide, name: 'hangfar', defines: { COARSE: '' } }), many = new Uint32Array(H.models.length); for (let i = 0; i < N; i++) many[k[i]]++;
    this.sets = H.models.map((M, i) => { const pos = new THREE.BufferAttribute(A(M.p), 3), uv = new THREE.BufferAttribute(A(M.u), 2, true); return [...M.i, M.w].map(j => { const g = new THREE.InstancedBufferGeometry(), low = Array.isArray(j); if (low) { const p = A(j[0]), n = p.length / 3, four = (a, C, w) => { if (w === 4) return a; const b = new C(n * 4); for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) b[i * 4 + c] = a[i * 3 + c]; return b; }; g.setAttribute('position', new THREE.BufferAttribute(four(p, Uint16Array, 3), 4)); g.setAttribute('col', new THREE.BufferAttribute(A(j[2]), 4, true)); g.setAttribute('nor', new THREE.BufferAttribute(A(j[3]), 4, true)); } else { g.setAttribute('position', pos); g.setAttribute('uv', uv); } g.setIndex(new THREE.BufferAttribute(A(low ? j[1] : j), 1)); const ids = new THREE.InstancedBufferAttribute(new Uint32Array(many[i]), 1); ids.setUsage(THREE.DynamicDrawUsage); g.setAttribute('iid', ids); g.instanceCount = 0; const o = new THREE.Mesh(g, low ? far : mat); o.frustumCulled = false; o.matrixAutoUpdate = false; o.visible = false; o.name = 'hang'; this.group.add(o); return { o, g, ids, n: 0, tris: g.index.count / 3 }; }); });
    { const c = A(H.c), z = A(H.cz), own = A(H.co), n = own.length, W = new Float32Array(n * 4), O = new Float32Array(n * 2), S = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const j = own[i]; W.set([P[j * 3] + c[i * 3] / 8000, P[j * 3 + 1] + c[i * 3 + 1] / 8000, P[j * 3 + 2] + c[i * 3 + 2] / 8000, z[i] / 4000], i * 4); O[i * 2] = j; O[i * 2 + 1] = this.seed[j]; S.set([mean[j * 2], mean[j * 2 + 1], (i * .754877) % 1], i * 3); } const g = new THREE.InstancedBufferGeometry(); g.setIndex([0, 1, 2, 2, 1, 3]); g.setAttribute('wire', new THREE.InstancedBufferAttribute(W, 4)); g.setAttribute('own', new THREE.InstancedBufferAttribute(O, 2)); g.setAttribute('shine', new THREE.InstancedBufferAttribute(S, 3)); g.instanceCount = n; const o = new THREE.Mesh(g, mk(WIRE, { transparent: true, premultipliedAlpha: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, depthWrite: false, side: THREE.DoubleSide, name: 'wire' })); o.frustumCulled = false; o.matrixAutoUpdate = false; o.renderOrder = 5; o.name = 'wire'; this.group.add(o); this.wire = o; }
    { const t = A(H.tag), T = this.T = new Float32Array(N * 3), I = new Float32Array(N * 4), id = new Uint32Array(N); for (let i = 0; i < N; i++) { for (let c = 0; c < 3; c++) T[i * 3 + c] = P[i * 3 + c] + t[i * 3 + c] / 8000; id[i] = i; const kd = H.models[k[i]].k; I.set([this.seen[i] ? this.f[i] : 0, kd, this.o[i], H.kinds[kd][1]], i * 4); } const g = new THREE.InstancedBufferGeometry(); g.setIndex([0, 1, 2, 2, 1, 3]); g.setAttribute('tag', new THREE.InstancedBufferAttribute(T, 3)); g.setAttribute('info', new THREE.InstancedBufferAttribute(I, 4)); g.setAttribute('iid', new THREE.InstancedBufferAttribute(id, 1)); g.instanceCount = N; const o = new THREE.Mesh(g, mk(CARD, { side: THREE.DoubleSide, name: 'card' })); o.frustumCulled = false; o.matrixAutoUpdate = false; o.name = 'card'; this.group.add(o); this.cards = o; }
    this.see = A(H.see); this.wide = H.dir[H.see][2]; return this;
  }
  // which of them, and how finely: what can be seen from this part of the floor was worked out beforehand
  cull(pl, eye, detail = 1) {
    const { H, sph, k, sets, see, wide } = this, [gx, gy, gs, nx, ny] = H.grid, ix = Math.floor((eye.x - gx) / gs), iy = Math.floor((eye.y - gy) / gs), inside = ix >= 0 && iy >= 0 && ix < nx && iy < ny, cell = eye.z > 2.45 ? -1 : inside ? iy * nx + ix : eye.x < gx ? nx * ny : nx * ny + 1; for (const L of sets) for (const s of L) s.n = 0; let tris = 0, seen = 0;
    for (let i = 0; i < H.n; i++) {
      if (cell >= 0 && !(see[cell * wide + (i >> 3)] >> (i & 7) & 1)) continue; const x = sph[i * 4], y = sph[i * 4 + 1], z = sph[i * 4 + 2], r = sph[i * 4 + 3]; let out = false; for (let p = 0; p < 24; p += 4) if (pl[p] * x + pl[p + 1] * y + pl[p + 2] * z + pl[p + 3] < -r - .05) { out = true; break; } if (out) continue;
      const d = Math.max(0, Math.hypot(x - eye.x, y - eye.y, z - eye.z) - r) / detail, s = sets[k[i]][d < 1.5 + 2.6 * r ? 0 : d < 4.5 + 9 * r ? 1 : 2]; s.ids.array[s.n++] = i; seen++; }
    for (const L of sets) for (const s of L) { s.o.visible = s.n > 0; s.g.instanceCount = s.n; if (s.n) { s.ids.clearUpdateRanges(); s.ids.addUpdateRange(0, s.n); s.ids.needsUpdate = true; tris += s.n * s.tris; } } this.shown = seen; this.tris = tris; return tris;
  }
  step(S) { const u = this.u, L = lamps, calm = S.calm; u.uSink.value.set(calm ? 0 : L.low, calm ? 0 : .0065, U.uTime.value, L.swing); u.uLamp.value.set(L.dark && L.t > .07 ? 0 : 1, L.dark ? 1e3 : calm ? (L.back > .4 ? 1e3 : 0) : L.back, 2.1, 0); }
  // the clocks among them, for the ear
  clocks() { const { H, k, P } = this; if (!H) return null; return this.ck ||= [...k.keys()].filter(i => H.kinds[H.models[k[i]].k][0] === 'clock').map((i, n) => ({ p: [P[i * 3], P[i * 3 + 1], P[i * 3 + 2] + .3], at: (n * .61803398875) % 1, per: [1, .5, 1, .8, 1, .6][n % 6], f: 2300 + 2100 * ((n * .7548776662) % 1) })); }
  // the piece whose box, or whose card, holds the place
  at(P) {
    const { H, k } = this; let best = -1, size = 1e9; if (!H) return -1;
    for (let i = 0; i < H.n; i++) { const x = P.x - this.P[i * 3], y = P.y - this.P[i * 3 + 1], z = P.z - this.P[i * 3 + 2]; if (x > 1.6 || x < -1.6 || y > 1.6 || y < -1.6 || z < -.25 || z > 2.3) continue; const tx = P.x - this.T[i * 3] + .01, ty = P.y - this.T[i * 3 + 1], tz = P.z - this.T[i * 3 + 2] + .081; if (Math.abs(tx) < .035 && Math.abs(ty) < .056 && Math.abs(tz) < .036) return i; const q = H.models[k[i]].q, e = .02; if (x < q[0] - e || y < q[1] - e || z < q[2] - e || x > q[0] + q[3] * 65535 + e || y > q[1] + q[4] * 65535 + e || z > q[2] + q[5] * 65535 + e) continue; const v = q[3] * q[4] * q[5]; if (v < size) { size = v; best = i; } }
    return best;
  }
  // { kind, which of how many, file number, whether the photograph has been looked at, the data set }
  what(i) { const { H } = this, kd = H.models[this.k[i]].k; return { kind: H.kinds[kd][0], n: this.o[i], of: H.kinds[kd][1], f: this.f[i], seen: !!this.seen[i], ds: this.ds[i] }; }
  dispose() { this.group.traverse(o => { o.geometry?.dispose(); o.material?.dispose?.(); }); this.ta?.dispose(); this.tn?.dispose(); for (const k of ['tP', 'tM', 'tL', 'tWord']) this.u?.[k].value.dispose(); }
}
