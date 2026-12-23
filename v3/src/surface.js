// Every lit surface: light comes from the bake (sheet, vertex or prop), shine from the room's own reflection.
import * as THREE from 'three';

export const U = {                          // shared by every surface
  uTime: { value: 0 }, uAir: { value: new THREE.Vector4(0, 0, 0, 0) }, uAirK: { value: new THREE.Vector4(.12, 0, 0, 0) }, uFlat: { value: 0 }, uMirror: { value: null }, uMirrorOn: { value: 0 }, uMirrorM: { value: new THREE.Matrix4() }, uMirrorZ: { value: 0 }, uRes: { value: new THREE.Vector2(1, 1) }, uEye: { value: new THREE.Vector3() }, uClip: { value: -1e6 }, uFlash: { value: new THREE.Vector4(0, 0, 0, 0) }, uFlashC: { value: new THREE.Vector3(1, 1, 1) }, uTorch: { value: new THREE.Vector4(0, 0, 0, 0) }, uTorchD: { value: new THREE.Vector3(0, 1, 0) },
};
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
#if defined(LM)
in vec2 luv; out vec2 vL;
#elif defined(VTX)
in vec4 lite; in vec3 ldir; out vec3 vE, vD; uniform float uLs;
#else
in uint iid; uniform sampler2D tX, tL; uniform float uLs; out vec3 vE, vD; flat out float vBlack; flat out uint vI;
#ifdef AO
in float ao; out float vAO;
#endif
#endif
${OCT}
#if !defined(LM)
vec3 unrgbm(vec4 c, float s){ return c.rgb * c.rgb * (c.a * c.a * s); }
#endif
#ifdef DEFORM
uniform float uTime; DEFORM
#endif
void main(){
#ifdef INST
  vI = iid;
#endif
  vec3 p = uQ.xyz + position * uQ.w, n = unoct(normal); vO = p; vON = n; vTint = vec4(1., 1., 1., 0.);
#if defined(INST)
  int i = int(iid) * 4; ivec2 q = ivec2(i & 1023, i >> 10); vec4 a = texelFetch(tX, q, 0), b = texelFetch(tX, q + ivec2(1, 0), 0), c = texelFetch(tX, q + ivec2(2, 0), 0); int j = int(iid) * 4; ivec2 r = ivec2(j & 1023, j >> 10); vec4 e = texelFetch(tL, r, 0), d = texelFetch(tL, r + ivec2(1, 0), 0); vTint = texelFetch(tL, r + ivec2(2, 0), 0); vec4 k = texelFetch(tL, r + ivec2(3, 0), 0); vBlack = k.g; vTint.rgb *= vTint.rgb;
#ifdef DEFORM_CALL
  DEFORM_CALL
#endif
  vec3 s = vec3(length(vec3(a.x, b.x, c.x)), length(vec3(a.y, b.y, c.y)), length(vec3(a.z, b.z, c.z))); vO = p * s; vec4 P = vec4(p, 1.); p = vec3(dot(a, P), dot(b, P), dot(c, P)); vec3 m = n / (s * s); n = normalize(vec3(dot(a.xyz, m), dot(b.xyz, m), dot(c.xyz, m))); vE = unrgbm(e, uLs); vD = d.xyz * 2. - 1.;
#ifdef AO
  vAO = ao;
#endif
#elif defined(VTX)
  vE = unrgbm(lite, uLs); vD = ldir;
#else
  vL = luv;
#endif
#ifdef OWNUV
  vUV = uv;
#endif
  vW = p; vN = n; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.);
}`;
const FRAG = /* glsl */`
precision highp float; precision highp int; precision highp sampler2D; precision highp samplerCube;
in vec3 vW, vN, vO, vON; in vec4 vTint; out vec4 outC;
uniform vec3 uEye, uTint, uEmit; uniform float uTile, uRough, uMetal, uNrm, uCoat, uSheen, uTime, uClip, uFlat, uProbeL, uTrans, uGain; uniform vec4 uAir, uAirK, uFlash, uTorch; uniform vec3 uTorchD, uFlashC, uRoomLo, uRoomHi, uProbe; uniform samplerCube uEnv; uniform float uEnvLod; uniform sampler2D uMirror; uniform float uMirrorOn, uMirrorZ; uniform vec2 uRes; uniform mat4 uMirrorM; uniform float uVoid;
#ifdef TEX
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
#ifdef INST
flat in float vBlack; flat in uint vI;
#endif
#ifdef PAGE
uniform sampler2D tPages, tStamp; uniform float uPageSeed, uPageMin;
#endif
#ifdef AO
in float vAO;
#endif
${LIGHT}
#ifdef CUSTOM
CUSTOM
#endif
float hash(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float noise(vec2 p){ vec2 i = floor(p), f = p - i; f = f * f * (3. - 2. * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + 1.), f.x), f.y); }
vec3 env(vec3 p, vec3 r, float rough){ vec3 ir = 1. / (abs(r) + 1e-5) * sign(r + 1e-6); vec3 a = (uRoomHi - p) * ir, b = (uRoomLo - p) * ir; vec3 m = max(a, b); float t = max(min(min(m.x, m.y), m.z), 0.); vec3 d = p + r * t - uProbe; return textureLod(uEnv, d, clamp(sqrt(rough) * uEnvLod, 0., uEnvLod)).rgb; }
float ggx(float nh, float r){ float a = r * r, a2 = a * a, d = nh * nh * (a2 - 1.) + 1.; return a2 / (3.1416 * d * d); }
vec2 brdf(float r, float nv){ vec4 c0 = vec4(-1., -.0275, -.572, .022), c1 = vec4(1., .0425, 1.04, -.04), t = r * c0 + c1; float a = min(t.x * t.x, exp2(-9.28 * nv)) * t.x + t.y; return vec2(-1.04, 1.04) * a + t.zw; }
vec3 done(vec3 c){ return uFlat > .5 ? min(c, vec3(60.)) : c / (1. + max(c.r, max(c.g, c.b))); }
void main(){
  if (vW.z < uClip) discard;
  float black = uVoid;
#ifdef INST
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
#ifdef PAGE
  { uint h = vI * 2654435761u + uint(uPageSeed); h ^= h >> 15; h *= 2246822519u; h ^= h >> 13; h *= 3266489917u; h ^= h >> 16; uint id = h % 2731783u + 1u; vec2 p = vUV; vec2 px = dFdx(vUV), py = dFdy(vUV); uint L = (h >> 7) % 48u; float t = 1.;
    if (!back) { vec2 k = vec2(.125, 662. / 4096.), o = vec2(float(L % 8u) * .125, (float(L / 8u) * 682. + 10.) / 4096.); vec2 q = clamp(p, .004, .996); t = textureGrad(tPages, o + q * k, px * k, py * k).r; vec2 s = (p - vec2(.735, .952)) / vec2(.0165, .0185); float w = max(length(px), length(py)) / .0165; if (w < 1.2 && s.y > 0. && s.y < 1. && s.x > 0. && s.x < 12.) { int c = int(s.x); int g = c < 4 ? 10 + c : 0; if (c >= 4) { uint v = id; for (int i = 11; i > c; i--) v /= 10u; g = int(v % 10u); } t = min(t, textureGrad(tStamp, vec2((float(g) + fract(s.x)) / 14., s.y), px / vec2(.0165 * 14., .0185), py / vec2(.0165 * 14., .0185)).r); } t = t * t * (.97 + .03 * t); }
    else t = .86; alb *= t; rough = mix(.45, .9, t); }
#endif
  float nv = min(abs(dot(N, V)) + 1e-3, 1.);
  // light that was worked out beforehand
  vec3 E, D; 
#if defined(LM)
  { vec3 e = texture(tE, vL).rgb; E = pow(e, vec3(uLg)) * uLs; D = texture(tD, vL).rgb * 2. - 1.; }
#else
  E = vE; D = vD;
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
  E *= uGain; float lum = dot(E, vec3(.3, .6, .1));
  if (uFlash.w > .001) { vec3 l = uFlash.xyz - vW; float d2 = dot(l, l); l *= inversesqrt(d2); E += uFlashC * uFlash.w * (max(dot(N, l), 0.) * .8 + .2) / (d2 + .4); }
  if (uTorch.w > .001) { vec3 l = uTorch.xyz - vW; float d2 = dot(l, l); l *= inversesqrt(d2); float c = dot(-l, uTorchD); E += vec3(1., .93, .8) * uTorch.w * max(dot(N, l), 0.) * smoothstep(.80, .97, c) * (.35 + .65 * smoothstep(.93, .99, c)) / (d2 + .3); }
  vec3 F0 = mix(vec3(.04), alb, uMetal), diff = alb * (1. - uMetal); vec3 col = diff * E;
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
  
  col += uEmit;
#ifdef CUSTOM_CALL
  CUSTOM_CALL
#endif
  // the air in the room
  if (uAir.w > 0.) { float h = uAirK.y > 0. ? exp(-max(min(vW.z, uEye.z) - uAirK.z, 0.) * uAirK.y) : 1.; float f = 1. - exp(-dist * uAir.w * h); col = mix(col, uAir.rgb, f); }
  outC = vec4(done(max(col, 0.)), 1.);
}`;

const dummy = (r, g, b, a = 255) => { const t = new THREE.DataTexture(new Uint8Array([r, g, b, a]), 1, 1); t.needsUpdate = true; return t; };
export const BLACKCUBE = (() => { const t = new THREE.WebGLCubeRenderTarget(4, { type: THREE.HalfFloatType }); return t.texture; })();

export function surface(m, mode, tex, o = {}) {
  const d = { [mode]: '' }; const g = m.gild; if (m.tex && tex) d.TEX = ''; if (o.uv) d.OWNUV = ''; if (m.coat) d.COAT = ''; if (m.sheen) d.SHEEN = ''; if (m.floor && !o.phone) d.MIRRORF = ''; if (m.floor || m.breakup) d.BREAKUP = ''; if (o.ao) d.AO = ''; if (m.crystal) d.CRYSTAL = ''; if (o.defines) Object.assign(d, o.defines);
  const u = { ...U, uQ: { value: new THREE.Vector4() }, uTint: { value: new THREE.Vector3(...(m.tint || [1, 1, 1])) }, uEmit: { value: new THREE.Vector3(...(m.emit || [0, 0, 0])) }, uTile: { value: m.tile || 1 }, uRough: { value: m.rough ?? 1 }, uMetal: { value: m.metal || 0 }, uNrm: { value: m.nrm ?? 1 }, uCoat: { value: m.coat || 0 }, uSheen: { value: m.sheen || 0 }, uTrans: { value: m.trans || 0 }, uGain: o.gain || { value: 1 }, uVoid: { value: m.void ? 1 : 0 }, uEnv: { value: BLACKCUBE }, uEnvLod: { value: 6 }, uProbeL: { value: .3 }, uRoomLo: { value: new THREE.Vector3(-1e3, -1e3, -1e3) }, uRoomHi: { value: new THREE.Vector3(1e3, 1e3, 1e3) }, uProbe: { value: new THREE.Vector3() }, tA: { value: tex?.a || null }, tN: { value: tex?.n || null }, uLs: { value: 1 }, uLg: { value: 2.6 }, tE: { value: null }, tD: { value: null }, tX: { value: null }, tL: { value: null } };
  const mat = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: u, defines: d, vertexShader: VERT, fragmentShader: FRAG, side: m.trans || m.two ? THREE.DoubleSide : THREE.FrontSide, name: `${o.name || ''}/${mode}` }); return mat;
}
