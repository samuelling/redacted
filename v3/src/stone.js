// The Monument at its true size, with one black sheet of letter paper on it for every file this piece holds back. Their addresses fall down it in light, one for each, in no order; where a picture's number would be there is a bar. A stage hangs on its north face and goes up it.
import * as THREE from 'three';
import { U, LIGHT, MURK, BLACKCUBE } from './surface.js';
import { scan, planes } from './zone.js';
const B = 16.80, T = 10.50, H = 152.4, TOP = 169.046, W = .2159, L = .2752, SL = (B - T) / 2 / H, half = z => z < H ? B / 2 - SL * z : T / 2 * (TOP - z) / (TOP - H);
const AX_ = [[0, 1], [1, 0], [0, -1], [-1, 0]], TX_ = [[-1, 0], [0, 1], [1, 0], [0, -1]];          // north, east, south, west: which way each face looks, and what is its right as you stand before it
// the numbers, set in sheets turned to the wall: a dot is a sheet
const DOT = { 0: '.#####. ####### ##...## ##...## ##...## ##...## ##...## ##...## ##...## ####### .#####.', 1: '..## .### #### ..## ..## ..## ..## ..## ..## ..## ..##', 2: '.#####. ####### ##...## .....## ....### ...###. ..###.. .###... ###.... ####### #######', 3: '.#####. ####### ##...## .....## ..####. ..####. .....## .....## ##...## ####### .#####.', 4: '....##. ...###. ..####. .##.##. ##..##. ##..##. ####### ####### ....##. ....##. ....##.', 5: '####### ####### ##..... ##..... ######. ####### .....## .....## ##...## ####### .#####.', 6: '.#####. ####### ##...## ##..... ######. ####### ##...## ##...## ##...## ####### .#####.', 7: '####### ####### .....## ....##. ....##. ...##.. ...##.. ..##... ..##... .##.... .##....', 8: '.#####. ####### ##...## ##...## .#####. .#####. ##...## ##...## ##...## ####### .#####.', 9: '.#####. ####### ##...## ##...## ##...## ####### .###### .....## ##...## ####### .#####.', ',': '.. .. .. .. .. .. .. .. .. ## ## .# #.' };
const DW = 64, DH = 16, UP = [15, 3, 1, 3, 3];          // a number stands this many rows above where its kind begins: the first well over your head
export const KIND = 'PNVSM';
// the falling addresses: a letter this wide and this high, a line this far above the next. One a second goes by on each side, by the clock on the wall, so that everybody who is here sees the same ones
const CW = .155, CH = .272, RP = .5588, LEN = 67, MIX = 16381, HOST = 'https://www.justice.gov/epstein/files/DataSet%20', TAIL = '/EFTA', END = '.pdf', GL = [...new Set(HOST + TAIL + END + '0123456789')].sort().join(''), SETS = [1, 3159, 3858, 5587, 8409, 8529, 9016, 9676, 39025, 1262782, 2212883, 2730265];
let LET = null, LIST = null;          // the letters and the list of numbers are the same wherever it stands
function glyphs() { const c = document.createElement('canvas'), w = 40, h = 70; c.width = w * GL.length; c.height = h; const x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, c.width, h); x.fillStyle = '#fff'; x.textAlign = 'center'; x.textBaseline = 'alphabetic'; x.font = '600 58px "SF Mono", ui-monospace, Menlo, Consolas, "DejaVu Sans Mono", "Liberation Mono", monospace'; const k = Math.min(1, (w - 3) / x.measureText('0').width); [...GL].forEach((g, i) => { x.save(); x.translate((i + .5) * w, 53); x.scale(k, 1); x.fillText(g, 0, 0); x.restore(); }); const t = new THREE.CanvasTexture(c); t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 8; return t; }
const FRAG = /* glsl */`
precision highp float; precision highp int; precision highp sampler2D; precision highp usampler2D; precision highp samplerCube;
in vec3 vW; flat in vec3 vN, vT; flat in float vF; out vec4 outC;
uniform vec4 uS; uniform float uLim[6]; uniform vec2 uRow0[5]; uniform sampler2D tRow, tDig, tStamp, tA, tN, tMir; uniform usampler2D tNum; uniform samplerCube uEnv; uniform mat4 uMirM; uniform float uMirF, uEnvLod, uTime, uFlat, uPick, uGround, uCalm; uniform vec3 uEye, uMoon, uMoonC, uAmbU, uAmbD, uWork, uFlood; uniform vec4 uAir, uAirK; uniform sampler2D tGl; uniform float uFall, uLine; uniform int uStr[48], uTail[5], uEnd[4], uDig; uniform float uSetP[12], uSetW[12], uSetN[12];
${LIGHT}
${MURK}
float h11(float n){ n = fract(n * .1031); n *= n + 33.33; n *= n + n; return fract(n); }
vec3 h31(float n){ vec3 p = fract(vec3(n) * vec3(.1031, .1030, .0973)); p += dot(p, p.yzx + 33.33); return fract((p.xxy + p.yzz) * p.zyx); }
vec3 done(vec3 c){ return uFlat > .5 ? min(c, vec3(60.)) : c / (1. + max(c.r, max(c.g, c.b))); }
float ggx(float nh, float r){ float a = r * r, a2 = a * a, d = nh * nh * (a2 - 1.) + 1.; return a2 / (3.1416 * d * d); }
// how much of a stretch w about x lies inside its sheets, whose edges are m wide
float run(float x, float m){ return floor(x) * (1. - 2. * m) + clamp(fract(x) - m, 0., 1. - 2. * m); }
float inside(float x, float w, float m){ return (run(x + w * .5, m) - run(x - w * .5, m)) / w; }
// what the lamps on the grass give this height: even, as on the real one, and brighter in fans at the foot
float flood(float u, float z){ float f = 0.; for (int i = 0; i < 4; i++) { float d = u - (float(i) - 1.5) * 4.6; f += exp(-d * d / (3. + z * z * .012)) * smoothstep(-.5, 3., z); } return uFlood.x + uFlood.y * exp(-z / 46.) + uFlood.z * f * exp(-z / 9.); }
// the light of the addresses that fall across this place: how much, and whether it is a bar
vec2 fall(float u, float z, vec2 dx, vec2 dy){
  float v = (z + uFall) / ${RP}, l = floor(v), y = (v - l) * ${RP} / ${CH}, x = u / ${CW} + ${(LEN / 2).toFixed(2)}, fr = (abs(dx.y) + abs(dy.y)) / ${RP}, fc = (abs(dx.x) + abs(dy.x)) / ${CW}; if (x < 0. || x >= ${LEN}.) return vec2(0.);
  uint n = uint(l * 4. + vF + .5), T = uint(uLim[5]), id = (n % T) * ${MIX}u % T; float i = float(id); int c = int(x), g = -1; float p = fract(x), bar = 0.;
  if (c < 48) g = uStr[c]; else { float set = 0., num = 0.; bool shut = i < uLim[2]; if (shut) { bool pic = i < uLim[1]; float j = pic ? i : i - uLim[1]; for (int k = 0; k < 12; k++) if (j >= (pic ? uSetP[k] : uSetW[k])) set = float(k + 2); set = max(set, 1.); } else { num = float(texelFetch(tNum, ivec2(int(i - uLim[2]) & 255, int(i - uLim[2]) >> 8), 0).r); for (int k = 0; k < 12; k++) if (num >= uSetN[k]) set = float(k + 1); }
    int k = c - 48, d = set > 9.5 ? 2 : 1, s = int(set); if (k < d) g = uDig + (d == 2 && k == 0 ? s / 10 : s % 10); else if (k < d + 5) g = uTail[k - d]; else if (k < d + 13) { if (shut) { bar = 1.; if (k == d + 5 && p < .12) bar = 0.; if (k == d + 12 && p > .88) bar = 0.; } else { uint m = uint(num); for (int e = 7; e > k - d - 5; e--) m /= 10u; g = uDig + int(m % 10u); } } else if (k < d + 17) g = uEnd[k - d - 13]; }
  float t = 0., w = smoothstep(.45, 1.1, fr); if (y < 1.) { if (bar > .5) t = smoothstep(.10, .10 + fr * 1.5 + .02, y) * smoothstep(.84, .84 - fr * 1.5 - .02, y); else if (g >= 0) { t = textureGrad(tGl, vec2((float(g) + p) / ${GL.length}., 1. - y), vec2(dx.x / ${CW} / ${GL.length}., -dx.y / ${CH}), vec2(dy.x / ${CW} / ${GL.length}., -dy.y / ${CH})).r; t = mix(t, .30, smoothstep(.7, 1.6, fc)); } } float lit = abs(float(n) - uLine) < .5 && y < 1. ? 2.4 : 1.; return vec2(mix(t, (bar > .5 ? .74 : g >= 0 ? .30 : 0.) * ${(CH / RP).toFixed(3)}, w) * lit, bar); }
vec3 room(vec3 P, vec3 R, float rough){ vec3 c = textureLod(uEnv, R, clamp(sqrt(rough) * uEnvLod, 0., uEnvLod)).rgb;
  if (uMirF > -.5 && abs(uMirF - vF) < .5) { float t = R.z < -.004 ? min((uGround - P.z) / R.z, 120.) : 120.; vec4 q = uMirM * vec4(P + R * max(t, 0.), 1.); vec2 s = q.xy / q.w * .5 + .5; float in_ = q.w > 0. ? smoothstep(0., .04, min(min(s.x, 1. - s.x), min(s.y, 1. - s.y))) : 0.; if (in_ > 0.) { vec3 m = vec3(0.); float b = .0006 + rough * .012; for (int i = 0; i < 4; i++) { float a = float(i) * 1.57 + .7; m += textureLod(tMir, s + vec2(cos(a), sin(a)) * b, 0.).rgb; } m *= .25; m /= max(1. - max(m.r, max(m.g, m.b)), .02); c = mix(c, m, in_); } }
  return c; }
void main(){
  float z = vW.z - uS.z, u = dot(vW.xy - uS.xy, vT.xy); vec3 V = uEye - vW; float dist = length(V); V /= dist; vec3 N = vN, X = vT, Y = cross(vN, vT); Y *= sign(Y.z); float w = z < ${H.toFixed(1)} ? ${(B / 2).toFixed(3)} - ${SL.toFixed(6)} * z : ${(T / 2).toFixed(3)} * (${TOP.toFixed(3)} - z) / ${(TOP - H).toFixed(3)};
  vec2 dx = vec2(dFdx(u), dFdx(z)), dy = vec2(dFdy(u), dFdy(z)); vec2 cell = vec2(${W}, ${L}); float foot = max(length(dx / cell), length(dy / cell)), far = smoothstep(.45, 1.7, foot);
  float r = floor(z / ${L}); vec2 R0 = r >= 0. && r < 560. ? texelFetch(tRow, ivec2(int(r), 0), 0).rg : vec2(0.); float n = R0.y, cx = u / ${W} + n * .5, c = floor(cx), id = R0.x + vF * n + c; bool on = n > .5 && c >= 0. && c < n && id < uLim[5];
  float E = flood(u, z), work = 0.; vec3 lw = uWork - vW; { float d2 = dot(lw, lw); lw *= inversesqrt(d2); work = 1.6 * max(dot(N, lw), 0.) / (d2 + .25); }
  vec3 Ec = vec3(1., .985, .95) * E + uMoonC * max(dot(N, uMoon), 0.) + mix(uAmbD, uAmbU, .5 + .5 * N.z) + vec3(1., .86, .66) * work, col;
  if (on) {
    int k = id < uLim[1] ? 0 : id < uLim[2] ? 1 : id < uLim[3] ? 2 : id < uLim[4] ? 3 : 4; vec3 q = h31(id + 1.); vec2 p = vec2(cx - c, z / ${L} - r); vec2 e2 = min(p, 1. - p) * cell; float e = min(e2.x, e2.y);
    // turned to the wall, it helps to write the number of its kind
    vec2 g = vec2(cx - n * .5 + ${DW / 2}., z / ${L} - uRow0[k].x); vec2 gs = mix(floor(g) + .5, g, smoothstep(.3, .9, foot)); float dig = 0.; if (g.x > 0. && g.x < ${DW}. && g.y > 0. && g.y < ${DH}.) dig = textureGrad(tDig, vec2(gs.x / ${DW}., (gs.y + float(k) * ${DH}.) / ${DH * 5}.), dx / cell / vec2(${DW}., ${DH * 5}.), dy / cell / vec2(${DW}., ${DH * 5}.)).r;
    // how it lies: no two quite flat
    float near = 1. - far; vec2 tilt = (q.xy - .5) * vec2(.030, .034) * mix(.35, 1., near); float bev = smoothstep(.0052, .0012, e) * smoothstep(.030, .010, foot); vec2 s = vec2(p.x < .5 ? -1. : 1., p.y < .5 ? -1. : 1.) * (e2.x < e2.y ? vec2(1., 0.) : vec2(0., 1.)); vec3 Nf = normalize(N + X * (tilt.x + s.x * bev * .42) + Y * (tilt.y + s.y * bev * .42)); float gap = 0.;
    // pictures and files without a word are black to the edge; the written ones are pages, black inside their margins, with their number
    vec2 m = k >= 3 ? vec2(.0150, .0116) : k == 1 ? vec2(.0052, .0040) : vec2(0.), fw = max(abs(dx) + abs(dy), vec2(1e-5)) / cell; float page = 0., wn = 0.;
    { vec2 a = vec2(cx, z / ${L}); page = 1. - inside(a.x, fw.x, m.x) * inside(a.y, fw.y, m.y); }
    if (k >= 2 && foot < .012) { uint num = texelFetch(tNum, ivec2(int(id - uLim[2]) & 255, int(id - uLim[2]) >> 8), 0).r; vec2 st = (vec2(p.x, 1. - p.y) - vec2(.60, .905)) / vec2(.0265, .030); if (st.y > 0. && st.y < 1. && st.x > 0. && st.x < 12.) { int ci = int(st.x), g2 = ci < 4 ? 10 + ci : 0; if (ci >= 4) { uint v = num; for (int i = 11; i > ci; i--) v /= 10u; g2 = int(v % 10u); } wn = 1. - textureGrad(tStamp, vec2((float(g2) + fract(st.x)) / 14., st.y), dx / cell / vec2(.0265 * 14., .030), dy / cell / vec2(.0265 * 14., .030)).r; } }
    gap = 1. - inside(cx, fw.x, .0034) * inside(z / ${L}, fw.y, .0026); float white = max(max(page * .40, wn * .62), dig * mix(.62, .72, q.z)); white *= 1. - gap; if (abs(id - uPick) < .5) white = mix(white, .85, smoothstep(.010 + foot * .2, .006, e) + .06 + far * .5);
    vec3 alb = mix(vec3(.0035), vec3(.93, .92, .885), white); float rough = mix(mix(.012, .10, q.z * q.z * q.z), .55, clamp(white * 1.3, 0., 1.)) + far * .03, nv = max(dot(Nf, V), 0.); float F0 = mix(.12, .045, far), F = F0 + (1. - F0) * pow(1. - nv, 5.); F *= mix(1., .35, clamp(white * 1.4, 0., 1.)) * (1. - gap);
    vec3 R = reflect(-V, Nf); vec3 e_ = room(vW, R, rough); col = alb * Ec * (1. + (Nf.z - N.z) * -3.) + e_ * F;
    { vec3 Hh = normalize(V + lw); col += vec3(1., .86, .66) * work * min(ggx(max(dot(Nf, Hh), 0.), max(rough, .10)), 30.) * F * .35; }          // the lamp on the stage, in the glass
    for (int i = 0; i < 4; i++) { if (abs(uMirF - vF) < .5) break; vec3 P = vec3(uS.xy + vN.xy * (${(B / 2).toFixed(2)} + 8.2) / length(vN.xy) + vT.xy * (float(i) - 1.5) * 4.6, uGround + .4) - vW; float d2 = dot(P, P); P *= inversesqrt(d2); vec3 Hh = normalize(V + P); col += vec3(1., .97, .9) * 26. * max(dot(Nf, P), 0.) / d2 * min(ggx(max(dot(Nf, Hh), 0.), max(rough, .09)), 60.) * F; }
    col = mix(col, vec3(.0006), gap * .9);
    { vec2 t = fall(u, z, dx, dy); float dim = 1. / (1. + dist * dist / 9000.); col += mix(vec3(.62, .74, .92), vec3(1.02, 1.05, 1.08), t.y) * t.x * mix(.62, .95, t.y) * (.72 + .56 * q.x) * (1. - gap * .8) * (1. - dig) * dim; }
  } else {
    // the stone itself: at the corners, where a whole sheet no longer fits, and above the last of them
    vec2 uv = vec2(u, z) / 2.4; vec3 a = textureGrad(tA, uv, dx / 2.4, dy / 2.4).rgb, nn = textureGrad(tN, uv, dx / 2.4, dy / 2.4).rgb; float course = abs(fract(z / .61) - .5) * .61, jx = abs(fract(u / 1.3 + step(.5, fract(z / 1.22)) * .5) - .5) * 1.3, jn = max(smoothstep(.0045 + foot * .1, .0, .305 - course), smoothstep(.0045 + foot * .1, .0, .65 - jx)) * (1. - far); vec3 alb = vec3(.80, .79, .75) * a * a * mix(vec3(1.), a, .2) * (.92 + .10 * h11(floor(z / .61) * 7. + floor(u / 1.3 + step(.5, fract(z / 1.22)) * .5) * 31.)); alb *= 1. - .55 * jn; if (n > .5) alb *= .04;          // beside the sheets it is blacked: white, it came and went down the corners as rows lost a sheet
    vec2 b2 = (nn.rg * 2. - 1.) * .5; vec3 Nf = normalize(N + X * b2.x + Y * b2.y); float tip = smoothstep(${H.toFixed(1)}, ${(H + .3).toFixed(1)}, z); col = alb * Ec * mix(1.25, 2.1, tip) * (1. + dot(Nf - N, -Y) * 1.2); vec3 red = vec3(0.);
    if (tip > .5) { vec2 o = vec2(abs(u) - 1.75, z - ${(H + 1.55).toFixed(2)}), d = abs(o) - vec2(.46, .32); float win = 1. - smoothstep(0., .01 + foot * .28, max(d.x, d.y)); col = mix(col, vec3(.004), win * .96); float beat = uCalm > .5 ? .6 : smoothstep(-.2, .5, sin(uTime * 1.9)), rr = length(vec2(abs(u) - 1.75, z - ${(H + 2.42).toFixed(2)})); red = vec3(30., .9, .45) * beat * smoothstep(.17 + foot * .15, .11, rr) + vec3(1.6, .04, .02) * beat * exp(-rr * 1.9) * (1. - win * .97); }          // two windows on each side, and the lamps that warn the pilots
    float lip = smoothstep(.02, .0, abs(z - ${H.toFixed(1)}) - .02) * (1. - far); col *= 1. - .6 * lip; col += red;
  }
  if (z < ${H.toFixed(1)}) { float px = abs(dx.x) + abs(dy.x); col = mix(col, vec3(.46, .45, .43) * Ec, clamp((.013 - w + abs(u)) / max(px, 1e-4) + .5, 0., 1.) * .8); }          // a finger of bare stone along the edge itself
  if (uAir.w > 0.) col = mix(col, uAir.rgb, murk(vW, uEye, uAir, uAirK) * uS.w);
  outC = vec4(done(max(col, 0.)), 1.);
}`;
// From the other side of the house, and wherever else it only stands on the horizon (J.far). An address is no higher than a hair from there, so only the numbers fall, large enough to make out: still one a second on each side, and always the one that goes by the foot of the real one just then.
const FW = .77, FH = 1.38, FP = 4.4;
const FAR = /* glsl */`
precision highp float; precision highp int; precision highp sampler2D; precision highp usampler2D; precision highp samplerCube;
in vec3 vW; flat in vec3 vN, vT; flat in float vF; out vec4 outC;
uniform vec4 uS, uAir, uAirK; uniform float uLim[6], uTime, uFlat, uCalm, uFall, uLine, uFog; uniform usampler2D tNum; uniform sampler2D tGl; uniform int uTail[5], uDig; uniform vec3 uEye, uMoon, uMoonC, uAmbU, uAmbD, uFlood;
${MURK}
vec3 done(vec3 c){ return uFlat > .5 ? min(c, vec3(60.)) : c / (1. + max(c.r, max(c.g, c.b))); }
void main(){
  float z = vW.z - uS.z, u = dot(vW.xy - uS.xy, vT.xy), w = z < ${H.toFixed(1)} ? ${(B / 2).toFixed(3)} - ${SL.toFixed(6)} * z : ${(T / 2).toFixed(3)} * (${TOP.toFixed(3)} - z) / ${(TOP - H).toFixed(3)}; vec3 V = normalize(uEye - vW), N = vN;
  vec2 dx = vec2(dFdx(u), dFdx(z)), dy = vec2(dFdy(u), dFdy(z)); float px = abs(dx.x) + abs(dy.x), pz = abs(dx.y) + abs(dy.y);
  vec3 Ec = vec3(1., .985, .95) * (uFlood.x + uFlood.y * exp(-z / 46.)) + uMoonC * max(dot(N, uMoon), 0.) + mix(uAmbD, uAmbU, .5 + .5 * N.z), col;
  if (z < ${H.toFixed(1)}) {
    col = vec3(.0035) * Ec + uAmbU * (.03 + .3 * pow(1. - max(dot(N, V), 0.), 5.));
    float v = (z + uFall) / ${FP.toFixed(2)}, l = floor(v), y = (v - l) * ${(FP / FH).toFixed(5)}, x = u / ${FW} + 6.;
    if (y < 1. && x >= 0. && x < 12.) {
      uint T = uint(uLim[5]), id = (uint(l * 4. + vF + .5) % T) * ${MIX}u % T; float i = float(id), p = fract(x), t = 0., bar = 0.; int c = int(x), g = -1;
      if (c < 4) g = uTail[c + 1]; else if (i < uLim[2]) bar = 1.; else { uint m = texelFetch(tNum, ivec2(int(i - uLim[2]) & 255, int(i - uLim[2]) >> 8), 0).r; for (int e = 11; e > c; e--) m /= 10u; g = uDig + int(m % 10u); }
      float fr = pz / ${FH}, fx = px / ${FW}; if (bar > .5) t = smoothstep(.17, .19 + fr * 1.5, y) * smoothstep(.79, .77 - fr * 1.5, y) * smoothstep(4.10 - fx, 4.10 + fx, x) * smoothstep(11.94 + fx, 11.94 - fx, x); else t = textureGrad(tGl, vec2((float(g) + p) / ${GL.length}., 1. - y), vec2(dx.x / ${FW} / ${GL.length}., -dx.y / ${FH}), vec2(dy.x / ${FW} / ${GL.length}., -dy.y / ${FH})).r;
      col += mix(vec3(.70, .80, .95), vec3(.66, .70, .76), bar) * t * uS.w * (abs(l * 4. + vF - uLine) < .5 ? 2.4 : 1.) * smoothstep(${H.toFixed(1)}, ${(H - 8).toFixed(1)}, z);
    }
    col = mix(col, vec3(.46, .45, .43) * Ec, clamp((.013 - w + abs(u)) / max(px, 1e-4) + .5, 0., 1.) * .55);          // the edge
  } else {
    float foot = max(px, pz), rr = length(vec2(abs(u) - 1.75, z - ${(H + 2.42).toFixed(2)})), beat = uCalm > .5 ? .6 : smoothstep(-.2, .5, sin(uTime * 1.9)); vec2 d = abs(vec2(abs(u) - 1.75, z - ${(H + 1.55).toFixed(2)})) - vec2(.46, .32); float win = 1. - smoothstep(0., .01 + foot * 1.3, max(d.x, d.y));
    { float c = z / .61, h = fract(sin(floor(c) * 12.9898 + vF * 7.) * 43758.5453); col = vec3(.80, .79, .75) * Ec * mix(1.06, .74, (z - ${H.toFixed(1)}) / ${(TOP - H).toFixed(3)}) * (.94 + .12 * h * smoothstep(1.2, .3, pz)); } col = mix(col, vec3(.004), win * .9) + vec3(30., .9, .45) * beat * smoothstep(.17 + foot * .7, .11, rr) + vec3(1.6, .04, .02) * beat * exp(-rr * 1.6);
  }
  if (uAir.w > 0.) col = mix(col, uAir.rgb, murk(vW, uEye, uAir, uAirK) * (uFog + (1. - uFog) * exp(-max(z - 12., 0.) / 30.)));
  outC = vec4(done(max(col, 0.)), 1.);
}`;
// the women's lights on the lawn before it, seen over the roof from high up: J.vigil is the grid they stand in (zones/lawn_s.py)
function lights([x0, y0, sx, sy, nc, nr], z) {
  const A = []; for (let r = 0; r < nr; r++) for (let c = 0; c < nc; c++) if (c !== 18 && c !== 19) { const h = Math.sin(c * 12.9898 + r * 78.233) * 43758.5453, k = h - Math.floor(h); A.push(x0 + c * sx + (k - .5) * .14, y0 - r * sy + (k * 7 % 1 - .5) * .16, z, k); }
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('at', new THREE.InstancedBufferAttribute(new Float32Array(A), 4)); g.instanceCount = A.length / 4;
  const m = new THREE.Mesh(g, new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: { uRes: U.uRes, uEye: U.uEye, uAir: U.uAir, uAirK: U.uAirK, uFlat: U.uFlat }, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcColorFactor,
    vertexShader: 'precision highp float; uniform mat4 viewMatrix, projectionMatrix; uniform vec2 uRes; in vec3 position; in vec4 at; out vec2 q; out vec3 w; flat out float r; void main(){ w = at.xyz; vec4 p = projectionMatrix * viewMatrix * vec4(w, 1.); vec2 k = vec2(.25, .03) * vec2(projectionMatrix[0][0], projectionMatrix[1][1]) / max(p.w, .1), s = max(k, 2.2 / uRes); r = k.x * k.y / (s.x * s.y) * (.7 + .6 * at.w); q = position.xy; p.xy += q * s * p.w; gl_Position = p; }',
    fragmentShader: `precision highp float; in vec2 q; in vec3 w; flat in float r; out vec4 o; uniform vec3 uEye; uniform vec4 uAir, uAirK; uniform float uFlat; ${MURK} void main(){ vec3 c = vec3(7.5, 7.7, 7.9) * 2.6 * r * exp(-dot(q, q) * 1.6) * (1. - murk(w, uEye, uAir, uAirK) * .92) * mix(.10, 1., smoothstep(3., 26., uEye.z));          // from the ground, round the end of a wing, the rows lie on top of one another
      o = vec4(uFlat > .5 ? c : c / (1. + max(c.r, max(c.g, c.b))), 1.); }` }));
  m.frustumCulled = m.matrixAutoUpdate = false; m.renderOrder = 12; return m;
}
const data = (a, w, h, f, t, o = {}) => { const x = new THREE.DataTexture(a, w, h, f, t); Object.assign(x, o); x.needsUpdate = true; return x; };
export class Stone {
  constructor(zone, q) {
    this.zone = zone; this.q = q; const J = this.J = zone.J.stone, turn = (L, a = J.a || 0) => L.map(([x, y]) => [x * Math.cos(a) - y * Math.sin(a), x * Math.sin(a) + y * Math.cos(a)]), AX = this.AX = turn(AX_), TX = this.TX = turn(TX_); this.far = J.far || 0; this.c = J.c; this.z0 = J.z; this.group = new THREE.Group(); this.group.matrixAutoUpdate = false; this.pick = -1; this.fall = 0;
    const n = J.n, lim = [0]; for (const v of n) lim.push(lim[lim.length - 1] + v); this.lim = lim; this.total = lim[5];
    // the courses: how many sheets lie side by side at each height, an even number, so that the seams run true all the way up
    const rows = [], R = new Float32Array(560 * 2); let cum = 0; for (let r = 0; r < 558; r++) { const top = (r + 1) * L; if (top > H) break; const k = 2 * Math.floor(2 * half(top) / (2 * W) + 1e-6); rows.push([cum, k]); R[r * 2] = cum; R[r * 2 + 1] = k; cum += 4 * k; } this.rows = rows; this.room = cum;
    const start = lim.slice(0, 5).map(v => { let r = 0; while (r + 1 < rows.length && rows[r + 1][0] <= v) r++; return rows[r][0] < v ? r + 1 : r; }); this.start = start;
    const D = new Uint8Array(DW * DH * 5); n.forEach((v, k) => { const s = v.toLocaleString('en-US').split('').map(c => DOT[c].split(' ')), w = s.reduce((a, d) => a + d[0].length + 2, -2); let x = (DW - w) >> 1; if ((w & 1) && n) x += 0; for (const d of s) { d.forEach((row, j) => { for (let i = 0; i < row.length; i++) if (row[i] === '#') D[(k * DH + (DH - 3 - j)) * DW + x + i] = 255; }); x += d[0].length + 2; } });
    const blank = data(new Uint32Array(1), 1, 1, THREE.RedIntegerFormat, THREE.UnsignedIntType, { internalFormat: 'R32UI' }), m = zone.J.moon || [-.35, .55, .75], s = zone.J.sky || [[0, 0, 0], [0, 0, 0]];
    this.mat = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: { uTime: U.uTime, uFlat: U.uFlat, uEye: U.uEye, uAir: U.uAir, uAirK: U.uAirK, uS: { value: new THREE.Vector4(this.c[0], this.c[1], this.z0, this.far || .10) }, uLim: { value: lim }, uRow0: { value: start.map((r, k) => new THREE.Vector2(r + UP[k] - 2, 0)) }, tRow: { value: data(R, 560, 1, THREE.RGFormat, THREE.FloatType) }, tDig: { value: data(D, DW, DH * 5, THREE.RedFormat, THREE.UnsignedByteType, { minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: true, unpackAlignment: 1, anisotropy: 4 }) }, tStamp: q.custom.page.uniforms.tStamp, tNum: { value: blank }, tA: { value: null }, tN: { value: null }, tMir: { value: null }, uMirM: { value: new THREE.Matrix4() }, uMirF: { value: -1 }, uEnv: { value: BLACKCUBE }, uEnvLod: { value: 6 }, uPick: { value: -1 }, tGl: { value: LET ||= glyphs() }, uFall: { value: 0 }, uLine: { value: -1 }, uStr: { value: [...HOST].map(c => GL.indexOf(c)) }, uTail: { value: [...TAIL].map(c => GL.indexOf(c)) }, uEnd: { value: [...END].map(c => GL.indexOf(c)) }, uDig: { value: GL.indexOf('0') }, uSetP: { value: Array(12).fill(1e9) }, uSetW: { value: Array(12).fill(1e9) }, uSetN: { value: SETS }, uGround: { value: this.z0 }, uCalm: { value: 0 }, uFog: { value: J.fog ?? .14 }, uMoon: { value: new THREE.Vector3(...m).normalize() }, uMoonC: { value: new THREE.Vector3(...(J.moon || [.105, .118, .150])) }, uAmbU: { value: new THREE.Vector3(...s[1]).multiplyScalar(2) }, uAmbD: { value: new THREE.Vector3(...s[0]).multiplyScalar(2) }, uWork: { value: new THREE.Vector3(0, 0, -1e4) }, uFlood: { value: new THREE.Vector3(...(J.flood || [.55, .42, .55])) } },
      vertexShader: 'precision highp float; uniform mat4 viewMatrix, projectionMatrix; in vec3 position, normal, tangent_; in float face; out vec3 vW; flat out vec3 vN, vT; flat out float vF; void main(){ vW = position; vN = normal; vT = tangent_; vF = face; gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.); }', fragmentShader: this.far ? FAR : FRAG });
    const P = [], N = [], G = [], F = [], I = [], [X0, Y0] = this.c, tri = (f, pts, nz) => { const [ax, ay] = AX[f], [tx, ty] = TX[f], o = P.length / 3, l = Math.hypot(1, nz); for (const [u, z] of pts) { const h = half(z); P.push(X0 + ax * h + tx * u * h, Y0 + ay * h + ty * u * h, this.z0 + z); N.push(ax / l, ay / l, nz / l); G.push(tx, ty, 0); F.push(f); } for (let i = 2; i < pts.length; i++) I.push(o, o + i - 1, o + i); };
    for (let f = 0; f < 4; f++) { tri(f, [[-1, -1.2], [1, -1.2], [1, H], [-1, H]], SL); tri(f, [[-1, H], [1, H], [0, TOP]], T / 2 / (TOP - H)); }
    const g = this.geo = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(N), 3)); g.setAttribute('tangent_', new THREE.BufferAttribute(new Float32Array(G), 3)); g.setAttribute('face', new THREE.BufferAttribute(new Float32Array(F), 1)); g.setIndex(I); this.mesh = new THREE.Mesh(g, this.mat); this.mesh.matrixAutoUpdate = false; this.mesh.frustumCulled = false; this.group.add(this.mesh); if (J.vigil) this.group.add(lights(J.vigil, this.z0 + 3.9));
    this.cam = new THREE.PerspectiveCamera(); this.rt = null; this.pl = new Float32Array(24); this.on = false;
  }
  async load() {
    const { q } = this, [L, t] = await Promise.all([LIST ||= fetch(`${q.base}data/stone.json${q.v}`).then(r => r.json()).then(j => { const acc = L => { let a = 0; return L.map(d => a += d); }, twelve = a => [...a, ...Array(12).fill(1e9)].slice(0, 12), num = [null, null, acc(j.v), acc(j.s), acc(j.m)], set = [acc(j.p), acc(j.w)], A = new Uint32Array(256 * 256); [...num[2], ...num[3], ...num[4]].forEach((n, i) => { A[i] = n; }); return { num, set, P: twelve(set[0].slice(0, 11)), W: twelve(set[1].slice(0, 11)), t: data(A, 256, 256, THREE.RedIntegerFormat, THREE.UnsignedIntType, { internalFormat: 'R32UI' }) }; }).catch(e => { LIST = null; throw e; }), this.far ? null : scan('marble', q)]);
    this.num = L.num; this.set = L.set; const u = this.mat.uniforms; u.uSetP.value = L.P; u.uSetW.value = L.W; u.tNum.value = L.t; if (t) { u.tA.value = t.a; u.tN.value = t.n; } return this;
  }
  bind(room) { this.mat.uniforms.uEnv = room.uEnv; }
  normal(f) { const l = Math.hypot(1, SL), [x, y] = this.AX[f]; return [x / l, y / l, SL / l]; }
  // the facet a line of sight meets: { id, k: its kind, i: which of its kind, n: its number, if it has one to give }
  /** how far off the wall a place is */
  off(p) { return Math.max(0, Math.max(Math.abs(p.x - this.c[0]), Math.abs(p.y - this.c[1])) - half(Math.max(0, p.z - this.z0))); }
  at(o, d) {
    const { AX, TX } = this; let best = null; for (let f = 0; f < 4; f++) { const [nx, ny, nz] = this.normal(f), dn = d.x * nx + d.y * ny + d.z * nz; if (dn > -1e-5) continue; const [ax, ay] = AX[f], t = ((this.c[0] + ax * B / 2 - o.x) * nx + (this.c[1] + ay * B / 2 - o.y) * ny + (this.z0 - o.z) * nz) / dn; if (t < 0 || (best && t > best.t)) continue; const x = o.x + d.x * t, y = o.y + d.y * t, z = o.z + d.z * t - this.z0; if (z < 0 || z > H) continue; const u = (x - this.c[0]) * TX[f][0] + (y - this.c[1]) * TX[f][1]; if (Math.abs(u) > half(z)) continue; best = { t, f, u, z }; }
    if (!best) return null; if (this.far) { const n = Math.round((best.z + this.fall) / FP - FH / FP / 2) * 4 + best.f; return { ...this.facet((n % this.total) * MIX % this.total), t: best.t, line: n }; } if (best.t < 95) { const v = (best.z + this.fall) / RP, l = Math.floor(v), x = best.u / CW + LEN / 2; if ((v - l) * RP < CH && x >= 0 && x < LEN && best.z < this.rows.length * L) { const n = l * 4 + best.f, id = (n % this.total) * MIX % this.total; return { ...this.facet(id), t: best.t, line: n }; } } const r = Math.floor(best.z / L), R = this.rows[r]; if (!R) return null; const c = Math.floor(best.u / W + R[1] / 2); if (c < 0 || c >= R[1]) return null; const id = R[0] + best.f * R[1] + c; if (id >= this.total) return null; return { ...this.facet(id), t: best.t };
  }
  facet(id) { let k = 4; while (id < this.lim[k]) k--; const i = id - this.lim[k]; return { id, k: KIND[k], i, n: this.num?.[k]?.[i] || 0, of: this.lim[k + 1] - this.lim[k], set: this.set?.[k] ? this.set[k].findIndex(e => i < e) + 1 : 0 }; }
  // what the nearest face shows of the lawn before it
  mirror(renderer, scene, cam, vis, detail, w, h) {
    const u = this.mat.uniforms, { AX, TX } = this; u.uMirF.value = -1; if (!this.on || this.far) return; let f = -1, bd = .02; for (let i = 0; i < 4; i++) { const d = (cam.position.x - this.c[0]) * AX[i][0] + (cam.position.y - this.c[1]) * AX[i][1] - half(cam.position.z - this.z0); if (d > bd && d < 75) { bd = d; f = i; } } if (f < 0) return;
    const n = new THREE.Vector3(...this.normal(f)), p0 = new THREE.Vector3(this.c[0] + AX[f][0] * B / 2, this.c[1] + AX[f][1] * B / 2, this.z0), dir = cam.getWorldDirection(new THREE.Vector3()), dist = cam.position.clone().sub(p0).dot(n); const see = [[-1, 0], [1, 0], [-1, 40], [1, 40], [0, 2], [0, 12], [0, 80]].some(([a, z]) => { const h_ = half(z), v = new THREE.Vector3(this.c[0] + AX[f][0] * h_ + TX[f][0] * a * h_, this.c[1] + AX[f][1] * h_ + TX[f][1] * a * h_, this.z0 + z).project(cam); return v.z < 1 && Math.abs(v.x) < 1.3 && Math.abs(v.y) < 1.3; }) || bd < 9 && dir.dot(n) < .35; if (!see) return;
    if (!this.rt || this.rt.width !== w || this.rt.height !== h) { this.rt?.dispose(); this.rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType }); }
    const m = this.cam; m.copy(cam); m.position.copy(cam.position).addScaledVector(n, -2 * dist); const d = dir.addScaledVector(n, -2 * dir.dot(n)), up = new THREE.Vector3(0, 0, 1).applyQuaternion(new THREE.Quaternion()); up.addScaledVector(n, -2 * up.dot(n)); m.up.copy(up); m.lookAt(m.position.clone().add(d)); m.updateMatrixWorld(); m.projectionMatrix.copy(cam.projectionMatrix);
    // nothing behind the wall: the near plane is laid along it
    const P = new THREE.Plane().setFromNormalAndCoplanarPoint(n, p0.clone().addScaledVector(n, .02)).applyMatrix4(m.matrixWorldInverse), c = new THREE.Vector4(P.normal.x, P.normal.y, P.normal.z, P.constant), e = m.projectionMatrix.elements, q = new THREE.Vector4((Math.sign(c.x) + e[8]) / e[0], (Math.sign(c.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14]); planes(m, this.pl); c.multiplyScalar(2 / c.dot(q)); e[2] = c.x; e[6] = c.y; e[10] = c.z + 1; e[14] = c.w; m.projectionMatrixInverse.copy(m.projectionMatrix).invert();
    U.uEye.value.copy(m.position); for (const z of vis) { z.cull(this.pl, m.position, detail); z.crowd?.cull(this.pl, m.position, detail); } this.mesh.visible = false; renderer.setRenderTarget(this.rt); renderer.setClearColor(0, 1); renderer.clear(); renderer.render(scene, m); this.mesh.visible = true; u.tMir.value = this.rt.texture; u.uMirM.value.multiplyMatrices(m.projectionMatrix, m.matrixWorldInverse); u.uMirF.value = f;
  }
  step(dt, calm) { if (!calm || !this.fall) this.fall = Date.now() / 1000 % (this.total / 4) * (this.far ? FP : RP); this.mat.uniforms.uFall.value = this.fall; }
  mark(id, line) { this.mat.uniforms.uLine.value = line ?? -1; if (line >= 0) id = -1; this.mat.uniforms.uPick.value = id ?? -1; }
  dispose() { this.rt?.dispose(); this.group.traverse(o => { o.geometry?.dispose(); o.material?.dispose(); }); }
}
// The stage. Step on and it goes up; the lever stops it, sends it on, brings it down.
export class Stage {
  constructor(zone) { const J = this.J = zone.J.stage; this.zone = zone; this.s = this.v = this.want = 0; this.dir = -1; this.on = this.was = false; this.wait = 0; const P = zone.props.filter(p => J.kinds.includes(p.name)); this.set_ = P.flatMap(p => Array.from({ length: p.n }, (_, i) => { const o = (p.base + i) * 16; return { o, cl: p.cl, c: i * 4, y: zone.X[o + 7], z: zone.X[o + 11], cy: p.cl[i * 4 + 1], cz: p.cl[i * 4 + 2] }; })); this.lay(); }
  get at() { return [this.J.at[0], this.J.at[1] - this.J.lean * this.s, this.J.at[2] + this.s]; }
  over(x, y, z) { const a = this.at, h = this.J.half, dx = Math.abs(x - a[0]), dy = y - a[1]; return dx < h[0] && dy > -h[1] && dy < (this.s < .05 && dx < .5 ? .84 : h[1]) && Math.abs(z - a[2]) < .62; }          // at rest the gate is open
  lay() { const { X, tX } = this.zone, dy = -this.J.lean * this.s, dz = this.s; for (const p of this.set_) { X[p.o + 7] = p.y + dy; X[p.o + 11] = p.z + dz; p.cl[p.c + 1] = p.cy + dy; p.cl[p.c + 2] = p.cz + dz; } tX.needsUpdate = true; const u = this.zone.stone?.mat.uniforms.uWork; if (u) u.value.set(this.J.lamp[0], this.J.lamp[1] + dy, this.J.lamp[2] + dz); }
  go(s) { this.s = s; this.v = this.want = 0; this.lay(); }
  lever() { if (this.want) { this.want = 0; return 'stop'; } this.want = this.s < 1 ? 1 : this.s > this.J.up - 1 ? -1 : -this.dir; this.dir = this.want; return this.want > 0 ? 'up' : 'down'; }
  step(dt, me, fast) {
    this.on = this.over(me.p.x, me.p.y, me.z); if (this.on && !this.was) this.wait = 1.3; if (!this.on && this.s > .02 && !this.was && !this.want) { this.want = this.dir = -1; } this.was = this.on; let say = ''; if (this.wait > 0 && this.on && (this.wait -= dt) <= 0 && this.s < .02 && !this.want) say = this.lever();
    const top = (this.on ? 3.1 : 6) * (fast ? 2.6 : 1), left = this.want > 0 ? this.J.up - this.s : this.s, aim = this.want * Math.min(top, Math.sqrt(2 * .9 * Math.max(left, 0)) + .02); this.v += (aim - this.v) * Math.min(1, dt * (this.want ? 1.6 : 4)); if (Math.abs(this.v) < .004 && !this.want) this.v = 0; if (!this.v) return say; const was = this.s; this.s = Math.max(0, Math.min(this.J.up, this.s + this.v * dt)); const d = this.s - was; if (this.on) { me.z += d; me.fz += d; me.p.z += d; me.p.y -= this.J.lean * d; } if ((this.s <= 0 && this.want < 0) || (this.s >= this.J.up && this.want > 0)) { say = this.on ? this.s > 0 ? 'top' : 'foot' : ''; this.want = this.v = 0; } this.lay(); return say;
  }
}
export { half, SL, H as SHAFT };
