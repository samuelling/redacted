// The night outside: a sky with depth (a gradient to a city's glow at the horizon, stars of many sizes and colours that
// twinkle, the Milky Way washed thin by the city, a moon with a halo, high cloud lit from below), haze that takes the
// far lawn into that glow, a lawn and a drive with real surfaces, trees whose crowns are leaves rather than facets, and
// near the visitor, grass that moves in the wind. Everything here is drawn in the browser; nothing is downloaded but
// four textures.
import * as THREE from 'three';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';

export const MOON = new THREE.Vector3(-.42, .46, .78).normalize();          // south-south-west, above the house as one walks to it
export const HORIZON = new THREE.Color().setRGB(.048, .038, .036);           // the colour of the haze where the sky meets the ground

const NOISE = /* glsl */`
float h31(vec3 p) { p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float n3(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f);
  return mix(mix(mix(h31(i), h31(i + vec3(1, 0, 0)), f.x), mix(h31(i + vec3(0, 1, 0)), h31(i + vec3(1, 1, 0)), f.x), f.y),
             mix(mix(h31(i + vec3(0, 0, 1)), h31(i + vec3(1, 0, 1)), f.x), mix(h31(i + vec3(0, 1, 1)), h31(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
float fbm(vec3 p, int oct) { float a = .5, s = 0.; for (int i = 0; i < 6; i++) { if (i >= oct) break; s += a * n3(p); p = p * 2.03 + vec3(1.7, 9.2, 3.1); a *= .5; } return s; }
`;

export function makeSky(coarse) {
  const mat = new THREE.ShaderMaterial({
    uniforms: { uTime: { value: 0 }, uMoon: { value: MOON }, uHor: { value: HORIZON }, uOct: { value: coarse ? 3 : 5 } },
    vertexShader: /* glsl */`varying vec3 vDir; void main() { vDir = position; vec4 p = projectionMatrix * modelViewMatrix * vec4(position, 1.); gl_Position = p.xyww; gl_Position.z *= .99999; }`,
    fragmentShader: /* glsl */`
uniform float uTime; uniform vec3 uMoon, uHor; uniform int uOct; varying vec3 vDir;
${NOISE}
vec3 starLayer(vec3 d, float scale, float keep, float size, float gain) {
  vec3 p = d * scale, i = floor(p), f = fract(p) - .5; float h = h31(i); if (h > keep) return vec3(0);
  vec3 o = vec3(h31(i + 1.3), h31(i + 2.7), h31(i + 5.1)) - .5; float r = length(f - o * .5);
  float b = smoothstep(size, 0., r) * pow(h31(i + 8.8), 3.) * gain;
  b *= .72 + .28 * sin(uTime * (1.5 + h31(i + 3.3) * 4.) + h * 60.);          // twinkle
  float t = h31(i + 4.4); vec3 c = t < .2 ? vec3(1., .78, .6) : t < .55 ? vec3(1., .95, .88) : vec3(.78, .86, 1.);
  return c * b;
}
void main() {
  vec3 d = normalize(vDir); float h = d.y, az = atan(d.x, d.z);
  // the sky's own colour: near black at the zenith, a deep blue, then the city's warm glow along the horizon
  float up = max(h, 0.);
  vec3 col = mix(vec3(.010, .016, .040), vec3(.0035, .0055, .016), smoothstep(0., .7, up));
  float glow = exp(-up * 9.) * (.8 + .35 * sin(az * 1.3 + .6) + .15 * n3(vec3(az * 3., 0., 1.)));     // brighter toward downtown
  col = mix(col, uHor * 1.25, clamp(glow, 0., 1.));
  col += vec3(.035, .018, .008) * exp(-up * 28.);                         // sodium at the very rim
  // the Milky Way, thin in a city's sky, with its dust lanes
  vec3 gn = normalize(vec3(.32, .42, -.85)); float gd = dot(d, gn), band = exp(-gd * gd * 26.);
  float mw = band * (.35 + .65 * fbm(d * 5. + 2., uOct)) * (1. - .75 * smoothstep(.48, .72, fbm(d * 11. + 7., uOct)));
  col += vec3(.020, .022, .030) * mw * smoothstep(.05, .45, h);
  // stars: three layers, few bright, many faint, dimmed by the haze toward the horizon
  vec3 st = starLayer(d, 140., .05, .22, 9.) + starLayer(d, 320., .09, .2, 3.) + starLayer(d, 700., .14, .22, 1.4) + starLayer(d, 700., .5, .14, .5) * band;
  col += st * smoothstep(.02, .35, h) * (1. - .55 * clamp(glow, 0., 1.));
  // high cloud, drifting, lit from below by the city and at its edges by the moon
  vec2 cp = d.xz / (h + .12); float cn = fbm(vec3(cp * .55 + vec2(uTime * .0035, uTime * .0012), uTime * .0015), uOct);
  float cd = smoothstep(.5, .82, cn) * smoothstep(-.02, .22, h) * .9;
  float md = max(dot(d, uMoon), 0.);
  vec3 cloud = mix(uHor * 1.6, vec3(.022, .024, .034), smoothstep(0., .5, up)) + vec3(.16, .17, .2) * pow(md, 10.) * (1. - cn);
  col = mix(col, cloud, cd);
  // the moon: a disc with its seas and a darkened limb, a tight glare and a wide halo
  float r = acos(clamp(dot(d, uMoon), -1., 1.)), R = .021;
  if (r < R) {
    vec3 t1 = normalize(cross(uMoon, vec3(0, 1, 0))), t2 = cross(t1, uMoon); vec2 q = vec2(dot(d - uMoon, t1), dot(d - uMoon, t2)) / R;
    float limb = sqrt(max(0., 1. - dot(q, q))), sea = smoothstep(.45, .7, fbm(vec3(q * 3.2, 4.), 5)) * .32 + smoothstep(.55, .8, fbm(vec3(q * 9., 1.), 4)) * .12;
    vec3 moon = vec3(1.25, 1.22, 1.15) * (.62 + .38 * limb) * (1. - sea);
    col = mix(col, moon * (1. - cd * .85), smoothstep(R, R * .94, r));
  }
  col += vec3(.75, .8, .95) * (pow(md, 3000.) * .5 + pow(md, 260.) * .09 + pow(md, 22.) * .02) * (1. - cd * .6);
  if (h < 0.) col = mix(uHor, uHor * .6, smoothstep(0., -.25, h));        // below the horizon: the haze over the ground
  gl_FragColor = vec4(col, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`,
    side: THREE.BackSide, depthWrite: false, fog: false,
  });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(900, 48, 32), mat); mesh.frustumCulled = false; mesh.renderOrder = -10;
  return { mesh, update(t, cam) { mat.uniforms.uTime.value = t; mesh.position.copy(cam.position); } };
}

// A surface laid in world space, so its texture keeps its real size whatever the mesh's UVs, with a second, larger
// noise over it so the tiling never shows: the lawn's grass, the drive's asphalt.
export function worldSurface(mat, tex, nor, size, vary, tint, matte = false) {
  if (matte) mat.envMapIntensity = .15;
  mat.map = tex; mat.normalMap = nor; mat.normalScale = new THREE.Vector2(1.2, 1.2); mat.color = new THREE.Color(...tint); mat.roughness = .95; mat.metalness = 0;
  mat.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;').replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvWP = (modelMatrix * vec4(transformed, 1.)).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vWP;\n${NOISE}`)
      .replace('#include <map_fragment>', `vec2 wuv = vWP.xz / ${size.toFixed(3)}; float big = fbm(vec3(vWP.xz * .045, 1.), 4), mid = n3(vec3(vWP.xz * .31, 3.));
        vec4 tA = texture2D(map, wuv), tB = texture2D(map, wuv * .43 + vec2(.37, .71)); vec4 tc = mix(tA, tB, smoothstep(.35, .65, mid));
        diffuseColor *= tc; diffuseColor.rgb *= mix(${(1 - vary).toFixed(2)}, ${(1 + vary * .6).toFixed(2)}, big); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(1.25, 1.05, .6), smoothstep(.62, .8, big) * ${vary.toFixed(2)});`)
      .replace('#include <normal_fragment_maps>', `vec3 mapN = texture2D(normalMap, wuv).xyz * 2. - 1.; mapN.xy *= normalScale;      // tangent space on a level ground: u along x, v along -z
        normal = normalize((viewMatrix * vec4(normalize(vec3(mapN.x, mapN.z, -mapN.y)), 0.)).xyz);`)
      .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>' + (matte ? '\nreflectedLight.directSpecular *= .15; reflectedLight.indirectSpecular *= .1;' : ''));
  };
  mat.customProgramCacheKey = () => 'world-' + size + matte; mat.needsUpdate = true;
}

// The White House lit as it is at night, from floodlights in the lawn: bright at the foot of the wall, falling away
// toward the cornice, in pools between the columns.
export function floodlit(mat) {
  mat.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;').replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvWP = (modelMatrix * vec4(transformed, 1.)).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;')
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
        float yf = exp(-max(vWP.y, 0.) / 6.5), pool = .55 + .45 * pow(abs(cos(vWP.x * .2417)), 4.);
        reflectedLight.indirectDiffuse += diffuseColor.rgb * vec3(1., .9, .76) * (.06 + .34 * yf * pool);`);
  };
  mat.customProgramCacheKey = () => 'floodlit'; mat.needsUpdate = true;
}

// A cluster of leaves on a card, drawn once: the crowns are covered with these.
export function leafTexture() {
  const S = 256, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d'); let s = 7; const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let k = 0; k < 70; k++) {
    const a = rnd() * Math.PI * 2, rr = Math.sqrt(rnd()) * S * .38, x = S / 2 + Math.cos(a) * rr, y = S / 2 + Math.sin(a) * rr, L = S * (.09 + rnd() * .07), v = 150 + rnd() * 105;
    g.save(); g.translate(x, y); g.rotate(a + (rnd() - .5) * 1.4); g.fillStyle = `rgb(${v},${v},${v})`;
    g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(L * .5, -L * .32, L, 0); g.quadraticCurveTo(L * .5, L * .32, 0, 0); g.fill();
    g.strokeStyle = `rgba(60,60,60,.5)`; g.lineWidth = 1; g.beginPath(); g.moveTo(0, 0); g.lineTo(L * .9, 0); g.stroke(); g.restore();
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}

// Leaves over a crown: cards scattered on its surface, facing out, at a density by area. In the crown's own space.
export function crownCards(geo, density = 4) {
  const P = geo.attributes.position, idx = geo.index, tri = idx ? idx.count / 3 : P.count / 3, A = new THREE.Vector3(), B = new THREE.Vector3(), C = new THREE.Vector3(), areas = []; let tot = 0;
  const at = (k) => (idx ? idx.getX(k) : k);
  for (let t = 0; t < tri; t++) { A.fromBufferAttribute(P, at(t * 3)); B.fromBufferAttribute(P, at(t * 3 + 1)); C.fromBufferAttribute(P, at(t * 3 + 2)); const a = B.clone().sub(A).cross(C.clone().sub(A)).length() / 2; tot += a; areas.push(tot); }
  geo.computeBoundingSphere(); const ctr = geo.boundingSphere.center, n = Math.max(40, Math.min(650, Math.round(tot * density))), sz = Math.max(.4, Math.min(1.4, geo.boundingSphere.radius * .34));
  const pos = [], uv = [], nor = [], ind = []; let s = 11; const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let k = 0; k < n; k++) {
    const r = rnd() * tot; let lo = 0, hi = areas.length - 1; while (lo < hi) { const m = (lo + hi) >> 1; if (areas[m] < r) lo = m + 1; else hi = m; }
    A.fromBufferAttribute(P, at(lo * 3)); B.fromBufferAttribute(P, at(lo * 3 + 1)); C.fromBufferAttribute(P, at(lo * 3 + 2));
    let u = rnd(), v = rnd(); if (u + v > 1) { u = 1 - u; v = 1 - v; }
    const p = A.clone().add(B.clone().sub(A).multiplyScalar(u)).add(C.clone().sub(A).multiplyScalar(v)), out = p.clone().sub(ctr).normalize();
    const N = out.clone().add(new THREE.Vector3(rnd() - .5, rnd() - .5, rnd() - .5).multiplyScalar(.9)).normalize();
    p.addScaledVector(out, (rnd() - .2) * sz * .45);
    const T = new THREE.Vector3(0, 1, 0).cross(N); if (T.lengthSq() < 1e-4) T.set(1, 0, 0); T.normalize(); const Bt = N.clone().cross(T), w = sz * (.7 + rnd() * .6), rot = rnd() * Math.PI * 2;
    const t1 = T.clone().multiplyScalar(Math.cos(rot)).addScaledVector(Bt, Math.sin(rot)).multiplyScalar(w / 2), t2 = N.clone().cross(t1);
    const b = pos.length / 3;
    for (const [i, j] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { pos.push(p.x + t1.x * i + t2.x * j, p.y + t1.y * i + t2.y * j, p.z + t1.z * i + t2.z * j); uv.push((i + 1) / 2, (j + 1) / 2); nor.push(out.x, out.y, out.z); }
    ind.push(b, b + 1, b + 2, b, b + 2, b + 3);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(ind); return g;
}

// A crown's own mesh, its facets smoothed away (the cards give its edge).
export function smoothCrown(geo, keepUv) {
  const g = new THREE.BufferGeometry(), plain = (A) => { const out = new Float32Array(A.count * A.itemSize); for (let i = 0; i < A.count; i++) for (let k = 0; k < A.itemSize; k++) out[i * A.itemSize + k] = A.getComponent(i, k); return new THREE.BufferAttribute(out, A.itemSize); };   // meshopt leaves them interleaved and quantised
  g.setAttribute('position', plain(geo.attributes.position)); if (keepUv && geo.attributes.uv) g.setAttribute('uv', plain(geo.attributes.uv)); if (geo.index) g.setIndex([...geo.index.array]);
  const m = mergeVertices(g, 1e-3); m.computeBoundingSphere(); const c = m.boundingSphere.center, P = m.attributes.position;      // drawn in a little, so the leaves make its edge
  for (let i = 0; i < P.count; i++) P.setXYZ(i, c.x + (P.getX(i) - c.x) * .88, c.y + (P.getY(i) - c.y) * .88, c.z + (P.getZ(i) - c.z) * .88);
  m.computeVertexNormals(); return m;
}

// Grass round the visitor: tufts of blades on a 64 m square that wraps with the camera, so the blades stay where they
// grew as one walks and the field never ends. A mask drawn from above keeps them on the lawn. They sway.
export function makeGrass(renderer, outdoor, coarse) {
  const lawn = [], cover = []; outdoor.traverse((o) => { if (!o.isMesh) return; const n = o.material.name; if (n === 'lawn') lawn.push(o); else if (['drive', 'water', 'wh_white', 'ext_dark', 'lit_glass'].includes(n) || /fountain|north_/.test(o.name)) cover.push(o); });
  if (!lawn.length) return null;
  const box = new THREE.Box3(); lawn.forEach((o) => box.expandByObject(o)); const y0 = box.max.y;
  // the mask: the lawn white, everything that lies on it black, seen from above
  const W = 1024, H = Math.round(W * (box.max.z - box.min.z) / (box.max.x - box.min.x)), rt = new THREE.WebGLRenderTarget(W, H), ms = new THREE.Scene();
  const white = new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide }), black = new THREE.MeshBasicMaterial({ color: 0x000000, side: THREE.DoubleSide });
  for (const o of lawn) { const m = new THREE.Mesh(o.geometry, white); o.updateWorldMatrix(true, false); m.matrixAutoUpdate = false; m.matrix.copy(o.matrixWorld); ms.add(m); }
  for (const o of cover) { const m = new THREE.Mesh(o.geometry, black); o.updateWorldMatrix(true, false); m.matrixAutoUpdate = false; m.matrix.copy(o.matrixWorld).premultiply(new THREE.Matrix4().makeTranslation(0, 50, 0)); ms.add(m); }
  const oc = new THREE.OrthographicCamera(box.min.x, box.max.x, -box.min.z, -box.max.z, .1, 400); oc.position.set(0, 200, 0); oc.up.set(0, 0, -1); oc.lookAt(0, 0, 0);
  const prev = renderer.getRenderTarget(), cc = renderer.getClearColor(new THREE.Color()), ca = renderer.getClearAlpha();
  renderer.setRenderTarget(rt); renderer.setClearColor(0x000000, 1); renderer.clear(); renderer.render(ms, oc); renderer.setRenderTarget(prev); renderer.setClearColor(cc, ca);
  // one tuft: four bent blades, each a tapering strip of three segments
  const pos = [], h = [], ind = [];
  for (let b = 0; b < 5; b++) {
    const a = b * Math.PI / 4 + .3, ca = Math.cos(a), sa = Math.sin(a), lean = .05 + b * .02, w = .007, base = pos.length / 3, ox = Math.cos(a * 3.1) * .05, oz = Math.sin(a * 2.3) * .05;
    for (let k = 0; k <= 3; k++) { const t = k / 3, ww = w * (1 - t * .85), y = t, bend = lean * t * t; for (const sgn of [-1, 1]) { pos.push(ox + ca * ww * sgn + sa * bend, y, oz + sa * ww * sgn - ca * bend); h.push(t); } }
    for (let k = 0; k < 3; k++) { const q = base + k * 2; ind.push(q, q + 1, q + 3, q, q + 3, q + 2); }
  }
  // a phone: a smaller patch of grass round the eye, as dense
  const N = coarse ? 11000 : 48000, R = coarse ? 15 : 19, g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('aH', new THREE.Float32BufferAttribute(h, 1)); g.setIndex(ind); g.instanceCount = N;
  const off = new Float32Array(N * 4); let s = 3; const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < N; i++) { off[i * 4] = (rnd() - .5) * 2 * R; off[i * 4 + 1] = (rnd() - .5) * 2 * R; off[i * 4 + 2] = rnd() * 6.283; off[i * 4 + 3] = .07 + rnd() * .13; }
  g.setAttribute('aOff', new THREE.InstancedBufferAttribute(off, 4));
  const uni = { uCam: { value: new THREE.Vector2() }, uTime: { value: 0 }, uMask: { value: rt.texture }, uBox: { value: new THREE.Vector4(box.min.x, -box.max.z, box.max.x, -box.min.z) }, uY: { value: y0 } };
  const mat = new THREE.MeshStandardMaterial({ color: 0x2a4c12, roughness: 1, side: THREE.DoubleSide, envMapIntensity: 0 });
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, uni);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>
      attribute float aH; attribute vec4 aOff; uniform vec2 uCam; uniform float uTime, uY; uniform sampler2D uMask; uniform vec4 uBox; varying float vH;`)
      .replace('#include <beginnormal_vertex>', 'vec3 objectNormal = vec3(0., 1., 0.);')
      .replace('#include <begin_vertex>', `
      vec2 wp = uCam + mod(aOff.xy - uCam + ${R.toFixed(1)}, ${(2 * R).toFixed(1)}) - ${R.toFixed(1)};       // where this tuft grows, in plan (x, y)
      vec2 mu = (wp - uBox.xy) / (uBox.zw - uBox.xy); float on = texture2D(uMask, vec2(mu.x, mu.y)).r * step(0., mu.x) * step(mu.x, 1.) * step(0., mu.y) * step(mu.y, 1.);
      float far = length(wp - uCam), fade = 1. - smoothstep(${(R * .55).toFixed(1)}, ${(R * .95).toFixed(1)}, far);
      float sc = aOff.w * on * fade * (.8 + .4 * fract(sin(dot(wp, vec2(12.9898, 78.233))) * 43758.5));
      float c = cos(aOff.z), s = sin(aOff.z); vec3 p = vec3(position.x * c - position.z * s, position.y, position.x * s + position.z * c) * vec3(1., sc, 1.) * (sc > 0. ? 1. : 0.);
      float gust = sin(uTime * 1.6 + wp.x * .35 + wp.y * .22) * .6 + sin(uTime * 2.7 + wp.x * .9) * .25;
      p.x += gust * .06 * aH * aH; p.z += gust * .03 * aH * aH;
      vec3 transformed = vec3(wp.x + p.x, uY + p.y, -wp.y + p.z); vH = aH;`)
      .replace('#include <project_vertex>', 'vec4 mvPosition = viewMatrix * vec4(transformed, 1.); gl_Position = projectionMatrix * mvPosition;')
      .replace('#include <worldpos_vertex>', '');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vH;').replace('#include <color_fragment>', 'diffuseColor.rgb *= mix(vec3(.17, .3, .07), vec3(.44, .66, .15), vH);')
      .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.directSpecular *= .08; reflectedLight.indirectSpecular *= 0.;')
      .replace('#include <normal_fragment_begin>', THREE.ShaderChunk.normal_fragment_begin.replace(/normal \*= faceDirection;/g, ''));      // a blade is lit from the sky on both faces: unflipped, or half the lawn speckles; and no sheen, which greys blades seen edge-on
  };
  mat.customProgramCacheKey = () => 'grass';
  const mesh = new THREE.Mesh(g, mat); mesh.frustumCulled = false;
  return { mesh, update(t, cam) { uni.uTime.value = t; uni.uCam.value.set(cam.position.x, -cam.position.z); } };
}

// The glow round a lamp, as the eye sees it in a damp night: a soft disc that always faces the viewer.
export function haloSprite(color, size) {
  if (!haloSprite.tex) { const S = 128, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d'), gr = g.createRadialGradient(S / 2, S / 2, 0, S / 2, S / 2, S / 2);
    gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(.12, 'rgba(255,255,255,.55)'); gr.addColorStop(.4, 'rgba(255,255,255,.12)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, S, S); haloSprite.tex = new THREE.CanvasTexture(c); }
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: haloSprite.tex, color, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: .55 })); sp.scale.setScalar(size); return sp;
}

// ------------------------------------------------------------------ the trees (blender/trees.py)
// One clock for the wind in every crown and frond.
export const WIND = { value: 0 };
const OBJ_VARY = 'varying vec3 vObj; varying vec3 vObjN;';
const swayGLSL = (amp, flutter) => `
  { float hh = max(position.y, 0.); vec3 ip = vec3(0.);
    #ifdef USE_INSTANCING
      ip = instanceMatrix[3].xyz;
    #endif
    float ph = dot(ip, vec3(.37, 0., .53)), g = sin(uWind * .7 + ph) * .6 + sin(uWind * 1.9 + ph * 1.7) * .4;
    transformed.x += g * ${amp.toFixed(4)} * hh * hh; transformed.z += g * ${(amp * .6).toFixed(4)} * hh * hh;
    transformed += normal * sin(uWind * 5.3 + dot(position, vec3(3.1, 1.7, 2.3))) * ${flutter.toFixed(4)} * min(hh, 1.); }`;
function treeShader(mat, key, { sway = 0, flutter = 0, vert = '', frag = '', color = '', keepFace = true } = {}) {
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.uWind = WIND;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>\nuniform float uWind; ${OBJ_VARY}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\nvObj = position; vObjN = normal;${sway ? swayGLSL(sway, flutter) : ''}${vert}`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\n${OBJ_VARY}\n${NOISE}`).replace('#include <color_fragment>', `#include <color_fragment>\n${color}`)
      .replace('#include <map_fragment>', frag || '#include <map_fragment>');
    if (!keepFace) sh.fragmentShader = sh.fragmentShader.replace('#include <normal_fragment_begin>', THREE.ShaderChunk.normal_fragment_begin.replace(/normal \*= faceDirection;/g, '').replace(/bitangent \*= faceDirection;/g, '').replace(/tangent \*= faceDirection;/g, ''));
  };
  mat.customProgramCacheKey = () => 'tree-' + key; mat.needsUpdate = true;
}

// A crown's leaf cards: the atlas, cut out; lit as one rounded mass (normals out of the crown) and moving in the wind.
export function foliage(mat, atlas) {
  mat.map = atlas; mat.alphaTest = .45; mat.alphaToCoverage = true; mat.side = THREE.DoubleSide; mat.roughness = .78; mat.metalness = 0; mat.envMapIntensity = .5;
  treeShader(mat, 'foliage', { sway: .0035, flutter: .03, keepFace: false,
    color: 'diffuseColor.rgb *= .78 + .44 * fbm(vObj * .9, 2);' });
}
export function crownNormals(geo) {      // per geometry: each normal leans out from the crown's middle
  geo.computeBoundingBox(); const c = geo.boundingBox.getCenter(new THREE.Vector3()), P = geo.attributes.position, N = geo.attributes.normal, out = new Float32Array(P.count * 3), v = new THREE.Vector3(), f = new THREE.Vector3();
  for (let i = 0; i < P.count; i++) {
    v.set(P.getX(i) - c.x, (P.getY(i) - c.y) * 1.5, P.getZ(i) - c.z).normalize(); if (N) { f.set(N.getX(i), N.getY(i), N.getZ(i)); if (f.dot(v) < 0) f.negate(); v.multiplyScalar(.8).addScaledVector(f, .2).normalize(); }
    v.y = v.y * .8 + .2; v.normalize(); out.set([v.x, v.y, v.z], i * 3);
  }
  geo.setAttribute('normal', new THREE.BufferAttribute(out, 3));
}
// The mass of leaves behind the cards: dark, and swaying with them.
// The mass of leaves behind the cards: the same leaves, deeper in and in shadow, so a gap shows foliage, not a ball.
export function canopyShade(mat, atlas) {
  mat.map = atlas; mat.color.setRGB(1, 1, 1); mat.roughness = 1; mat.metalness = 0; mat.envMapIntensity = 0;
  treeShader(mat, 'shade', { sway: .0035, frag: `vec3 bw = pow(abs(normalize(vObjN)), vec3(3.)); bw /= bw.x + bw.y + bw.z; vec3 q = vObj * 2.8;
    vec2 qa = q.zy, qb = q.xz, qc = q.xy;
    #define LEAF(u) textureGrad(map, fract(u) * vec2(.5), dFdx(u) * .5, dFdy(u) * .5)      // the fine leaflets' quarter (glTF's v runs downward)
    vec4 lt = LEAF(qa) * bw.x + LEAF(qb) * bw.y + LEAF(qc) * bw.z;
    float sh = .3 + .28 * n3(vObj * 2.3);                            // leaves nearer the surface catch more light
    vec3 lc = vec3(dot(lt.rgb, vec3(.3, .59, .11))) * vec3(.62, 1., .5);  // green, whatever the leaf: deep in a crown the colours are gone
    diffuseColor.rgb = mix(vec3(.026, .052, .02), lc * sh, smoothstep(.05, .45, lt.a));
    float rim = abs(dot(normalize(vNormal), normalize(vViewPosition)));   // toward its outline the mass frays into leaves: no clean edge to give the ball away
    if (rim < .72 && lt.a < smoothstep(.08, .72, rim) + .22 * n3(vObj * 7.)) discard;` });
}

// Bark, wrapped by projecting along the three axes of the tree's own space.
export function bark(mat, diff, nor, tint = [.62, .56, .5]) {
  mat.map = diff; mat.color = new THREE.Color(...tint); mat.roughness = .95; mat.metalness = 0; mat.envMapIntensity = .4;
  treeShader(mat, 'bark', { sway: .0012, frag: `vec3 bw = pow(abs(normalize(vObjN)), vec3(4.)); bw /= bw.x + bw.y + bw.z; vec3 q = vObj * vec3(1.6, .55, 1.6);
    vec4 bt = texture2D(map, q.zy) * bw.x + texture2D(map, q.xz) * bw.y + texture2D(map, q.xy) * bw.z; diffuseColor *= bt;` });
}
// A palm's stem: rings where the old leaves were, fibre between, a little paler toward the head.
export function palmTrunk(mat, rings = 6.5, ringDark = .55) {
  mat.roughness = .9; mat.metalness = 0; mat.envMapIntensity = .4;
  treeShader(mat, 'palm' + rings, { sway: .0012, color: `float ry = vObj.y * ${rings.toFixed(2)} + n3(vObj * vec3(6., .5, 6.)) * .35, rr = smoothstep(.78, .98, fract(ry));
    float fib = n3(vObj * vec3(38., 3., 38.)); diffuseColor.rgb *= mix(1., ${ringDark.toFixed(2)}, rr) * (.82 + .3 * fib) * (.9 + .12 * smoothstep(0., 6., vObj.y));` });
}
// Fronds and fans: paler at the tips, varied leaf to leaf; a fan's silver underside; all moving in the wind.
export function frond(mat, silverBack = false) {
  mat.side = THREE.DoubleSide; mat.roughness = .55; mat.metalness = 0; mat.envMapIntensity = .5;
  treeShader(mat, 'frond' + silverBack, { sway: .006, flutter: .012, color: `float rr = length(vObj.xz); diffuseColor.rgb *= (.75 + .5 * smoothstep(.3, 3., rr)) * (.85 + .3 * n3(vObj * 1.7));
    ${silverBack ? 'if (!gl_FrontFacing) diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.5, .56, .5), .7);' : ''}` });
}

// On a phone: keep every other leaf card. Cards share no vertices, so a card is a connected set of triangles,
// found again however the packer reordered them; the leafy inner mass fills what the missing cards leave.
export function thinCards(geo, keep = .5) {
  const I = geo.index; if (!I) return; const n = geo.attributes.position.count, par = new Int32Array(n).map((_, i) => i);
  const f = (a) => { while (par[a] !== a) a = par[a] = par[par[a]]; return a; }, u = (a, b) => { a = f(a); b = f(b); if (a !== b) par[a] = b; };
  for (let t = 0; t < I.count; t += 3) { u(I.getX(t), I.getX(t + 1)); u(I.getX(t), I.getX(t + 2)); }
  const out = [];
  for (let t = 0; t < I.count; t += 3) { const h = Math.imul(f(I.getX(t)), 2654435761) >>> 0; if ((h % 1000) / 1000 < keep) out.push(I.getX(t), I.getX(t + 1), I.getX(t + 2)); }
  geo.setIndex(out);
}
