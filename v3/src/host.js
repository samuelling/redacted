// The host: a man's head of old security monitors (build/lib/host.py). Every screen shows one plain piece of a photograph, a wall or a towel; together they are a face, and nobody's.
// Their vertical hold is worn. Now and then one lets go and its picture rolls past, the black bar between two pictures with it; a few never hold. When the tape skips its minute they all let go at once.
import * as THREE from 'three';
import { U } from './surface.js';
U.uHost = { value: new THREE.Vector4(1, 99, 0, 0) };          // how bright; seconds since the last cut; 1: nothing rolls or flickers; how much of its light the room has lost
U.uHostAt = { value: new THREE.Vector4(0, 0, 1, 2) };         // where it stands; how near, how far its light rules
const PLAIN = 'alb = uTint;';
export const TUBES = {
  cctv: { defines: { SKIN_CALL: 'alb = uTint * mix(.55, 1.45, vTint.b);' } }, cctv_black: { defines: { SKIN_CALL: PLAIN } }, tube_back: { defines: { SKIN_CALL: PLAIN } },
  tubefar: { uniforms: { uHost: U.uHost }, defines: { SKIN_CALL: PLAIN, CUSTOM_CALL: '{ float up = .12 + 1.15 * vTint.a; col += vTint.rgb * 1.05 * smoothstep(up, up + .4, uHost.y); }' } },          // from the lawn
  tubescreen: { uniforms: { uHost: U.uHost }, defines: {
    CUSTOM: 'uniform sampler2D tPic, tRect, tClock; float r1(float n){ return fract(sin(n * 12.9898) * 43758.5453); }', SKIN_CALL: PLAIN,
    CUSTOM_CALL: `{ int id = int(sqrt(vTint.r) * 255. + .5) + 256 * int(sqrt(vTint.g) * 255. + .5); vec4 rc = texelFetch(tRect, ivec2(id, 0), 0); float n0 = float(id), h1 = r1(n0 + .13), h2 = r1(n0 * 1.37 + 7.7), h3 = r1(n0 * 1.71 + 3.1), h4 = r1(n0 * .83 + 5.9), T = uTime, c = uHost.y; vec2 q = vUV, qx = dFdx(q), qy = dFdy(q); float wide = max(length(qx), length(qy));
      if (q.x > 1.5) col = rc.z > .5 && rc.z < 1.5 ? vec3(1.5, .035, .012) : vec3(.03, .42, .07);
      else { float P = 11. + 26. * h1, t = T / P + h2 * 9., n = floor(t), f = (t - n) * P, dur = 2.2 + 7. * r1(n + n0 * 1.3), s = 0., bad = 0.;
        if (uHost.z < .5) { if (r1(n * 3.7 + n0 * .71) < .46 && f < dur) { float x = f / dur; s = floor(1. + 6. * r1(n * 1.9 + n0)) * (1. - pow(1. - x, 1.8)) * (h3 > .5 ? 1. : -1.); bad = smoothstep(0., .06, x) * smoothstep(1., .75, x); }
          if (h3 < .030) { s = T * (.10 + .42 * h4) * (h1 > .5 ? 1. : -1.); bad = .7; } else if (h3 < .075) { s = .24 + .50 * h4 + .010 * sin(T * 13. + h1 * 40.) + .05 * sin(T * .31 + h2 * 50.) * sin(T * .83 + h1 * 9.); bad = .35; }          /* a few never hold, and some have caught hold in the wrong place */
        { float w = mod(T, 43.) - (vW.z - vO.z + 1.) / 6.2, k = .5 + 1.9 * h4 - w; if (w > 0. && k > 0.) { s += k * k * .9; bad = max(bad, min(1., k * 1.4)); } }          /* now and then something runs up through all of them, like a shiver */
        float hold = .9 + 4.2 * h4 * h4; if (c < hold) { float k = hold - c; s += k * k * 1.15; bad = max(bad, min(1., k)); } }
        float y = fract(q.y * .87 + s), bar = smoothstep(.868, .878, y) * (1. - smoothstep(.990, 1., y)), sync = smoothstep(.905, .915, y) * (1. - smoothstep(.945, .955, y)), px = float(textureSize(tPic, 0).x) / 32., lod = clamp(log2(max(wide * px, 1e-4)), 0., log2(px) - 1.); vec2 in_ = vec2(.5 * exp2(lod) / px), p = vec2(q.x + bad * (.05 * exp(-y * 7.) + .006 * sin(y * 31. + T * 19.)), 1. - min(y / .87, 1.));
        vec3 k = textureLod(tPic, (vec2(mod(rc.x, 32.), floor(rc.x / 32.)) + clamp(p, in_, 1. - in_)) / 32., lod).rgb; k = k * k * mix(vec3(1.), k, .2) * rc.y;
        float grain = hash(floor(q * vec2(150., 104.)) + floor(T * 24.) * 7.13 + n0), near = smoothstep(.016, .004, wide);
        if (rc.z > 2.5) k = vec3(.022, .085, .52) * (.8 + .3 * h2); else if (rc.z > 1.5) k = vec3(.10, .105, .115) * mix(1., 2. * grain, near); else if (rc.z > .5) k = vec3(0.); else k *= 1. + near * .34 * (grain - .5);
        if (rc.z < .5 && h4 > .30 && h4 < .37) { vec2 w = (vec2(q.x, y / .87) - vec2(.07, .07)) / vec2(.62, .13); if (w.x > 0. && w.x < 1. && w.y > 0. && w.y < 1.) k += vec3(.30, .31, .28) * smoothstep(.25, .6, texture(tClock, vec2(mix(.045, .80, w.x), mix(.655, .775, w.y))).g) * smoothstep(.02, .008, wide); }          /* a clock on a few */
        k = mix(k, vec3(.0065, .0068, .0075) * (1. - .8 * sync), bar); float ln = q.y * 104., fw = fwidth(ln); k *= 1. - .42 * (.5 + .5 * cos(ln * 6.2832)) * smoothstep(.75, .22, fw); { float tr = q.x * 132., w3 = fwidth(tr); vec3 g = .5 + .5 * cos(6.2832 * (tr + vec3(0., .333, .667))); k *= mix(vec3(1.), .55 + .9 * g, smoothstep(.55, .18, w3) * .8); }
        k *= 1. + .055 * sin((q.y * 1.2 - T * (.10 + .22 * h1) + h2) * 6.2832); if (uHost.z < .5) k *= .975 + .05 * r1(floor(T * 15. + h1 * 40.) + n0); vec2 a = abs(q * 2. - 1.); float e = pow(pow(a.x, 8.) + pow(a.y, 8.), .125); k *= (1. - smoothstep(.93, 1.03, e)) * (1.06 - .20 * dot(a * a, a * a)); float up = .12 + 1.15 * h2; k *= smoothstep(up, up + .4, c) * uHost.x; col += k; } }`.replace(/\n\s*/g, ' ') } },
};
// what the hall loses while the screens find their pictures again; and the small unrest of the light they give
export function hostLight(z, S) { const H = z.J.host; if (!H) return; const c = U.uHost.value.y, t = U.uTime.value; U.uHostAt.value.set(H.at[0], H.at[1] - 8, 9, 58); U.uHost.value.z = S.calm || !S.flash ? 1 : 0; const dark = c < 2.2 ? 1 - Math.min(1, Math.max(0, (c - .3) / 1.4)) : 0; U.uHost.value.w = .93 * dark * dark * (3 - 2 * dark) + (S.calm || !S.flash ? 0 : .022 + .014 * Math.sin(t * 9.1) + .010 * Math.sin(t * 23.7 + 1) + .012 * Math.sin(t * 3.3 + 2)); }
// the photograph a screen's colour is cut from: its place in the list; -1 for a screen that is off or shows none
export const piece = (z, iid) => { const o = iid * 16 + 8, r = z.J.pics?.tubescreen?.rects[z.L[o] + 256 * z.L[o + 1]]; return !r || r[2] ? -1 : z.J.host.of[r[0]]; };
export const pieces = z => z.pieces ||= z.J.host.n.map(n => ({ n, photo: 1 }));
export const cutHost = () => { U.uHost.value.y = 0; };
