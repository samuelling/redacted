// What the crosshair rests on. The depth of that one point on the screen says where it is; then the thing whose box holds the place.
import * as THREE from 'three';
const V = new THREE.Vector4(), M = new THREE.Matrix4(), buf = new Uint8Array(4);
const place = (b, cam, u, v) => { if (b[0] + b[1] + b[2] + b[3] > 1018) return null; const d = b[0] / 255 + b[1] / 65025 + b[2] / 16581375; V.set(u * 2 - 1, v * 2 - 1, d * 2 - 1, 1).applyMatrix4(cam); return new THREE.Vector3(V.x / V.w, V.y / V.w, V.z / V.w); };
export class Pick {
  constructor(post) { this.post = post; this.rt = new THREE.WebGLRenderTarget(1, 1, { depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); this.mat = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: 'void main(){ gl_Position = vec4(vec2((gl_VertexID << 1) & 2, gl_VertexID & 2) * 2. - 1., 0., 1.); }', fragmentShader: 'precision highp float; uniform highp sampler2D tDepth; uniform vec2 uAt; out vec4 o; void main(){ float d = textureLod(tDepth, uAt, 0.).r; if (d >= 1.) { o = vec4(1.); return; } vec3 e = fract(d * vec3(1., 255., 65025.)); e.xy -= e.yz / 255.; o = vec4(e, 0.); }', uniforms: { tDepth: { value: null }, uAt: { value: new THREE.Vector2() } }, depthTest: false, depthWrite: false }); this.busy = false; }
  read(u, v) { const { post, mat } = this; mat.uniforms.tDepth.value = post.main.depthTexture; mat.uniforms.uAt.value.set(u, v); post.draw(mat, this.rt); }
  // (soon() leaves its buffer bound while it waits, and a read into memory fails while one is: a click in those few milliseconds would open nothing)
  at(cam, u, v) { this.read(u, v); const gl = this.post.r.getContext(); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); this.post.r.readRenderTargetPixels(this.rt, 0, 0, 1, 1, buf); this.post.r.setRenderTarget(null); return place(buf, M.multiplyMatrices(cam.matrixWorld, cam.projectionMatrixInverse), u, v); }
  // the same without waiting for the card: the answer comes a frame or two later
  async soon(cam, u, v) { if (this.busy) return undefined; this.busy = true; try { this.read(u, v); this.post.r.setRenderTarget(null); const m = new THREE.Matrix4().multiplyMatrices(cam.matrixWorld, cam.projectionMatrixInverse), b = new Uint8Array(4); await this.post.r.readRenderTargetPixelsAsync(this.rt, 0, 0, 1, 1, b); return place(b, m, u, v); } catch (_) { return undefined; } finally { this.busy = false; } }
}
const bounds = L => { const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (const [q, p] of L) for (let i = 0; i < p.length; i += 3) for (let c = 0; c < 3; c++) { const v = q[c] + p[i + c] * q[3]; if (v < lo[c]) lo[c] = v; if (v > hi[c]) hi[c] = v; } return { lo, hi, v: Math.max(1e-7, (hi[0] - lo[0] + .004) * (hi[1] - lo[1] + .004) * (hi[2] - lo[2] + .004)), r: Math.max(...lo.map(Math.abs), ...hi.map(Math.abs)) * 1.74 }; };
const E = .022;          // how far off the surface a thing still counts
// an instance among the props of a zone: { name, i }
export function prop(z, P) {
  let best = null, size = 1e9; const X = z.X; if (!X) return null;
  for (const Q of z.props) { if (!Q.on) continue; const B = Q.box ||= bounds((Q.K.lods[Math.min(1, Q.K.lods.length - 1)] || Q.K.lods[0]).map(p => [p.q, z.A(p.p)]));
    for (let i = 0; i < Q.n; i++) { const o = (Q.base + i) * 16, dx = P.x - X[o + 3], dy = P.y - X[o + 7], dz = P.z - X[o + 11], s = X[o + 12], R = B.r * s + .05; if (dx > R || dx < -R || dy > R || dy < -R || dz > R || dz < -R) continue; let v = B.v, ok = true;
      for (let c = 0; c < 3 && ok; c++) { const a = X[o + c], b = X[o + 4 + c], g = X[o + 8 + c], l2 = a * a + b * b + g * g, t = (dx * a + dy * b + dz * g) / l2, e = E / Math.sqrt(l2); v *= Math.sqrt(l2); if (t < B.lo[c] - e || t > B.hi[c] + e) ok = false; }
      if (ok && v < size) { size = v; best = { name: Q.name, i, iid: Q.base + i, P: Q }; } } }
  return best;
}
// a thing in the pile: { k, i }
export function pile(h, P) {
  const { p, r, s, k, H } = h, q = H.q, st = h.q.phone ? 2 : 1; let best = null, size = 1e9; if (!p) return null;
  for (let i = 0; i < k.length; i += st) { const dx = P.x - q[0] - p[i * 3] * q[3], dy = P.y - q[1] - p[i * 3 + 1] * (q[4] || q[3]), dz = P.z - q[2] - p[i * 3 + 2] * (q[5] || q[3]); if (dx > 2.2 || dx < -2.2 || dy > 2.2 || dy < -2.2 || dz > 2.2 || dz < -2.2) continue; const K = h.kinds[k[i]], B = K.box ||= bounds([[K.lods[K.lods.length - 1].q, K.lods[K.lods.length - 1].p]]), sc = s[i] / 4096, R = B.r * sc + .05; if (dx * dx + dy * dy + dz * dz > R * R) continue;
    let a = r[i * 4], b = r[i * 4 + 1], c = r[i * 4 + 2], o = r[i * 4 + 3]; const l = 1 / Math.hypot(a, b, c, o); a *= l; b *= l; c *= l; o *= l; const L = [(1 - 2 * (b * b + c * c)) * dx + 2 * (a * b + o * c) * dy + 2 * (a * c - o * b) * dz, 2 * (a * b - o * c) * dx + (1 - 2 * (a * a + c * c)) * dy + 2 * (b * c + o * a) * dz, 2 * (a * c + o * b) * dx + 2 * (b * c - o * a) * dy + (1 - 2 * (a * a + b * b)) * dz], e = E * 1.6; let ok = true; for (let j = 0; j < 3; j++) if (L[j] < B.lo[j] * sc - e || L[j] > B.hi[j] * sc + e) ok = false;
    const v = B.v * sc * sc * sc; if (ok && v < size) { size = v; best = { k: k[i], i }; } }
  return best;
}
// somebody
export function figure(crowd, P) { let best = null, d = .46; for (const f of crowd?.f || []) { if (f.off || P.z < f.z - .1 || P.z > f.z + 1.98 * f.k) continue; const e = Math.hypot(P.x - f.x, P.y - f.y); if (e < d) { d = e; best = f; } } return best; }
// which of the fixed shapes it is part of: the face it lies on, and so what it is made of
export function made(z, P, only) {
  let best = null, near = .012; const J = z.J, q = J.q, p0 = [P.x, P.y, P.z]; if (J.repeat) { const R = J.repeat, k = Math.floor(P.x / R.pitch); p0[0] = P.x - (k + .5) * R.pitch; p0[2] -= R.z; if (P.y < 0) { p0[0] = -p0[0]; p0[1] = -p0[1]; } }
  const grid = p0.map((v, c) => (v - q[c]) / q[3]);
  for (const o of z.meshes) { const c = o.userData, n = c.tag || c.mat; if (only && !only(c)) continue; if (p0[0] < c.lo[0] - .02 || p0[1] < c.lo[1] - .02 || p0[2] < c.lo[2] - .02 || p0[0] > c.hi[0] + .02 || p0[1] > c.hi[1] + .02 || p0[2] > c.hi[2] + .02) continue;
    const { array: V_, itemSize: w_ } = o.geometry.attributes.position, I = o.geometry.index.array, st = w_ === 3 ? 1 : q[3], [x, y, w] = w_ === 3 ? p0 : grid, e = .012 / st;          // three numbers: metres; four: steps of the place's grid
    for (let i = 0; i < I.length; i += 3) { const a = I[i] * w_, b = I[i + 1] * w_, g = I[i + 2] * w_, ax = V_[a], bx = V_[b], cx = V_[g]; if ((ax > x + e && bx > x + e && cx > x + e) || (ax < x - e && bx < x - e && cx < x - e)) continue; const ay = V_[a + 1], by = V_[b + 1], cy = V_[g + 1]; if ((ay > y + e && by > y + e && cy > y + e) || (ay < y - e && by < y - e && cy < y - e)) continue; const az = V_[a + 2], bz = V_[b + 2], cz = V_[g + 2]; if ((az > w + e && bz > w + e && cz > w + e) || (az < w - e && bz < w - e && cz < w - e)) continue;
      const ux = bx - ax, uy = by - ay, uz = bz - az, vx = cx - ax, vy = cy - ay, vz = cz - az; let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = Math.hypot(nx, ny, nz); if (l < 1e-9) continue; nx /= l; ny /= l; nz /= l; const h = (x - ax) * nx + (y - ay) * ny + (w - az) * nz; if (Math.abs(h) * st > near) continue; const px = x - h * nx - ax, py = y - h * ny - ay, pz = w - h * nz - az, uu = ux * ux + uy * uy + uz * uz, uv = ux * vx + uy * vy + uz * vz, vv = vx * vx + vy * vy + vz * vz, pu = px * ux + py * uy + pz * uz, pv = px * vx + py * vy + pz * vz, D = uu * vv - uv * uv, s = (pu * vv - pv * uv) / D, t = (pv * uu - pu * uv) / D; if (s < -.02 || t < -.02 || s + t > 1.02) continue; near = Math.abs(h) * st; best = c; } }
  return best;
}
