// A page is twenty-eight lines of forty letters (full_pack.py cuts it by the same rule); so many pages lie side by side in the table of letters.
export const C = 40, R = 28, WIDE = 32, HIGH = 8;
const GX = (C / .79).toFixed(4), GY = (R / .83).toFixed(4);
// What was struck out here is white, whiter than the paper. own(): the page's own print over the invented, for as long as a letter is about a point wide on the screen or wider
export const GLSL = `
uniform highp usampler2D tOwn, tWords; uniform highp sampler2D tGlyph; uniform highp uint uPageKey; uniform float uOwnT;
float own(uint key, vec2 p, vec2 dx, vec2 dy, float t){ const vec2 G = vec2(${GX}, ${GY}); float fp = max(length(dx), length(dy)) * G.x; if (fp > 1.25) return t;
  uint h = (key * 2654435761u) >> 20; uvec4 e = texelFetch(tOwn, ivec2(int(h & 63u), int(h >> 6)), 0); if (e.r != key + 1u) { h ^= 1365u; e = texelFetch(tOwn, ivec2(int(h & 63u), int(h >> 6)), 0); if (e.r != key + 1u) return t; }
  float k = (1. - smoothstep(.62, 1.25, fp)) * clamp((uOwnT * 64. - float(e.b)) / 26., 0., 1.), v = 1.; vec2 g = (p - vec2(.105, .085)) * G;
  if (g.x >= 0. && g.y >= 0. && g.x < ${C}. && g.y < ${R}.) { uint c = texelFetch(tWords, ivec2(int(e.g % ${WIDE}u) * ${C} + int(g.x), int(e.g / ${WIDE}u) * ${R} + int(g.y)), 0).r; vec2 f = fract(g);
    if (c == 2u) v = .035; else if (c == 1u) { float w = clamp(fp * .5, .01, .3); v = 1. + .95 * smoothstep(.10 - w * .5, .10 + w * .5, f.y) * (1. - smoothstep(.88 - w * .5, .88 + w * .5, f.y)); }
    else if (c > 2u) v = textureGrad(tGlyph, (vec2(float(c & 15u), float(c >> 4)) + clamp(f, .01, .99)) / vec2(16., 8.), dx * G / vec2(16., 8.), dy * G / vec2(16., 8.)).r; }
  return mix(t, v * .961, k); }
`;
