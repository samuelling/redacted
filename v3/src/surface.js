// Every lit surface: light comes from the bake (sheet, vertex or prop), shine from the room's own reflection.
import * as THREE from 'three';
import { GLSL as OWN } from './print_glsl.js';
import { GLSL as NET } from './drape.js';

export const U = {                          // shared by every surface
  uTime: { value: 0 }, uAir: { value: new THREE.Vector4(0, 0, 0, 0) }, uAirK: { value: new THREE.Vector4(.12, 0, 0, 0) }, uFlat: { value: 0 }, uMirror: { value: null }, uMirrorOn: { value: 0 }, uMirrorM: { value: new THREE.Matrix4() }, uMirrorZ: { value: 0 }, uRes: { value: new THREE.Vector2(1, 1) }, uEye: { value: new THREE.Vector3() }, uClip: { value: -1e6 }, uFlash: { value: new THREE.Vector4(0, 0, 0, 0) }, uFlashC: { value: new THREE.Vector3(1, 1, 1) }, uTorch: { value: new THREE.Vector4(0, 0, 0, 0) }, uTorchD: { value: new THREE.Vector3(0, 1, 0) }, uFly: { value: new THREE.Vector4(24, 24, 6, -1) }, uWind: { value: new THREE.Vector3(.5, -1.5, .06) }, uField: { value: new THREE.Vector4(-188.4, 13, 2731783, 0) }, uVig: { value: new THREE.Vector4(0, 0, 1, 1) }, uVig2: { value: new THREE.Vector4(0, 0, 1, 0) }, uNE: { value: new THREE.Vector3(.1, .1, .1) }, uND: { value: new THREE.Vector3(0, 0, .4) }, uVeil: { value: null }, uVeilR: { value: new THREE.Vector4(0, 0, 1, 1) }, uMixA: { value: new THREE.Vector3(1, 1, 1) }, uMixB: { value: new THREE.Vector3(1, 1, 1) }, uMixK: { value: new THREE.Vector4(1, 1, 1, 0) }, tGround: { value: null }, uGr: { value: new THREE.Vector4(0, 0, 1, 1) }, uG0: { value: new THREE.Vector4() }, uG1: { value: new THREE.Vector4() }, uW0: { value: new THREE.Vector4() }, uW1: { value: new THREE.Vector4() },
};
// a place next door is seen through its doorway and nowhere else: which way the door faces, where it is, which side the place is on; the door's middle, half its width, how deep it is
export const GATE = /* glsl */`uniform vec4 uG0, uG1;
bool shutout(vec3 w){ if (uG0.w < .5) return false; vec2 p = uG0.x > .5 ? w.xy : w.yx; float d = (p.x - uG0.y) * uG0.z; return d < -.03 && (d < -uG1.z || abs(p.y - uG1.x) > uG1.y); }
`;
// how much air lies between here and there: thick on the ground, thinner above it, added up along the line of sight
export const MURK = /* glsl */`
float murk(vec3 w, vec3 e, vec4 A, vec4 K){ float D = max(length(w - e) - K.w, 0.), h = 1.; if (K.y > 0.) { float a = max(w.z - K.z, 0.) * K.y, b = max(e.z - K.z, 0.) * K.y, d = b - a; h = abs(d) < 1e-3 ? exp(-a) : (exp(-a) - exp(-b)) / d; } return 1. - exp(-D * A.w * h); }
`;
export const LIGHT = /* glsl */`
float shape(float c, float r){ r = min(r, .92); float a = (1. - r) / (1. + r), p = 1. + 2. * r; return a + (1. - a) * (p + 1.) * pow(clamp(.5 + .5 * c, 0., 1.), p); }
vec3 unrgbm(vec4 c, float s){ return c.rgb * c.rgb * (c.a * c.a * s); }
`;
export const OCT = /* glsl */`
vec3 unoct(vec2 e){ vec3 v = vec3(e, 1. - abs(e.x) - abs(e.y)); if (v.z < 0.) v.xy = (1. - abs(v.yx)) * vec2(v.x >= 0. ? 1. : -1., v.y >= 0. ? 1. : -1.); return normalize(v); }
`;
const VERT = /* glsl */`
precision highp float; precision highp int; precision highp sampler2D; precision highp usampler2D;
uniform mat4 viewMatrix, projectionMatrix; uniform vec4 uQ;
in vec3 position; in vec2 normal;
#ifdef OWNUV
in vec2 uv; out vec2 vUV;
#endif
out vec3 vW, vN, vO, vON; out vec4 vTint;
#ifdef REPEAT
in vec4 off; flat out vec4 vOff;
#endif
#ifdef VCOL
in vec3 col;
#endif
#if defined(LM)
in vec2 luv; out vec2 vL;
#elif defined(VTX)
in vec4 lite; in vec3 ldir; out vec3 vE, vD; uniform float uLs;
#ifdef HEAP
in vec4 anc; uniform sampler2D uVeil; flat out float vBlack;
#endif
#else
in uint iid; uniform vec3 uNE, uND; uniform sampler2D tX, tL; uniform float uLs; out vec3 vE, vD; flat out float vBlack; flat out uint vI;
#ifdef AO
in float ao; out float vAO;
#endif
#endif
${OCT}
#if !defined(LM)
vec3 unrgbm(vec4 c, float s){ return c.rgb * c.rgb * (c.a * c.a * s); }
#endif
#ifdef DRAPE
${NET}
#endif
#if defined(FLY) || defined(NEARSHEET)
uniform float uTime; uniform vec4 uFly, uField; uniform vec3 uWind, uEye;
#ifdef NEARSHEET
flat out float vBk; uniform sampler2D uVeil; uniform vec4 uVeilR;
#endif
vec4 cell4(uint i){ uint a = i * 747796405u + 2891336453u; a = ((a >> ((a >> 28u) + 4u)) ^ a) * 277803737u; a = (a >> 22u) ^ a; uint b = a * 1664525u + 1013904223u; b ^= b >> 16; b *= 2246822519u; b ^= b >> 13; return vec4(float(a & 65535u), float(a >> 16), float(b & 65535u), float(b >> 16)) / 65535.; }
uniform sampler2D tGround; uniform vec4 uGr; float ground(vec2 p){ vec2 q = (p - uGr.xy) / uGr.zw; return texture(tGround, q).r; }
#endif
void main(){
#ifdef INST
  vI = iid;
#endif
  vec3 p = uQ.xyz + position * uQ.w, n = unoct(normal);
#ifdef DRAPE
  drape(uv, p, n);
#endif
  vO = p; vON = n; vTint = vec4(1., 1., 1., 0.);
#if defined(INST)
  int i = int(iid) * 4; ivec2 q = ivec2(i & 1023, i >> 10); vec4 a = texelFetch(tX, q, 0), b = texelFetch(tX, q + ivec2(1, 0), 0), c = texelFetch(tX, q + ivec2(2, 0), 0); int j = int(iid) * 4; ivec2 r = ivec2(j & 1023, j >> 10); vec4 e = texelFetch(tL, r, 0), d = texelFetch(tL, r + ivec2(1, 0), 0); vTint = texelFetch(tL, r + ivec2(2, 0), 0); vec4 k = texelFetch(tL, r + ivec2(3, 0), 0); vBlack = k.g; vTint.rgb *= vTint.rgb;
#ifdef FLY
  { float r = vTint.a, t = uTime; vec3 B = uFly.xyz * 2., P0 = vec3(a.w, b.w, c.w); float w = .6 + .8 * fract(r * 7.7); vec3 q = P0 + uWind * t * w + vec3(sin(t * .7 * w + r * 40.) * .9, cos(t * .5 * w + r * 60.) * .9, sin(t * .9 * w + r * 90.) * .5); vec3 o = vec3(uEye.xy, uFly.w + uFly.z); q = mod(q - o + uFly.xyz, B) - uFly.xyz + o; float x = t * (1.2 + 2.6 * fract(r * 3.1)) * (r > .5 ? 1. : -1.) + r * 50., y = t * (.7 + 1.7 * fract(r * 5.3)) + r * 80.; float cx = cos(x), sx = sin(x), cy = cos(y), sy = sin(y); float cz = cos(r * 100.), sz = sin(r * 100.); mat3 m = mat3(cz, sz, 0., -sz, cz, 0., 0., 0., 1.) * mat3(1., 0., 0., 0., cx, sx, 0., -sx, cx) * mat3(cy, 0., -sy, 0., 1., 0., sy, 0., cy); m = transpose(m); float z = smoothstep(.9, 2.4, length(q - uEye)) * (.75 + .5 * fract(r * 13.)); a = vec4(m[0] * z, q.x); b = vec4(m[1] * z, q.y); c = vec4(m[2] * z, q.z); }
#endif
#ifdef NEARSHEET
  { uint ix = iid; vec4 h = cell4(ix); vec2 o = uField.xy + (vec2(float(ix % 1884u), float(ix / 1884u)) + .5 + (h.yz - .5) * .75) * vec2(.2, .26); float d = length(o - uEye.xy), k = 1. - smoothstep(8., 14., d), an = (h.x - .5) * 6.28, cs = cos(an), sn = sin(an), st = fract(h.w * 91.7), s2 = fract(h.y * 57.3); a = vec4(cs, -sn, 0., o.x); b = vec4(sn, cs, 0., o.y); vec2 c2 = p.xy / vec2(.108, .14); float cx = c2.x * cos(s2 * 6.28) + c2.y * sin(s2 * 6.28); p.z = k * (max(cx - .1, 0.) * max(cx - .1, 0.) * (.03 + .075 * st) + .006 * sin(c2.y * 3. + st * 9.) + .012 * s2); n = normalize(vec3(-k * 2. * max(cx - .1, 0.) * (.03 + .075 * st) * vec2(cos(s2 * 6.28), sin(s2 * 6.28)) / vec2(.108, .14), 1.)); c = vec4(0., 0., 1., ground(o) + .004 + h.w * .022 * k); vTint = vec4(1., 1., 1., h.x); vBlack = 0.; { vec2 e = vec2(.36, 0.); if (max(abs(ground(o + e) - ground(o - e)), abs(ground(o + e.yx) - ground(o - e.yx))) > .42) { a *= 0.; b *= 0.; c *= 0.; a.w = o.x; b.w = o.y; c.w = -50.; } } vBk = texture(uVeil, (o - uVeilR.xy) * uVeilR.zw).r > .02 + .96 * fract(h.y * 91.3) ? -1. : fract(h.w * 653.7); }
#endif
#ifdef DEFORM_CALL
  DEFORM_CALL
#endif
  vec3 s = vec3(length(vec3(a.x, b.x, c.x)), length(vec3(a.y, b.y, c.y)), length(vec3(a.z, b.z, c.z))); vO = p * s; vec4 P = vec4(p, 1.); p = vec3(dot(a, P), dot(b, P), dot(c, P)); vec3 m = n / (s * s); n = normalize(vec3(dot(a.xyz, m), dot(b.xyz, m), dot(c.xyz, m)));
#ifdef UNILIT
  vE = uNE; vD = uND;
#else
  vE = unrgbm(e, uLs); vD = d.xyz * 2. - 1.;
#endif
#ifdef AO
  vAO = ao;
#endif
#elif defined(VTX)
  vE = unrgbm(lite, uLs); vD = ldir;
#ifdef HEAP
  vBlack = texelFetch(uVeil, ivec2(anc.xy * 255. + .5), 0).r > anc.z ? 1. : 0.;
#endif
#else
  vL = luv;
#endif
#ifdef REPEAT
  p.x += (p.x - REPEAT) * .0007; p.xy *= off.w; n.xy *= off.w; p += off.xyz; vO = p; vON = n; vOff = off;
#endif
#ifdef VCOL
  vTint.rgb *= col * col;
#endif
#ifdef OWNUV
  vUV = uv;
#endif
  vW = p; vN = n; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.);
}`;
const FRAG = /* glsl */`
precision highp float; precision highp int; precision highp sampler2D; precision highp samplerCube;
in vec3 vW, vN, vO, vON; in vec4 vTint; out vec4 outC;
uniform float uHaze; uniform vec3 uEye, uTint, uEmit, uMixA, uMixB; uniform vec4 uMixK; uniform float uTile, uRough, uMetal, uNrm, uCoat, uSheen, uTime, uClip, uFlat, uProbeL, uTrans, uGain; uniform vec4 uAir, uAirK, uFlash, uTorch, uHost, uHostAt; uniform vec3 uTorchD, uFlashC, uRoomLo, uRoomHi, uProbe; uniform samplerCube uEnv; uniform float uEnvLod; uniform sampler2D uMirror; uniform float uMirrorOn, uMirrorZ; uniform vec2 uRes; uniform mat4 uMirrorM; uniform float uVoid;
#ifdef REPEAT
flat in vec4 vOff;
#endif
#if defined(TEX) || defined(ATLAS)
uniform sampler2D tA, tN;
#endif
#ifdef OWNUV
in vec2 vUV;
#endif
#if defined(LM)
in vec2 vL; uniform sampler2D tE, tD; uniform float uLs, uLg;
#else
in vec3 vE, vD;
#endif
#ifdef HEAP
flat in float vBlack;
#endif
#ifdef INST
flat in float vBlack; flat in uint vI;
#ifdef NEARSHEET
flat in float vBk;
#endif
#endif
#if defined(FIELD) || defined(PAGE)
${OWN}
uint layout_(uint h){ uint L = (h >> 7) % 48u; bool d = (L >= 14u && L <= 19u) || (L >= 24u && L <= 26u) || L >= 45u || L == 32u; return d && ((h >> 20) & 3u) != 0u ? (h >> 9) % 14u : L; }
#endif
#ifdef FIELD
uniform sampler2D tPages, tStamp, uVeil; uniform vec4 uField, uVeilR; vec4 cell4(uint i){ uint a = i * 747796405u + 2891336453u; a = ((a >> ((a >> 28u) + 4u)) ^ a) * 277803737u; a = (a >> 22u) ^ a; uint b = a * 1664525u + 1013904223u; b ^= b >> 16; b *= 2246822519u; b ^= b >> 13; return vec4(float(a & 65535u), float(a >> 16), float(b & 65535u), float(b >> 16)) / 65535.; }
#endif
#ifdef PAGE
uniform sampler2D tPages, tStamp; uniform float uPageSeed, uPageMin;
#endif
#ifdef PIC
uniform sampler2D tPic, tPic2, tRect; uniform vec2 uCells; uniform vec3 uBackC;
#endif
#ifdef AO
in float vAO;
#endif
${LIGHT}
${MURK}
${GATE}
#ifdef CUSTOM
CUSTOM
#endif
#ifdef WITHHELD
uniform vec4 uVig, uVig2;
vec3 vigil(vec3 P, vec3 N){ vec2 g = (P.xy - uVig.xy) / uVig.zw * vec2(1., -1.); ivec2 c0 = ivec2(floor(g + .5)); float s = 0.; for (int k = 0; k < 9; k++) { ivec2 c = c0 + ivec2(k % 3 - 1, k / 3 - 1); if (c.x < 0 || c.y < 0 || c.x >= int(uVig2.x) || c.y >= int(uVig2.y) || c.x == 18 || c.x == 19) continue; vec3 L = vec3(uVig.x + float(c.x) * uVig.z, uVig.y - float(c.y) * uVig.w + uVig2.w + .06, P.z + uVig2.z) - P; float d2 = dot(L, L), b = smoothstep(-.35, .15, P.y - (uVig.y - float(c.y) * uVig.w)); s += max(dot(N, L) * inversesqrt(d2), 0.) / (d2 + .08) * mix(.12, 1., b); } return vec3(.98, 1., 1.03) * s * .62; }
#endif
float hash(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float noise(vec2 p){ vec2 i = floor(p), f = p - i; f = f * f * (3. - 2. * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + 1.), f.x), f.y); }
vec3 env(vec3 p, vec3 r, float rough){
#ifdef REPEAT
  p -= vOff.xyz; p.xy *= vOff.w; r.xy *= vOff.w;
#endif
  vec3 ir = 1. / (abs(r) + 1e-5) * sign(r + 1e-6); vec3 a = (uRoomHi - p) * ir, b = (uRoomLo - p) * ir; vec3 m = max(a, b); float t = max(min(min(m.x, m.y), m.z), 0.); vec3 d = p + r * t - uProbe; vec3 q = textureLod(uEnv, d, clamp(sqrt(rough) * uEnvLod, 0., uEnvLod)).rgb;
#ifdef GROUPS
  q *= mix(.05 + .6 * smoothstep(.1, .9, r.x), 1., uMixK.y);          // the picture was taken with all the lamps on
#endif
  return q; }
float ggx(float nh, float r){ float a = r * r, a2 = a * a, d = nh * nh * (a2 - 1.) + 1.; return a2 / (3.1416 * d * d); }
vec2 brdf(float r, float nv){ vec4 c0 = vec4(-1., -.0275, -.572, .022), c1 = vec4(1., .0425, 1.04, -.04), t = r * c0 + c1; float a = min(t.x * t.x, exp2(-9.28 * nv)) * t.x + t.y; return vec2(-1.04, 1.04) * a + t.zw; }
vec3 done(vec3 c){ return uFlat > .5 ? min(c, vec3(60.)) : c / (1. + max(c.r, max(c.g, c.b))); }
#ifdef NIGHT
// out of the window: the lawn beyond it, from a picture taken close by and moved to suit where you stand (build/outside.py)
uniform sampler2D tOut;
vec3 outside(vec3 w, vec3 r, vec3 n){ bool south = n.y > 0.; float k = south ? (w.x < -36. ? 0. : w.x < 0. ? 1. : 2.) : (w.x < 13. ? 3. : 4.); vec4 C = south ? vec4(k < .5 ? -47. : k < 1.5 ? -26.5 : 19., -14., 1.7, -4.15) : w.x < 13. ? vec4(4.2, 13.7, 1.7, -.15) : vec4(19., 15., 1.7, -1.25);
  float t = south ? 85. : 45.; if (r.z < -1e-3) t = min(t, (C.w - w.z) / r.z); vec3 X = w + r * max(t, 0.) - C.xyz; float s = south ? -1. : 1.; vec2 u = vec2(atan(X.x * s, X.y * s) / 2.61799 + .5, (.301069 - atan(X.z, length(X.xy))) / .981748), v = vec2(clamp(u.x, .002, .998), (k + clamp(u.y, .006, .994)) * .2);
  vec3 c = texture(tOut, v).rgb; c = mix(c, textureLod(tOut, vec2(v.x, (k + .06) * .2), 5.).rgb, smoothstep(.05, -.10, u.y)); return pow(c, vec3(2.6)) * 4. * smoothstep(.99, .84, u.y); }
#endif
void main(){
  if (vW.z < uClip || shutout(vW)) discard;
  float black = uVoid;
#if defined(INST) || defined(HEAP)
  black = max(black, vBlack);
#endif
  if (black > .5) { outC = vec4(0., 0., 0., 1.); return; }
  vec3 Ng = normalize(vN); vec3 V = uEye - vW; float dist = length(V); V /= dist; bool back = !gl_FrontFacing; if (back) Ng = -Ng; vec3 N = Ng, alb = uTint * vTint.rgb; float rough = uRough;
#ifdef TEX
  vec2 uv, dx, dy; vec3 T, B;
#ifdef OWNUV
  uv = vUV / uTile; dx = dFdx(uv); dy = dFdy(uv); { vec3 p1 = dFdx(vW), p2 = dFdy(vW); vec3 a = cross(p2, Ng), b = cross(Ng, p1); T = a * dx.x + b * dy.x; B = a * dx.y + b * dy.y; float s = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-20)); T *= s; B *= s; }
#else
  { vec3 o = vO, an = abs(vON), gx = dFdx(o), gy = dFdy(o), t, b; if (an.z >= an.x * .98 && an.z >= an.y * .98) { uv = o.xy; dx = gx.xy; dy = gy.xy; t = vec3(1, 0, 0); b = vec3(0, 1, 0); } else if (an.x > an.y) { uv = o.yz; dx = gx.yz; dy = gy.yz; t = vec3(0, 1, 0); b = vec3(0, 0, 1); } else { uv = o.xz; dx = gx.xz; dy = gy.xz; t = vec3(1, 0, 0); b = vec3(0, 0, 1); }
#ifdef GRAINX
    uv = uv.yx; dx = dx.yx; dy = dy.yx; { vec3 q = t; t = b; b = q; }
#endif
    uv /= uTile; dx /= uTile; dy /= uTile;
#ifdef INST
    uv += vTint.a * vec2(7.3, 3.1); vec3 X = dFdx(vW), Y = dFdy(vW); vec3 gX = gx, gY = gy; // object axes in the world, from how both change across the screen
    { vec3 c1 = cross(gY, vON), c2 = cross(vON, gX); float det = dot(gX, c1); float id = abs(det) > 1e-20 ? 1. / det : 0.; T = (X * dot(t, c1) + Y * dot(t, c2)) * id; B = (X * dot(b, c1) + Y * dot(b, c2)) * id; T = dot(T, T) > 1e-12 ? normalize(T) : vec3(0.); B = dot(B, B) > 1e-12 ? normalize(B) : vec3(0.); }
#else
    T = t; B = b;
#endif
  }
#endif
  vec3 ta = textureGrad(tA, uv, dx, dy).rgb; vec3 tn = textureGrad(tN, uv, dx, dy).rgb;
#ifdef BREAKUP
  { float far = textureGrad(tA, uv * .173 + .37, dx * .173, dy * .173).g; ta *= mix(1., clamp(far / max(textureLod(tA, uv, 9.).g, .05), .6, 1.5), .45); }
#endif
  alb *= ta * ta * mix(vec3(1.), ta, .2); rough = clamp(rough * tn.b * 1.15 + rough * .12, .03, 1.); vec2 b2 = (tn.rg * 2. - 1.) * uNrm; N = normalize(Ng + T * b2.x + B * b2.y);
#endif
#ifdef SKIN_CALL
  SKIN_CALL
#endif
#ifdef ATLAS
  { vec3 ta = texture(tA, vUV, -.4).rgb; alb *= ta * ta * mix(vec3(1.), ta, .2); }
#endif
#ifdef PIC
  { vec2 q = clamp(vUV, vec2(PIC == 1 ? .0002 : .003, .003), vec2(PIC == 1 ? .9998 : .997, .997)), dx = dFdx(vUV), dy = dFdy(vUV); q.y = 1. - q.y; dx.y = -dx.y; dy.y = -dy.y; vec3 c;
#if PIC == 1
    c = textureGrad(tPic, q, dx, dy).rgb;
#elif PIC == 2
    uint h = vI * 2654435761u; h ^= h >> 15; h *= 2246822519u; h ^= h >> 13; float k = float(h % uint(uCells.x * uCells.y)); vec2 o = vec2(mod(k, uCells.x), floor(k / uCells.x)); c = back ? uBackC : textureGrad(tPic, (o + q) / uCells, dx / uCells, dy / uCells).rgb * sqrt(vTint.rgb);
#else
    int id = int(sqrt(vTint.r) * 255. + .5) + 256 * int(sqrt(vTint.g) * 255. + .5); vec4 rc = texelFetch(tRect, ivec2(id, 0), 0); bool two = rc.x > 1.5; if (two) rc.x -= 2.; vec2 t = rc.xy + q * rc.zw; dx *= rc.zw; dy *= rc.zw; c = two ? textureGrad(tPic2, t, dx, dy).rgb : textureGrad(tPic, t, dx, dy).rgb;
#endif
    alb = c * c * mix(vec3(1.), c, .2) * uTint; }
#endif
#ifdef FIELD
  { // one sheet to a cell, one cell to a file number; the ones on top hide the ones beneath
    vec2 p = vW.xy, px = dFdx(vW.xy), py = dFdy(vW.xy); float foot = max(length(px), length(py)); vec2 g = (p - uField.xy) / vec2(.2, .26); ivec2 c0 = ivec2(floor(g)); float top = -1.; vec2 q = vec2(0.); float ca = 1., sa = 0.; uint id = 0u; vec4 H = vec4(0.); vec2 O = vec2(0.); float cover = 0.;
    for (int k = 0; k < 9; k++) { ivec2 c = c0 + ivec2(k % 3 - 1, k / 3 - 1); if (c.x < 0 || c.y < 0 || c.x >= 1884) continue; uint ix = uint(c.y) * 1884u + uint(c.x); if (ix >= uint(uField.z)) continue; vec4 h = cell4(ix); if (fract(h.w * 17.3) < .20 && length(uField.xy + (vec2(c) + .5 + (h.yz - .5) * .75) * vec2(.2, .26) - uEye.xy) < 13.5) continue; float a = (h.x - .5) * 6.28, cs = cos(a), sn = sin(a); vec2 o = uField.xy + (vec2(c) + .5 + (h.yz - .5) * .75) * vec2(.2, .26), d = p - o, l = vec2(d.x * cs + d.y * sn, -d.x * sn + d.y * cs) / vec2(.2159, .2794); if (abs(l.x) < .5 && abs(l.y) < .5 && h.w > top) { top = h.w; q = l; ca = cs; sa = sn; id = ix; H = h; O = o; cover = 1.; } }
    float shade = 1.; if (cover > .5 && foot < .012) for (int k = 0; k < 9; k++) { ivec2 c = c0 + ivec2(k % 3 - 1, k / 3 - 1); if (c.x < 0 || c.y < 0 || c.x >= 1884) continue; uint ix = uint(c.y) * 1884u + uint(c.x); if (ix >= uint(uField.z)) continue; vec4 h = cell4(ix); if (h.w <= top) continue; float a = (h.x - .5) * 6.28, cs = cos(a), sn = sin(a); vec2 d = p - (uField.xy + (vec2(c) + .5 + (h.yz - .5) * .75) * vec2(.2, .26)), l = abs(vec2(d.x * cs + d.y * sn, -d.x * sn + d.y * cs)) - vec2(.2159, .2794) * .5; float e = length(max(l, 0.)); shade = min(shade, .42 + .58 * smoothstep(0., .022, e)); }
    if (cover < .5) { alb = vec3(.052, .056, .036); rough = 1.; } else {
      uint h = id * 2654435761u + 77u; h ^= h >> 15; h *= 2246822519u; h ^= h >> 13; h *= 3266489917u; h ^= h >> 16; uint L = layout_(h); vec2 uv = vec2(q.x + .5, .5 - q.y); vec2 dx = vec2(px.x * ca + px.y * sa, px.x * sa - px.y * ca) / vec2(.2159, .2794), dy = vec2(py.x * ca + py.y * sa, py.x * sa - py.y * ca) / vec2(.2159, .2794); vec2 k = vec2(.125, 662. / 4096.), o = vec2(float(L % 8u) * .125, (float(L / 8u) * 682. + 10.) / 4096.); bool face = (h & 1023u) > 150u; float t = face ? textureGrad(tPages, o + clamp(uv, .004, .996) * k, dx * k, dy * k).r : .88;
#ifndef WITHHELD
      if (face) t = own(id, uv, dx, dy, t);
#endif
#ifdef WITHHELD
      { vec2 e = abs(uv - .5) - vec2(.46, .468); t = max(e.x, e.y) < 0. ? .05 : .86; face = true; }
#else
      bool gone = texture(uVeil, (O - uVeilR.xy) * uVeilR.zw).r > .02 + .96 * fract(H.y * 91.3); if (gone) { vec2 e = abs(uv - .5) - vec2(.46, .468); t = max(e.x, e.y) < 0. ? .05 : .80; face = true; } else if (fract(H.w * 653.7) < .029) t = .045;
#endif
      if (face && foot < .004) { uint num = (id * 1571u + 90210u) % 2731783u + 1u; vec2 s = (uv - vec2(.735, .952)) / vec2(.0165, .0185); if (s.y > 0. && s.y < 1. && s.x > 0. && s.x < 12.) { int c = int(s.x), g2 = c < 4 ? 10 + c : 0; if (c >= 4) { uint v = num; for (int i = 11; i > c; i--) v /= 10u; g2 = int(v % 10u); } t = min(t, textureGrad(tStamp, vec2((float(g2) + fract(s.x)) / 14., s.y), dx / vec2(.0165 * 14., .0185), dy / vec2(.0165 * 14., .0185)).r); } }
      float av = smoothstep(.10, .5, foot);
#ifdef WITHHELD
      { float gz = 1. - clamp(dot(Ng, V), 0., 1.); gz *= gz; gz *= gz * gz; t = mix(t * t, mix(.11, .46, gz), av); }
#else
      t = mix(t * t, gone ? .10 : .72, gone ? smoothstep(.02, .2, foot) : av);
#endif
      alb = vec3(.93, .92, .885) * t * shade; vec2 tl = (H.yz - .5) * .55 + q * (H.x - .5) * .9; tl *= mix(1., .35, av); N = normalize(Ng + vec3(tl.x * ca - tl.y * sa, tl.x * sa + tl.y * ca, 0.)); rough = .85; }
  }
#endif
#ifdef PAGE
  { uint h = vI * 2654435761u + uint(uPageSeed); h ^= h >> 15; h *= 2246822519u; h ^= h >> 13; h *= 3266489917u; h ^= h >> 16; uint id = h % 2731783u + 1u;
#ifdef NEARSHEET
    id = (vI * 1571u + 90210u) % 2731783u + 1u;
#endif
#ifdef NEARSHEET
    float bk = vBk;
#else
    float bk = 1.;
#endif
    vec2 p = vUV; vec2 px = dFdx(vUV), py = dFdy(vUV); uint L = layout_(h); float t = 1.;
#ifdef WITHHELD
    back = false;
#else
    if (bk < -.5) back = false;
#endif
    if (!back) { vec2 k = vec2(.125, 662. / 4096.), o = vec2(float(L % 8u) * .125, (float(L / 8u) * 682. + 10.) / 4096.); vec2 q = clamp(p, .004, .996); t = textureGrad(tPages, o + q * k, px * k, py * k).r;
#ifndef WITHHELD
      t = own(uPageKey + vI, p, px, py, t);
#endif
      vec2 s = (p - vec2(.735, .952)) / vec2(.0165, .0185); float w = max(length(px), length(py)) / .0165; if (w < 1.2 && s.y > 0. && s.y < 1. && s.x > 0. && s.x < 12.) { int c = int(s.x); int g = c < 4 ? 10 + c : 0; if (c >= 4) { uint v = id; for (int i = 11; i > c; i--) v /= 10u; g = int(v % 10u); } t = min(t, textureGrad(tStamp, vec2((float(g) + fract(s.x)) / 14., s.y), px / vec2(.0165 * 14., .0185), py / vec2(.0165 * 14., .0185)).r); } t = t * t * (.97 + .03 * t);
#ifdef WITHHELD
      { vec2 e = abs(p - .5) - vec2(.46, .468); t = max(e.x, e.y) < 0. ? .004 : .74; }
#else
      if (bk < -.5) { vec2 e = abs(p - .5) - vec2(.46, .468); t = max(e.x, e.y) < 0. ? .004 : .70; } else if (bk < .029) t = .003;
#endif
 }
    else t = .86; alb *= t; rough = mix(.45, .9, t); }
#endif
  float nv = min(abs(dot(N, V)) + 1e-3, 1.);
#ifdef ROD
  { float e = 1. - nv; alb = alb * (1. - .86 * smoothstep(.30, .92, e)) + vec3(.030, .062, .046) * smoothstep(.45, .95, e); }          // a bar of glass darkens and greens toward its outline
#endif
  // light that was worked out beforehand
  vec3 E, D; 
#if defined(LM)
  { vec3 e = texture(tE, vL).rgb; if (uLg > 3.5) { float dr = e.r * 2. - 1.004, db = e.b * 2. - 1.004, s = dr + db, a = (sqrt(max(0., s * s - 3. * (dr * dr + db * db - 1.))) - s) / 3.; vec3 c = max(vec3(a + dr, a, a + db), 0.); c *= c; e.g *= e.g; E = c * (e.g * e.g / max(dot(c, vec3(.2126, .7152, .0722)), 1e-4)) * uLs; } else E = pow(e, vec3(uLg)) * uLs; D = texture(tD, vL).rgb * 2. - 1.; }
#else
  E = vE; D = vD;
#endif
#ifdef GROUPS
  E = uMixA * E.r + uMixB * E.g;          // two sets of lamps, mixed here
#endif
#ifdef REPEAT
  D.xy *= vOff.w;
#endif
  float r = length(D); vec3 L = r > 1e-3 ? D / r : Ng;
#if defined(INST)
  E *= shape(dot(N, L), r * 1.3) * 1.0;
#ifdef AO
  float ao = vAO; E *= mix(ao, 1., .25 * ao);
#endif
#else
  E *= clamp(shape(dot(N, L), r) / max(shape(dot(Ng, L), r), .12), 0., 2.6);
#endif
  E *= uGain;
  if (uHost.w > .0005) E *= 1. - uHost.w * (1. - smoothstep(uHostAt.z, uHostAt.w, length(vW.xy - uHostAt.xy)));
#ifdef WITHHELD
  E += vigil(vW, N);
#endif
  float lum = dot(E, vec3(.3, .6, .1));
  if (uFlash.w > .001) { vec3 l = uFlash.xyz - vW; float d2 = dot(l, l); l *= inversesqrt(d2); E += uFlashC * uFlash.w * (max(dot(N, l), 0.) * .8 + .2) / (d2 + .4); }
  if (uTorch.w > .001) { vec3 l = uTorch.xyz - vW; float d2 = dot(l, l); l *= inversesqrt(d2); float c = dot(-l, uTorchD); E += vec3(1., .93, .8) * uTorch.w * max(dot(N, l), 0.) * smoothstep(.80, .97, c) * (.35 + .65 * smoothstep(.93, .99, c)) / (d2 + .3); }
#if defined(HEAP) || defined(FADE)
  { float g = dot(alb, vec3(.2126, .7152, .0722)); alb = max(mix(vec3(g) * vec3(1.03, 1., .95), alb, .50), 0.); }          // years of use, and the rain
#endif
  vec3 F0 = mix(vec3(.04), alb, uMetal), diff = alb * (1. - uMetal); float mk = .42; if (uMetal > .5) { vec3 m = reflect(-V, N); float b = .5 + .5 * dot(m, L), p = 1. - smoothstep(.34, .62, rough); mk = mix(mk, .08 + 1.22 * b * b * b, p * smoothstep(.08, .45, r)) * mix(1., .42 + 1.05 * smoothstep(.04, .85, abs(m.z)), p); }          // polished, it shows what is above and below it brighter than what is level with it
  vec3 col = diff * E + alb * uMetal * E * mk;
#ifdef WARE
  { vec3 c = env(vW, reflect(-V, N), .02); float e = 1. - nv, F = .04 + .96 * e * e * e * e * e, g = e * e; vec3 H = normalize(V + L); vec3 k = c * F + E * (.012 + .13 * g) + E * r * min(ggx(max(dot(N, H), 0.), .17), 34.) * .055; outC = vec4(done(k), .035 + .42 * g * e); return; }
#endif
#ifdef CRYSTAL
  { vec3 r1 = refract(-V, N, .66), r2 = refract(-V, normalize(N + .35 * r1), .72); vec3 a = env(vW, r1, .02), b = env(vW, r2, .02), c = env(vW, reflect(-V, N), .02); float F = .06 + .94 * pow(1. - nv, 4.); outC = vec4(done(mix(vec3(a.r, mix(a.g, b.g, .5), b.b) * .8, c, F) + E * .12), 1.); return; }
#endif
  // shine
  float cav = clamp(lum / max(uProbeL, .004), 0., 1.6); cav = min(1., .25 + .75 * sqrt(cav)); vec3 R = reflect(-V, N); float hz = clamp(1. + dot(R, Ng), 0., 1.); hz *= hz; vec2 ab = brdf(rough, nv); vec3 spec = env(vW, R, rough) * (F0 * ab.x + ab.y) * cav * hz;
  { vec3 H = normalize(V + L); float nl = max(dot(N, L), 0.); float s = ggx(max(dot(N, H), 0.), max(rough, .16)); spec += E * r * r * nl * min(s, 40.) * (F0 + (1. - F0) * pow(clamp(1. - dot(V, H), 0., 1.), 5.)) * .25; }
  col += spec;
#ifdef COAT
  { vec3 Nc = normalize(mix(Ng, N, .25)); float nc = min(abs(dot(Ng, V)) + 1e-3, 1.); float cr = uCoat > .9 ? .06 : .14; float F = (.04 + .96 * pow(1. - nc, 5.)) * uCoat; vec3 Rc = reflect(-V, Nc); vec3 e = env(vW, Rc, cr);
#ifdef MIRRORF
    if (uMirrorOn > .5 && abs(vW.z - uMirrorZ) < .03) { vec4 mq = uMirrorM * vec4(vW, 1.); vec2 suv = mq.xy / mq.w * .5 + .5; vec2 off = (Nc.xy - Ng.xy) * .06; float bl = 1. + 2.5 * rough; vec4 m = vec4(0.); for (int i = 0; i < 6; i++) { float a = float(i) * 2.4 + hash(gl_FragCoord.xy) * 6.28, q = sqrt((float(i) + .5) / 6.) * bl * .0035 * (1. + 6. / (dist + 1.)); m += textureLod(uMirror, vec2(suv.x, suv.y) + off + vec2(cos(a), sin(a)) * q, 0.); } m /= 6.; e = m.rgb / max(1. - max(m.r, max(m.g, m.b)), .02); F = (.055 + .945 * pow(1. - nc, 4.2)) * uCoat; }
#endif
    col = col * (1. - F) + e * F * mix(cav, 1., .35); }
#endif
#ifdef SHEEN
  col += E * uSheen * pow(1. - nv, 3.5) * mix(vec3(dot(alb, vec3(.33))), alb, .7) * 1.6;
#endif
  
#ifdef NIGHT
  col += outside(vW, -V, Ng) * .92;
#else
  col += uEmit;
#endif
#ifdef CUSTOM_CALL
  CUSTOM_CALL
#endif
  // the air in the room
  if (uAir.w > 0.) col = mix(col, uAir.rgb, murk(vW, uEye, uAir, uAirK) * uHaze);
  outC = vec4(done(max(col, 0.)), 1.);
}`;

const dummy = (r, g, b, a = 255) => { const t = new THREE.DataTexture(new Uint8Array([r, g, b, a]), 1, 1); t.needsUpdate = true; return t; };
export const BLACKCUBE = (() => { const t = new THREE.WebGLCubeRenderTarget(4, { type: THREE.HalfFloatType }); return t.texture; })();

export function surface(m, mode, tex, o = {}) {
  const d = { [mode]: '' }; const g = m.gild; if (m.tex && tex) d.TEX = ''; if (o.uv) d.OWNUV = ''; if (m.coat) d.COAT = ''; if (m.sheen) d.SHEEN = ''; if (m.floor && !o.phone) d.MIRRORF = ''; if (m.floor || m.breakup) d.BREAKUP = ''; if (o.ao) d.AO = ''; if (m.crystal) d.CRYSTAL = ''; if (m.ware) d.WARE = ''; if (o.repeat) d.REPEAT = `(${o.repeat})`; if (o.col) d.VCOL = ''; if (o.groups) d.GROUPS = ''; if (m.atlas) { delete d.TEX; d.ATLAS = ''; } if (o.defines) Object.assign(d, o.defines);
  const u = { ...U, uQ: { value: new THREE.Vector4() }, uHaze: { value: /obelisk|beacon/.test(o.name || '') ? .1 : 1 }, uTint: { value: new THREE.Vector3(...(m.tint || [1, 1, 1])) }, uEmit: { value: new THREE.Vector3(...(m.emit || [0, 0, 0])) }, uTile: { value: m.tile || 1 }, uRough: { value: m.rough ?? 1 }, uMetal: { value: m.metal || 0 }, uNrm: { value: m.nrm ?? 1 }, uCoat: { value: m.coat || 0 }, uSheen: { value: m.sheen || 0 }, uTrans: { value: m.trans || 0 }, uGain: o.gain || { value: 1 }, uVoid: { value: m.void ? 1 : 0 }, uEnv: { value: BLACKCUBE }, uEnvLod: { value: 6 }, uProbeL: { value: .3 }, uRoomLo: { value: new THREE.Vector3(-1e3, -1e3, -1e3) }, uRoomHi: { value: new THREE.Vector3(1e3, 1e3, 1e3) }, uProbe: { value: new THREE.Vector3() }, tA: { value: tex?.a || null }, tN: { value: tex?.n || null }, uLs: { value: 1 }, uLg: { value: 2.6 }, tE: { value: null }, tD: { value: null }, tX: { value: null }, tL: { value: null } };
  const mat = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: u, defines: d, vertexShader: VERT, fragmentShader: FRAG, side: m.trans || m.two ? THREE.DoubleSide : THREE.FrontSide, name: `${o.name || ''}/${mode}` }); if (m.ware) { mat.transparent = true; mat.depthWrite = false; mat.premultipliedAlpha = true; } return mat;
}
