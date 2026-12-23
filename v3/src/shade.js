// The black figures take the light away from whatever is behind them. Each is three rounded rods and four balls to the lamp (after Iwanicki, "Lighting Technology of The Last of Us", 2013); what they hide is multiplied into the picture.
import * as THREE from 'three';
import { U } from './surface.js';
const MAX = 1600;
export class Shade {
  constructor() {
    const g = this.geo = new THREE.InstancedBufferGeometry(), b = new THREE.BoxGeometry(2, 2, 2); g.setAttribute('position', b.getAttribute('position')); g.setIndex(b.getIndex());
    this.P = new Float32Array(MAX * 4); this.D = new Float32Array(MAX * 4); [['iP', this.P], ['iD', this.D]].forEach(([k, a]) => { const t = new THREE.InstancedBufferAttribute(a, 4); t.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, t); }); this.n = 0;
    this.mat = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.BackSide, depthTest: false, depthWrite: false, transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.DstColorFactor, blendDst: THREE.ZeroFactor,
      uniforms: { tDepth: { value: null }, uInv: { value: new THREE.Matrix4() }, uVP: { value: new THREE.Matrix4() }, uEye: U.uEye, uLen: { value: 7 } },
      vertexShader: /* glsl */`precision highp float; in vec3 position; in vec4 iP, iD; uniform mat4 uVP; uniform float uLen; flat out vec4 fP, fD; flat out vec4 fS;
      void main(){ vec3 D = vec3(iD.xy, sqrt(max(1. - dot(iD.xy, iD.xy), .0025))); float hl = length(D.xy); vec2 S = hl > 1e-3 ? -D.xy / hl : vec2(1., 0.); float L = min(1.85 * iP.w * hl / D.z, uLen); vec2 T = vec2(-S.y, S.x);
        vec3 w = vec3(iP.xy + S * mix(-1.25, L + 1.25, position.x * .5 + .5) + T * position.y * (1.05 + L * .5 * tan(min(iD.w, .9))), iP.z + mix(-.7, 2.1 * iP.w, position.z * .5 + .5)); fP = iP; fD = vec4(D, abs(iD.z)); fS = vec4(S, iD.w, iD.z < 0. ? 0. : 1.); gl_Position = uVP * vec4(w, 1.); }`,
      fragmentShader: /* glsl */`precision highp float; precision highp sampler2D; uniform sampler2D tDepth; uniform mat4 uInv; uniform vec3 uEye; uniform float uLen; flat in vec4 fP, fD, fS; out vec4 o;
      vec3 W(ivec2 p){ ivec2 s = textureSize(tDepth, 0); p = clamp(p, ivec2(0), s - 1); vec4 q = uInv * vec4((vec2(p) + .5) / vec2(s) * 2. - 1., texelFetch(tDepth, p, 0).r * 2. - 1., 1.); return q.xyz / q.w; }
      float rod(vec3 p, vec3 D, float z0, float z1, float R, float th){ vec3 A = vec3(fP.xy, fP.z + z0 * fP.w), u = vec3(0., 0., (z1 - z0) * fP.w), w = p - A; R *= fP.w; float b = dot(D, u), c = dot(u, u), s = clamp((dot(u, w) - b * dot(D, w)) / max(c - b * b, 1e-5), 0., 1.); vec3 v = A + u * s - p; float l = max(length(v), 1e-3), al = asin(min(R / l, .999)), ph = acos(clamp(dot(v, D) / l, -1., 1.)); return 1. - min(1., al * al / (th * th)) * (1. - smoothstep(abs(th - al), th + al, ph)); }
      float ball(vec3 p, vec3 N, float z, float R){ vec3 v = vec3(fP.xy, fP.z + z * fP.w) - p; float l2 = dot(v, v); return max(dot(v, N), 0.) * inversesqrt(l2) * min(R * R / l2, 1.); }
      void main(){ ivec2 ip = ivec2(gl_FragCoord.xy) * 2; float d = texelFetch(tDepth, min(ip, textureSize(tDepth, 0) - 1), 0).r; if (d >= 1.) discard; vec3 p = W(ip); vec2 q = p.xy - fP.xy; float al = dot(q, fS.xy), up = (p.z - fP.z) / fP.w; if (up < -.7 || up > 2.1 || al < -1.25) discard;
        vec3 r = W(ip + ivec2(1, 0)) - p, l = p - W(ip - ivec2(1, 0)), u = W(ip + ivec2(0, 1)) - p, b = p - W(ip - ivec2(0, 1)); vec3 N = normalize(cross(dot(r, r) < dot(l, l) ? r : l, dot(u, u) < dot(b, b) ? u : b)); if (dot(N, uEye - p) < 0.) N = -N;
        float a = 1. - min(.75, ball(p, N, .32, .15) + ball(p, N, .72, .17) + ball(p, N, 1.15, .21) + ball(p, N, 1.6, .11)); a = mix(1., a, fS.w); float k = min(1., fD.w * max(dot(N, fD.xyz), 0.) / max(fD.z, .18));
        float s = min(rod(p, fD.xyz, .10, .85, .135, fS.z), min(rod(p, fD.xyz, .92, 1.38, .20, fS.z), rod(p, fD.xyz, 1.58, 1.64, .115, fS.z))); s = mix(s, 1., smoothstep(uLen * .45, uLen, al));
        float m = mix(a, s * mix(1., a, .5), k); m = mix(m, 1., smoothstep(34., 58., distance(p, uEye))); o = vec4(m); }` });
    this.mesh = new THREE.Mesh(g, this.mat); this.mesh.frustumCulled = false; this.scene = new THREE.Scene(); this.scene.add(this.mesh); this.scene.matrixWorldAutoUpdate = false; this.cam = new THREE.Camera();
  }
  add(x, y, z, k, L) { for (const D of L) this.one(x, y, z, k, D); }
  one(x, y, z, k, D) { if (this.n >= MAX) return; const i = this.n++ * 4; this.P[i] = x; this.P[i + 1] = y; this.P[i + 2] = z; this.P[i + 3] = k; this.D[i] = D[0]; this.D[i + 1] = D[1]; this.D[i + 2] = D[2]; this.D[i + 3] = D[3]; }
  run(r, cam, depth, rt) {
    r.setRenderTarget(rt); r.setClearColor(0xffffff, 1); r.clear(); r.setClearColor(0, 1); if (!this.n) return; const u = this.mat.uniforms; u.tDepth.value = depth; u.uVP.value.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); u.uInv.value.copy(u.uVP.value).invert();
    for (const k of ['iP', 'iD']) { const a = this.geo.getAttribute(k); a.clearUpdateRanges(); a.addUpdateRange(0, this.n * 4); a.needsUpdate = true; } this.geo.instanceCount = this.n; const ac = r.autoClear; r.autoClear = false; r.render(this.scene, this.cam); r.autoClear = ac;
  }
}
// Where the light comes from for someone standing at f: up to three lamps, each as [direction x, y; its share of what falls on the ground there, below nothing after the first; how wide it looks].
const step = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
export function lit(f, zone, out = []) {
  const J = zone.J; let n = 0; const put = (x, y, w, th) => { const D = out[n] || (out[n] = new Float32Array(4)); D[0] = x; D[1] = y; D[2] = n ? -w : w; D[3] = th; n++; };
  if (J.lamps && f.x > (J.lampsFrom ?? -1e9)) { const C = [], m = J.moon; let s = J.amb || .07; if (m) { const e = (J.moonE || .12) * Math.max(m[2], 0); s += e; C.push([e, m[0], m[1], .07]); }
    for (const l of J.lamps) { const a = l[0] - f.x, b = l[1] - f.y, c = l[2] - f.z; if (c < .6) continue; const d2 = a * a + b * b + c * c; if (d2 > 8100) continue; const d = Math.sqrt(d2), k = l[4] ? Math.max(0, 1 - (d2 / (l[4] * l[4])) ** 2) ** 2 : 1, e = l[3] / Math.max(d2, .3) * (c / d) * k; s += e; if (e > .01) C.push([e, a / d, b / d, Math.max(.07, Math.min(.6, l[5] * 1.6 / d))]); }
    C.sort((a, b) => b[0] - a[0]); for (const c of C) { const w = c[0] / s; if (w < .05 || n > 2) break; put(c[1], c[2], w * step(.05, .13, w), c[3]); } if (!n) put(0, 0, .02, .8); out.length = n; return out; }
  const g = zone.lightAt(f.x, f.y, f.z + 1.1, f.tmp || (f.tmp = new Float32Array(6))), r = Math.hypot(g[3], g[4], g[5]) || 1e-6, w = Math.min(.92, r * 1.1), z = Math.max(g[5] / r, .12), q = Math.hypot(g[3] / r, g[4] / r, z); put(g[3] / r / q, g[4] / r / q, w * z / (w * z + (1 - w) * .5 + .02), .85 - .5 * Math.min(1, r)); out.length = 1; return out;
}
