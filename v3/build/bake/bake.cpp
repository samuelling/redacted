// REDACTED v3: the light. A lightmapper and probe baker over Embree, denoised with OIDN.
//
//   bake scene.bin outdir [key=value ...]
//
// For every receiver it gathers the light arriving from everywhere in the room: lamps (sampled directly), glowing
// surfaces, sky, and up to `bounces` bounces off the coloured things around it. Three kinds of receiver:
//   lightmap texels   irradiance on the surface (rgb) and the direction it mostly comes from (xyz)
//   vertices          the same, stored per vertex: for mouldings, chandeliers, anything finely modelled
//   instances, probes first-order spherical harmonics (12 floats): for the thousands of loose things, and for a grid in the air
// cspp=N: also how bright it is at the eight corners of every loose thing; whole=1: all twelve numbers there (inst96.f32). groups=1: red, green and blue are three sets of lamps.
// The scene file is written by build/lib/scene.py.
#include <embree4/rtcore.h>
#include <OpenImageDenoise/oidn.hpp>
#include <omp.h>
#include <algorithm>
#include <cfloat>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <string>
#include <vector>
using std::vector; using std::max; using std::min; using std::string;

struct V { float x, y, z; V(float a = 0) : x(a), y(a), z(a) {} V(float a, float b, float c) : x(a), y(b), z(c) {} };
static inline V operator+(V a, V b) { return V(a.x + b.x, a.y + b.y, a.z + b.z); }
static inline V operator-(V a, V b) { return V(a.x - b.x, a.y - b.y, a.z - b.z); }
static inline V operator*(V a, V b) { return V(a.x * b.x, a.y * b.y, a.z * b.z); }
static inline V operator*(V a, float s) { return V(a.x * s, a.y * s, a.z * s); }
static inline V& operator+=(V& a, V b) { a = a + b; return a; }
static inline float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline V cross(V a, V b) { return V(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
static inline float len(V a) { return sqrtf(dot(a, a)); }
static inline V norm(V a) { float l = len(a); return l > 1e-20f ? a * (1 / l) : V(0, 0, 1); }
static inline float lum(V a) { return .2126f * a.x + .7152f * a.y + .0722f * a.z; }
static inline float maxc(V a) { return max(a.x, max(a.y, a.z)); }

struct Rng { uint64_t s; Rng(uint64_t a, uint64_t b) { s = a * 0x9E3779B97F4A7C15ull ^ (b + 0x632BE59BD9B4E019ull) * 0xD1342543DE82EF95ull; next(); next(); }
  uint32_t next() { s = s * 6364136223846793005ull + 1442695040888963407ull; uint32_t x = (uint32_t)(((s >> 18) ^ s) >> 27), r = (uint32_t)(s >> 59); return (x >> r) | (x << ((-r) & 31)); }
  float f() { return (next() >> 8) * (1.f / 16777216.f); } };

struct Mat { V albedo, emit; float trans; uint32_t flags; };            // flags: 1 lets lamplight through (shades, glass)  2 its glow is not counted when hit (a lamp stands for it)  4 only lit, never blocks
struct Mesh { uint32_t nv, nt; vector<V> P, N; vector<float> uv; vector<uint32_t> I; vector<uint16_t> M; RTCScene sc = nullptr; uint32_t block = 1; };
struct Inst { uint32_t mesh, mode, lm, tag; float m[12], st[4]; float nm[9]; };   // mode 0 only blocks and bounces, 1 lightmap, 2 vertices, 3 instance
struct Light { uint32_t type; V p, d, u, v, c; float r, c0, c1, range; };          // 0 sphere, 1 spot, 2 rect (p centre, u v half edges, d normal), 3 sun
struct Grid { V o, s; uint32_t n[3]; };
static vector<Mat> mats; static vector<Mesh> meshes; static vector<Inst> insts; static vector<Light> lights; static vector<Grid> grids; static vector<std::pair<uint32_t, uint32_t>> atlases;
static V skyTop, skyHor, skyGnd; static RTCDevice dev; static RTCScene top; static int BOUNCES = 4; static float CLAMP = 40, EPS = 1e-3f;

template <class T> static T rd(FILE* f) { T t; if (fread(&t, sizeof(T), 1, f) != 1) { fprintf(stderr, "short read\n"); exit(2); } return t; }
template <class T> static void rdv(FILE* f, vector<T>& v, size_t n) { v.resize(n); if (n && fread(v.data(), sizeof(T), n, f) != n) { fprintf(stderr, "short read\n"); exit(2); } }
static V rv(FILE* f) { float a[3]; if (fread(a, 4, 3, f) != 3) exit(2); return V(a[0], a[1], a[2]); }
static inline V xfp(const float* m, V p) { return V(m[0] * p.x + m[1] * p.y + m[2] * p.z + m[3], m[4] * p.x + m[5] * p.y + m[6] * p.z + m[7], m[8] * p.x + m[9] * p.y + m[10] * p.z + m[11]); }
static inline V xfn(const float* n, V p) { return norm(V(n[0] * p.x + n[1] * p.y + n[2] * p.z, n[3] * p.x + n[4] * p.y + n[5] * p.z, n[6] * p.x + n[7] * p.y + n[8] * p.z)); }

static void load(const char* fn) {
  FILE* f = fopen(fn, "rb"); if (!f) { perror(fn); exit(1); } uint32_t magic = rd<uint32_t>(f); if (magic != 0x44455233) { fprintf(stderr, "not a scene\n"); exit(1); }
  uint32_t n = rd<uint32_t>(f); mats.resize(n); for (auto& m : mats) { m.albedo = rv(f); m.emit = rv(f); m.trans = rd<float>(f); m.flags = rd<uint32_t>(f); }
  n = rd<uint32_t>(f); meshes.resize(n);
  for (auto& m : meshes) { m.nv = rd<uint32_t>(f); m.nt = rd<uint32_t>(f); uint32_t has = rd<uint32_t>(f); rdv(f, m.P, m.nv); rdv(f, m.N, m.nv); if (has & 1) rdv(f, m.uv, m.nv * 2); rdv(f, m.I, m.nt * 3); rdv(f, m.M, m.nt); if (m.nt & 1) rd<uint16_t>(f); }
  n = rd<uint32_t>(f); insts.resize(n);
  for (auto& i : insts) { i.mesh = rd<uint32_t>(f); i.mode = rd<uint32_t>(f); i.lm = rd<uint32_t>(f); i.tag = rd<uint32_t>(f); if (fread(i.m, 4, 12, f) != 12 || fread(i.st, 4, 4, f) != 4) exit(2);
    const float* m = i.m; V a(m[0], m[4], m[8]), b(m[1], m[5], m[9]), c(m[2], m[6], m[10]); V x = cross(b, c), y = cross(c, a), z = cross(a, b); float det = dot(a, x); float s = det < 0 ? -1.f : 1.f;     // normals: the cofactor matrix
    float q[9] = { x.x * s, y.x * s, z.x * s, x.y * s, y.y * s, z.y * s, x.z * s, y.z * s, z.z * s }; memcpy(i.nm, q, sizeof q); }
  n = rd<uint32_t>(f); lights.resize(n); for (auto& l : lights) { l.type = rd<uint32_t>(f); l.p = rv(f); l.d = rv(f); l.u = rv(f); l.v = rv(f); l.c = rv(f); l.r = rd<float>(f); l.c0 = rd<float>(f); l.c1 = rd<float>(f); l.range = rd<float>(f); }
  skyTop = rv(f); skyHor = rv(f); skyGnd = rv(f);
  n = rd<uint32_t>(f); atlases.resize(n); for (auto& a : atlases) { a.first = rd<uint32_t>(f); a.second = rd<uint32_t>(f); }
  n = rd<uint32_t>(f); grids.resize(n); for (auto& g : grids) { g.o = rv(f); g.s = rv(f); for (int k = 0; k < 3; k++) g.n[k] = rd<uint32_t>(f); }
  fclose(f);
}

// Masks: 1 blocks and is seen by gathering rays; 2 blocks lamplight.
static void build() {
  dev = rtcNewDevice("threads=2"); top = rtcNewScene(dev); size_t tris = 0;
  for (auto& m : meshes) {
    m.sc = rtcNewScene(dev); vector<uint32_t> A, B; for (uint32_t t = 0; t < m.nt; t++) ((mats[m.M[t]].flags & 5) ? B : A).push_back(t);
    for (int k = 0; k < 2; k++) { auto& L = k ? B : A; if (L.empty()) continue; RTCGeometry g = rtcNewGeometry(dev, RTC_GEOMETRY_TYPE_TRIANGLE);
      float* p = (float*)rtcSetNewGeometryBuffer(g, RTC_BUFFER_TYPE_VERTEX, 0, RTC_FORMAT_FLOAT3, 12, m.nv); memcpy(p, m.P.data(), m.nv * 12ull);
      uint32_t* ix = (uint32_t*)rtcSetNewGeometryBuffer(g, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT3, 12, L.size()); for (size_t t = 0; t < L.size(); t++) memcpy(ix + 3 * t, &m.I[3 * L[t]], 12);
      uint32_t mask = k ? 1u : 3u; if (k) { bool ghost = true; for (auto t : L) if (!(mats[m.M[t]].flags & 4)) ghost = false; if (ghost) mask = 4u; }
      rtcSetGeometryMask(g, mask); rtcSetGeometryBuildQuality(g, RTC_BUILD_QUALITY_HIGH); uint32_t* map = new uint32_t[L.size()]; memcpy(map, L.data(), L.size() * 4); rtcSetGeometryUserData(g, map); rtcCommitGeometry(g); rtcAttachGeometry(m.sc, g); rtcReleaseGeometry(g); }
    rtcCommitScene(m.sc); }
  for (size_t i = 0; i < insts.size(); i++) { RTCGeometry g = rtcNewGeometry(dev, RTC_GEOMETRY_TYPE_INSTANCE); rtcSetGeometryInstancedScene(g, meshes[insts[i].mesh].sc); rtcSetGeometryTransform(g, 0, RTC_FORMAT_FLOAT3X4_ROW_MAJOR, insts[i].m); rtcSetGeometryMask(g, 0xffffffff); rtcCommitGeometry(g); rtcAttachGeometryByID(top, g, (unsigned)i); rtcReleaseGeometry(g); tris += meshes[insts[i].mesh].nt; }
  rtcSetSceneBuildQuality(top, RTC_BUILD_QUALITY_HIGH); rtcCommitScene(top); fprintf(stderr, "%zu meshes, %zu instances, %.2fM triangles, %zu lamps\n", meshes.size(), insts.size(), tris * 1e-6, lights.size());
}

struct Hit { V p, ng, ns; const Mat* m; bool back; float t; uint32_t inst; };
static inline bool trace(V o, V d, float tn, float tf, Hit& h, uint32_t skip = 0xffffffff) {
  for (int tries = 0; tries < 6; tries++) {
    RTCRayHit r; r.ray.org_x = o.x; r.ray.org_y = o.y; r.ray.org_z = o.z; r.ray.dir_x = d.x; r.ray.dir_y = d.y; r.ray.dir_z = d.z; r.ray.tnear = tn; r.ray.tfar = tf; r.ray.time = 0; r.ray.mask = 1; r.ray.flags = 0; r.hit.geomID = RTC_INVALID_GEOMETRY_ID; r.hit.instID[0] = RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(top, &r, nullptr); if (r.hit.geomID == RTC_INVALID_GEOMETRY_ID) return false;
    uint32_t ii = r.hit.instID[0]; if (ii == skip) { tn = r.ray.tfar + 1e-3f; continue; }
    const Inst& in = insts[ii]; const Mesh& m = meshes[in.mesh]; uint32_t* map = (uint32_t*)rtcGetGeometryUserDataFromScene(m.sc, r.hit.geomID); uint32_t t = map[r.hit.primID]; const uint32_t* I = &m.I[3 * t]; float u = r.hit.u, v = r.hit.v;
    h.t = r.ray.tfar; h.p = o + d * h.t; h.ng = xfn(in.nm, V(r.hit.Ng_x, r.hit.Ng_y, r.hit.Ng_z)); h.ns = xfn(in.nm, m.N[I[0]] * (1 - u - v) + m.N[I[1]] * u + m.N[I[2]] * v); if (dot(h.ng, h.ns) < 0) h.ng = h.ng * -1.f;
    h.back = dot(h.ng, d) > 0; h.m = &mats[m.M[t]]; h.inst = ii; return true;
  }
  return false;
}
static inline bool blocked(V o, V d, float tf, uint32_t skip = 0xffffffff) {
  if (skip != 0xffffffff) { float tn = EPS; for (int k = 0; k < 24; k++) { RTCRayHit r; r.ray.org_x = o.x; r.ray.org_y = o.y; r.ray.org_z = o.z; r.ray.dir_x = d.x; r.ray.dir_y = d.y; r.ray.dir_z = d.z; r.ray.tnear = tn; r.ray.tfar = tf; r.ray.time = 0; r.ray.mask = 2; r.ray.flags = 0; r.hit.geomID = RTC_INVALID_GEOMETRY_ID; r.hit.instID[0] = RTC_INVALID_GEOMETRY_ID; rtcIntersect1(top, &r, nullptr); if (r.hit.geomID == RTC_INVALID_GEOMETRY_ID) return false; if (r.hit.instID[0] != skip) return true; tn = r.ray.tfar + 5e-4f; } return false; }          // a thing does not stand in its own light: it is asked from its middle
  RTCRay r; r.org_x = o.x; r.org_y = o.y; r.org_z = o.z; r.dir_x = d.x; r.dir_y = d.y; r.dir_z = d.z; r.tnear = EPS; r.tfar = tf; r.time = 0; r.mask = 2; r.flags = 0; rtcOccluded1(top, &r, nullptr); return r.tfar < 0; }

static vector<uint32_t> suns;
static inline void basis(V n, V& t, V& b) { float s = n.z >= 0 ? 1.f : -1.f, a = -1 / (s + n.z), c = n.x * n.y * a; t = V(1 + s * n.x * n.x * a, s * c, -s * n.x); b = V(c, s + n.y * n.y * a, -n.y); }
static inline V sphereDir(Rng& r) { float z = 1 - 2 * r.f(), a = 6.2831853f * r.f(), s = sqrtf(max(0.f, 1 - z * z)); return V(s * cosf(a), s * sinf(a), z); }

// What each lamp would give this very point if nothing stood between: by that share it is tried. (It used to go by lists, one for each cell of a
// coarse grid. In a place a hundred metres wide a cell is ten metres across; a lamp within reach of it counted as if one stood in it, and the
// rest were hardly ever tried: walls came out dark with a few white specks, each of which held all the light the others lacked.)
// All of them at once, eight at a time, so nothing in here may branch.
static struct Lamps { int n = 0, m = 0; vector<uint32_t> id, rid; vector<float> px, py, pz, e, r2, R, ir, dx, dy, dz, c1, ic, qx, qy, qz, qe, qa, qR, qi, ex, ey, ez; } LP;
static void buildLamps() {
  for (uint32_t i = 0; i < lights.size(); i++) { const Light& l = lights[i]; float w = lum(l.c), ir = l.range > 0 ? 1 / (l.range * l.range) : 0;
    if (l.type == 3) suns.push_back(i);
    else if (l.type == 2) { float A = 4 * len(cross(l.u, l.v)); LP.rid.push_back(i); LP.qx.push_back(l.p.x); LP.qy.push_back(l.p.y); LP.qz.push_back(l.p.z); LP.qe.push_back(w * A); LP.qa.push_back(A * .3f); LP.qR.push_back(len(l.u) + len(l.v)); LP.qi.push_back(ir); LP.ex.push_back(l.d.x); LP.ey.push_back(l.d.y); LP.ez.push_back(l.d.z); }
    else { bool sp = l.type == 1; LP.id.push_back(i); LP.px.push_back(l.p.x); LP.py.push_back(l.p.y); LP.pz.push_back(l.p.z); LP.e.push_back(w); LP.r2.push_back(max(l.r * l.r, 1e-4f)); LP.R.push_back(l.r); LP.ir.push_back(ir); LP.dx.push_back(sp ? l.d.x : 0); LP.dy.push_back(sp ? l.d.y : 0); LP.dz.push_back(sp ? l.d.z : 0); LP.c1.push_back(sp ? l.c1 : -10.f); LP.ic.push_back(sp ? 1 / max(1e-4f, l.c0 - l.c1) : 1.f); } }
  LP.n = LP.id.size(); LP.m = LP.rid.size(); if (LP.n + LP.m > 512) { fprintf(stderr, "too many lamps\n"); exit(1); }
}
static inline float shares(V p, const V* nn, float* __restrict w) {
  const V n = nn ? *nn : V(0); const float all = nn ? 0.f : 1.f; const int N = LP.n, M = LP.m; float t = 0;
  { const float *px = LP.px.data(), *py = LP.py.data(), *pz = LP.pz.data(), *e = LP.e.data(), *r2 = LP.r2.data(), *R = LP.R.data(), *ir = LP.ir.data(), *dx = LP.dx.data(), *dy = LP.dy.data(), *dz = LP.dz.data(), *c1 = LP.c1.data(), *ic = LP.ic.data();
#pragma omp simd reduction(+:t)
    for (int i = 0; i < N; i++) { float x = px[i] - p.x, y = py[i] - p.y, z = pz[i] - p.z, d2 = x * x + y * y + z * z + 1e-12f, q = 1 / sqrtf(d2); x *= q; y *= q; z *= q; float s = -(x * dx[i] + y * dy[i] + z * dz[i]); s = min(1.f, max(0.f, (s - c1[i]) * ic[i])); float k = d2 * ir[i]; k = max(0.f, 1 - k * k); float c = x * n.x + y * n.y + z * n.z, h = max(0.f, c + min(1.f, R[i] * q)), f = max(c, .25f * h) * (h > 0 ? 1.f : 0.f) + all; w[i] = e[i] / max(d2, r2[i]) * s * s * (3 - 2 * s) * k * k * f; t += w[i]; } }
  { const float *px = LP.qx.data(), *py = LP.qy.data(), *pz = LP.qz.data(), *e = LP.qe.data(), *a = LP.qa.data(), *R = LP.qR.data(), *ir = LP.qi.data(), *dx = LP.ex.data(), *dy = LP.ey.data(), *dz = LP.ez.data(); float* __restrict v = w + N;
#pragma omp simd reduction(+:t)
    for (int i = 0; i < M; i++) { float x = px[i] - p.x, y = py[i] - p.y, z = pz[i] - p.z, d2 = x * x + y * y + z * z + 1e-12f, q = 1 / sqrtf(d2); x *= q; y *= q; z *= q; float s = -(x * dx[i] + y * dy[i] + z * dz[i]); float c = x * n.x + y * n.y + z * n.z, h = max(0.f, c + min(1.f, R[i] * q)), f = max(c, .25f * h) * (h > 0 ? 1.f : 0.f) + all; v[i] = (s > 0 ? 1.f : 0.f) * (d2 * ir[i] < 1 ? 1.f : 0.f) * max(s, .1f) * e[i] / max(d2, a[i]) * f; t += v[i]; } }
  return t;
}
static inline size_t choose(const float* w, float t, float u) { u *= t; const int K = LP.n + LP.m; int last = 0; for (int j = 0; j < K; j++) { if (w[j] <= 0) continue; last = j; if (u < w[j]) return j; u -= w[j]; } return last; }
static inline const Light& lampOf(size_t j) { return lights[(int)j < LP.n ? LP.id[j] : LP.rid[j - LP.n]]; }

// One lamp sampled from p: the direction to it, and the radiance times solid angle that arrives (before any cosine), zero if hidden.
static inline V lampSample(const Light& l, V p, Rng& r, V& wi, uint32_t skip = 0xffffffff, float near2 = 0) {
  if (l.type == 3) { V t, b; basis(l.d * -1.f, t, b); float a = 6.2831853f * r.f(), q = sqrtf(r.f()) * l.r; wi = norm(l.d * -1.f + t * (q * cosf(a)) + b * (q * sinf(a))); return blocked(p + wi * EPS, wi, 1e4f, skip) ? V(0) : l.c; }
  if (l.type == 2) { V q = l.p + l.u * (2 * r.f() - 1) + l.v * (2 * r.f() - 1), d = q - p; float d2 = dot(d, d), dd = sqrtf(d2); wi = d * (1 / dd); float c = -dot(wi, l.d); if (c <= 0) return V(0); float A = 4 * len(cross(l.u, l.v)); if (blocked(p, wi, dd - 2 * EPS, skip)) return V(0); return l.c * (c * A / max(d2, 1e-3f)); }
  V d = l.p - p; float d2 = dot(d, d), dd = sqrtf(d2); V to = d * (1 / max(dd, 1e-6f));
  V q = l.p + sphereDir(r) * l.r; V e = q - p; float ed = len(e); wi = e * (1 / max(ed, 1e-6f)); float att = 1 / max(d2, max(l.r * l.r, max(near2, 1e-4f)));
  if (l.type == 1) { float c = -dot(to, l.d); if (c <= l.c1) return V(0); float s = min(1.f, (c - l.c1) / max(1e-4f, l.c0 - l.c1)); att *= s * s * (3 - 2 * s); }
  if (l.range > 0) { float k = d2 / (l.range * l.range); k = max(0.f, 1 - k * k); att *= k * k; }
  if (att <= 0) return V(0); return blocked(p, wi, max(ed - 2 * EPS, EPS), skip) ? V(0) : l.c * att;
}
static inline V sky(V d) { return d.z > 0 ? skyHor + (skyTop - skyHor) * powf(d.z, .5f) : skyHor + (skyGnd - skyHor) * powf(-d.z, .35f); }

// Light leaving the surface a ray meets, back along the ray.
static V radiance(V o, V d, Rng& r, uint32_t skip, float tmin) {
  V L(0), T(1); bool spec = true;
  for (int b = 0; b <= BOUNCES; b++) {
    Hit h; if (!trace(o, d, b ? EPS : tmin, 1e6f, h, b ? 0xffffffff : skip)) { L += T * sky(d); break; }
    if (maxc(h.m->emit) > 0 && !(h.m->flags & 2)) L += T * h.m->emit;
    if (b == BOUNCES) break;
    V n = h.back ? h.ns * -1.f : h.ns, ng = h.back ? h.ng * -1.f : h.ng; if (dot(n, d) > 0) n = ng;
    if (h.m->trans > 0 && r.f() < h.m->trans) { n = n * -1.f; ng = ng * -1.f; }           // paper, curtains, shades: the light comes out of the far side
    V p = h.p + ng * EPS, a = h.m->albedo; if (maxc(a) <= .003f) break;
    float w[512], all = shares(p, &n, w); if (all > 0) { size_t k = choose(w, all, r.f()); V wi; V e = lampSample(lampOf(k), p, r, wi); float c = dot(n, wi); if (c > 0) L += T * a * e * (c * all / (3.14159265f * w[k])); }
    for (uint32_t s : suns) { V wi; V e = lampSample(lights[s], p, r, wi); float c = dot(n, wi); if (c > 0) L += T * a * e * (c / 3.14159265f); }
    T = T * a; if (b > 1) { float q = min(.95f, maxc(T)); if (r.f() >= q) break; T = T * (1 / q); }
    V t, bt; basis(n, t, bt); float u1 = r.f(), u2 = 6.2831853f * r.f(), s = sqrtf(u1); d = norm(t * (s * cosf(u2)) + bt * (s * sinf(u2)) + n * sqrtf(max(0.f, 1 - u1))); if (dot(d, ng) <= 0) break; o = p;
  }
  float m = maxc(L); if (m > CLAMP) L = L * (CLAMP / m); return L;
}

struct Rec { V e; V d; float l0; };           // irradiance / pi (so a white surface shows it as is), direction of its light, mean radiance
static Rec gather(V p, V n, V ng, int spp, Rng& r) {
  Rec o; o.e = V(0); o.d = V(0); o.l0 = 0; V t, b; basis(n, t, b); V q = p + ng * EPS; int S = max(1, (int)sqrtf((float)spp)), cnt = S * S;
  for (int k = 0; k < cnt; k++) {
    float u1 = ((k % S) + r.f()) / S, u2 = 6.2831853f * ((k / S) + r.f()) / S, s = sqrtf(u1), c = sqrtf(max(0.f, 1 - u1)); V d = t * (s * cosf(u2)) + b * (s * sinf(u2)) + n * c; if (dot(d, ng) <= .001f) continue;
    V L = radiance(q, d, r, 0xffffffff, EPS); o.e += L; float w = lum(L) / max(c, .12f); o.d += d * w; o.l0 += w; }
  o.e = o.e * (1.f / cnt); o.d = o.d * (1.f / cnt); o.l0 /= cnt;
  // lamps seen from here, every strong candidate in turn
  int nl = max(8, cnt / 4);
  float W[512], all = shares(q, &n, W); if (all > 0) { V e(0), dd(0); float l0 = 0; for (int k = 0; k < nl; k++) { size_t j = choose(W, all, (k + r.f()) / nl); V wi; V E = lampSample(lampOf(j), q, r, wi); float c = dot(n, wi); if (c <= 0 || dot(ng, wi) <= 0) continue; float iw = all / W[j]; e += E * (c * iw); float w = lum(E) * iw; dd += wi * w; l0 += w; }
    float k = 1.f / (nl * 3.14159265f); o.e += e * k; o.d += dd * k; o.l0 += l0 * k; }
  for (uint32_t s : suns) { V e(0), dd(0); float l0 = 0; int ns = 8; for (int k = 0; k < ns; k++) { V wi; V E = lampSample(lights[s], q, r, wi); float c = dot(n, wi); if (c <= 0) continue; e += E * c; dd += wi * lum(E); l0 += lum(E); } float k = 1.f / (ns * 3.14159265f); o.e += e * k; o.d += dd * k; o.l0 += l0 * k; }
  return o;
}
// First-order harmonics round a point: [mean rgb, x rgb, y rgb, z rgb], scaled so mean is irradiance / pi for an even field.
// near2: a lamp inside a thing (a flame on a candlestick) lights it from no nearer than its own half breadth.
static bool gatherSH(V p, int spp, Rng& r, uint32_t skip, float start, float* out, float near2 = 0) {
  for (int k = 0; k < 12; k++) out[k] = 0; int back = 0, S = max(1, (int)sqrtf((float)spp)), cnt = S * S;
  auto add = [&](V d, V L) { const float c[3] = { L.x, L.y, L.z }; for (int k = 0; k < 3; k++) { out[k] += c[k]; out[3 + k] += c[k] * d.x; out[6 + k] += c[k] * d.y; out[9 + k] += c[k] * d.z; } };
  for (int k = 0; k < cnt; k++) { float z = 1 - 2 * ((k % S) + r.f()) / S, a = 6.2831853f * ((k / S) + r.f()) / S, s = sqrtf(max(0.f, 1 - z * z)); V d(s * cosf(a), s * sinf(a), z); if (skip == 0xffffffff && (k & 7) == 0) { Hit h; if (trace(p, d, start, 1e6f, h) && h.back && h.m->trans <= 0 && !(h.m->flags & 5)) back++; } add(d, radiance(p, d, r, skip, start)); }
  for (int k = 0; k < 12; k++) out[k] /= cnt; int nl = max(16, cnt / 3); float q[12]; memcpy(q, out, sizeof q);
  float W[512], all = shares(p, nullptr, W); if (all > 0) { for (int k = 0; k < 12; k++) out[k] = 0; for (int k = 0; k < nl; k++) { size_t j = choose(W, all, (k + r.f()) / nl); V wi; V E = lampSample(lampOf(j), p, r, wi, skip, near2); add(wi, E * (all / W[j])); } for (int k = 0; k < 12; k++) q[k] += out[k] / (nl * 4 * 3.14159265f); }
  for (uint32_t s : suns) { for (int k = 0; k < 12; k++) out[k] = 0; for (int k = 0; k < 8; k++) { V wi; V E = lampSample(lights[s], p, r, wi, skip); add(wi, E); } for (int k = 0; k < 12; k++) q[k] += out[k] / (8 * 4 * 3.14159265f); }
  memcpy(out, q, sizeof q); return back * 8 < cnt / 4;
}

static void denoise(vector<float>& img, int w, int h, bool directional, oidn::DeviceRef& od) {
  oidn::BufferRef buf = od.newBuffer(img.size() * 4); memcpy(buf.getData(), img.data(), img.size() * 4); oidn::FilterRef f = od.newFilter("RTLightmap"); f.setImage("color", buf, oidn::Format::Float3, w, h); f.setImage("output", buf, oidn::Format::Float3, w, h); if (directional) f.set("directional", true); f.set("maxMemoryMB", 1500); f.commit(); f.execute(); const char* e; if (od.getError(e) != oidn::Error::None) fprintf(stderr, "oidn: %s\n", e); memcpy(img.data(), buf.getData(), img.size() * 4);
}
static void dilate(vector<float>& a, vector<uint8_t>& cov, int w, int h, int rounds) {
  for (int k = 0; k < rounds; k++) { vector<uint8_t> c2 = cov; vector<float> b = a; bool any = false;
#pragma omp parallel for
    for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) { size_t i = (size_t)y * w + x; if (cov[i]) continue; float s[3] = { 0, 0, 0 }; int n = 0; for (int dy = -1; dy <= 1; dy++) for (int dx = -1; dx <= 1; dx++) { int X = x + dx, Y = y + dy; if (X < 0 || Y < 0 || X >= w || Y >= h) continue; size_t j = (size_t)Y * w + X; if (!cov[j]) continue; n++; for (int c = 0; c < 3; c++) s[c] += a[3 * j + c]; } if (n) { for (int c = 0; c < 3; c++) b[3 * i + c] = s[c] / n; c2[i] = 1; any = true; } }
    a.swap(b); cov.swap(c2); if (!any) break; }
}
static void save(const string& fn, const void* p, size_t n) { FILE* f = fopen(fn.c_str(), "wb"); if (!f) { perror(fn.c_str()); exit(1); } fwrite(p, 1, n, f); fclose(f); }

int main(int argc, char** argv) {
  std::map<string, string> K; for (int i = 3; i < argc; i++) { string s = argv[i]; size_t e = s.find('='); if (e != string::npos) K[s.substr(0, e)] = s.substr(e + 1); }
  auto num = [&](const char* k, float d) { return K.count(k) ? (float)atof(K[k].c_str()) : d; }; int spp = (int)num("spp", 64), vspp = (int)num("vspp", 256), ispp = (int)num("ispp", 576), pspp = (int)num("pspp", 1024), cspp = (int)num("cspp", 0); const bool groups = num("groups", 0) > 0, whole = num("whole", 0) > 0; BOUNCES = (int)num("bounces", 4); CLAMP = num("clamp", 40); bool dn = num("denoise", 1) > 0; string out = argv[2]; omp_set_num_threads((int)num("threads", 2));
  load(argv[1]); if (groups) for (auto& m : mats) m.albedo = V(lum(m.albedo));          // red, green and blue are three sets of lamps here, not colours: the viewer mixes them
  build(); buildLamps(); double t0 = omp_get_wtime(); oidn::DeviceRef od; if (dn && !atlases.empty()) { od = oidn::newDevice(oidn::DeviceType::CPU); od.commit(); }
  // lightmaps
  for (size_t A = 0; A < atlases.size(); A++) {
    int W = atlases[A].first, H = atlases[A].second; size_t N = (size_t)W * H; struct Tx { V p, n, g; float r; }; vector<Tx> tx(N); vector<uint8_t> cov(N, 0); vector<float> best(N, 1e9f);
    for (auto& in : insts) { if (in.mode != 1 || in.lm != A) continue; const Mesh& m = meshes[in.mesh]; if (m.uv.empty()) continue;
#pragma omp parallel for schedule(dynamic, 256)
      for (uint32_t t = 0; t < m.nt; t++) { const uint32_t* I = &m.I[3 * t]; float u[3], v[3]; V P[3], Nn[3]; for (int k = 0; k < 3; k++) { u[k] = (m.uv[2 * I[k]] * in.st[0] + in.st[2]) * W; v[k] = (m.uv[2 * I[k] + 1] * in.st[1] + in.st[3]) * H; P[k] = xfp(in.m, m.P[I[k]]); Nn[k] = xfn(in.nm, m.N[I[k]]); }
        float ar = (u[1] - u[0]) * (v[2] - v[0]) - (u[2] - u[0]) * (v[1] - v[0]); if (fabsf(ar) < 1e-9f) continue; V gn = norm(cross(P[1] - P[0], P[2] - P[0])); if (dot(gn, Nn[0] + Nn[1] + Nn[2]) < 0) gn = gn * -1.f; float wA = len(cross(P[1] - P[0], P[2] - P[0])), tr = sqrtf(wA / fabsf(ar));
        int x0 = max(0, (int)floorf(min(u[0], min(u[1], u[2])) - .8f)), x1 = min(W - 1, (int)ceilf(max(u[0], max(u[1], u[2])) + .8f)), y0 = max(0, (int)floorf(min(v[0], min(v[1], v[2])) - .8f)), y1 = min(H - 1, (int)ceilf(max(v[0], max(v[1], v[2])) + .8f));
        for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) { float px = x + .5f, py = y + .5f; float b1 = ((px - u[0]) * (v[2] - v[0]) - (u[2] - u[0]) * (py - v[0])) / ar, b2 = ((u[1] - u[0]) * (py - v[0]) - (px - u[0]) * (v[1] - v[0])) / ar, b0 = 1 - b1 - b2; float d = 0;
          if (b0 < 0 || b1 < 0 || b2 < 0) { float bx = 1e9f, B1 = 0, B2 = 0; for (int e = 0; e < 3; e++) { int a = e, b = (e + 1) % 3; float ex = u[b] - u[a], ey = v[b] - v[a], L = ex * ex + ey * ey, s = L > 1e-12f ? ((px - u[a]) * ex + (py - v[a]) * ey) / L : 0; s = max(0.f, min(1.f, s)); float dx = u[a] + s * ex - px, dy = v[a] + s * ey - py, q = dx * dx + dy * dy; if (q < bx) { bx = q; float w[3] = { 0, 0, 0 }; w[a] = 1 - s; w[b] = s; B1 = w[1]; B2 = w[2]; } } d = sqrtf(bx); if (d > .75f) continue; b1 = B1; b2 = B2; b0 = 1 - b1 - b2; }
          size_t i = (size_t)y * W + x; if (cov[i] && best[i] <= d) continue; best[i] = d; cov[i] = 1; Tx q; q.p = P[0] * b0 + P[1] * b1 + P[2] * b2; q.n = norm(Nn[0] * b0 + Nn[1] * b1 + Nn[2] * b2); q.g = gn; q.r = tr; tx[i] = q; } } }
    size_t used = 0; for (auto c : cov) used += c; vector<float> E(N * 3, 0.f), D(N * 3, 0.f); long done = 0;
    // narrow strips give the denoiser little to go on, so they get more rays
    vector<uint8_t> more(N, 1); { const int R = 7;
#pragma omp parallel for schedule(dynamic, 8)
      for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { size_t i = (size_t)y * W + x; if (!cov[i]) continue; int c = 0; const Tx& q = tx[i]; for (int dy = -R; dy <= R; dy++) for (int dx = -R; dx <= R; dx++) { int X = x + dx, Y = y + dy; if (X < 0 || Y < 0 || X >= W || Y >= H) continue; size_t j = (size_t)Y * W + X; if (!cov[j]) continue; V e = tx[j].p - q.p; if (dot(tx[j].g, q.g) > .9f && dot(e, e) < 400 * q.r * q.r) c++; } float f = c / float((2 * R + 1) * (2 * R + 1)); more[i] = (uint8_t)max(1.f, min(4.f, .62f / max(f, .01f))); } }
    double cost = 0; for (size_t i = 0; i < N; i++) if (cov[i]) cost += more[i]; if (used) fprintf(stderr, "  %.2f x the rays\n", cost / used);
#pragma omp parallel for schedule(dynamic, 4)
    for (int y = 0; y < H; y++) { Rng r(y + 1, A * 7919 + 17);
      for (int x = 0; x < W; x++) { size_t i = (size_t)y * W + x; if (!cov[i]) continue; Tx& q = tx[i]; V p = q.p, t, b; basis(q.g, t, b);
        for (int k = 0; k < 8; k++) { float a = k * .7853982f; V d = t * cosf(a) + b * sinf(a); Hit h; if (trace(p + q.g * EPS, d, 1e-5f, q.r * 1.1f, h) && h.back && !(h.m->flags & 5) && h.m->trans <= 0) { p = h.p + d * (2 * EPS) + q.g * EPS; break; } }      // a texel's middle can lie inside the next wall: step out through it
        Rec o = gather(p, q.n, q.g, spp * more[i], r); E[3 * i] = o.e.x; E[3 * i + 1] = o.e.y; E[3 * i + 2] = o.e.z; V dd = o.l0 > 1e-9f ? o.d * (1 / o.l0) : V(0); D[3 * i] = dd.x; D[3 * i + 1] = dd.y; D[3 * i + 2] = dd.z; }
#pragma omp atomic
      done++; if (omp_get_thread_num() == 0 && y % 64 == 0) fprintf(stderr, "\r  atlas %zu  %ld/%d rows  %.0fs   ", A, done, H, omp_get_wtime() - t0); }
    // round each piece the empty texels take a sample from somewhere near on that piece, so that its grain looks like grain and not like a pattern
    { vector<int> near(N, -1); for (size_t i = 0; i < N; i++) if (cov[i]) near[i] = (int)i; for (int k = 0; k < 20; k++) { vector<int> b = near;
#pragma omp parallel for
        for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { size_t i = (size_t)y * W + x; if (near[i] >= 0) continue; float bd = 1e9f; for (int dy = -1; dy <= 1; dy++) for (int dx = -1; dx <= 1; dx++) { int X = x + dx, Y = y + dy; if (X < 0 || Y < 0 || X >= W || Y >= H) continue; int j = near[(size_t)Y * W + X]; if (j < 0) continue; float ex = x - j % W, ey = y - j / W, d = ex * ex + ey * ey; if (d < bd) { bd = d; b[i] = j; } } }
        near.swap(b); }
      vector<float> E2 = E, D2 = D;
#pragma omp parallel for
      for (int y = 0; y < H; y++) { Rng r(y * 31 + 5, 90001 + A); for (int x = 0; x < W; x++) { size_t i = (size_t)y * W + x; if (cov[i] || near[i] < 0) continue; int j = near[i], cx = j % W, cy = j / W; size_t pick = j; for (int t = 0; t < 14; t++) { int X = cx + (int)floorf((r.f() - .5f) * 11.99f), Y = cy + (int)floorf((r.f() - .5f) * 11.99f); if (X < 0 || Y < 0 || X >= W || Y >= H) continue; size_t q = (size_t)Y * W + X; if (!cov[q] || dot(tx[q].g, tx[j].g) < .9f) continue; V e = tx[q].p - tx[j].p; if (dot(e, e) > 144 * tx[j].r * tx[j].r) continue; pick = q; break; } for (int c = 0; c < 3; c++) { E2[3 * i + c] = E[3 * pick + c]; D2[3 * i + c] = D[3 * pick + c]; } } }
      E.swap(E2); D.swap(D2); }
    vector<uint8_t> c2;
    if (dn) { if (groups) for (int c = 0; c < 3; c++) { vector<float> q(E.size()); bool any = false; for (size_t i = 0; i < N; i++) { q[3 * i] = q[3 * i + 1] = q[3 * i + 2] = E[3 * i + c]; any |= q[3 * i] > 0; } if (!any) continue; denoise(q, W, H, false, od); for (size_t i = 0; i < N; i++) E[3 * i + c] = q[3 * i]; } else denoise(E, W, H, false, od); denoise(D, W, H, true, od); c2 = cov; for (size_t i = 0; i < N; i++) if (!cov[i]) E[3 * i] = E[3 * i + 1] = E[3 * i + 2] = D[3 * i] = D[3 * i + 1] = D[3 * i + 2] = 0; dilate(E, c2, W, H, 16); c2 = cov; dilate(D, c2, W, H, 16); }
    save(out + "/lm" + std::to_string(A) + ".E.f32", E.data(), E.size() * 4); save(out + "/lm" + std::to_string(A) + ".D.f32", D.data(), D.size() * 4); save(out + "/lm" + std::to_string(A) + ".cov", cov.data(), cov.size());
    fprintf(stderr, "\r  atlas %zu %dx%d  %.0f%% used  %.0fs              \n", A, W, H, 100.0 * used / N, omp_get_wtime() - t0);
  }
  // vertices
  { size_t total = 0; for (auto& in : insts) if (in.mode == 2) total += meshes[in.mesh].nv; if (total) { vector<float> R(total * 6); size_t off = 0;
      for (size_t ii = 0; ii < insts.size(); ii++) { auto& in = insts[ii]; if (in.mode != 2) continue; const Mesh& m = meshes[in.mesh]; vector<V> gn(m.nv, V(0)); for (uint32_t t = 0; t < m.nt; t++) { const uint32_t* I = &m.I[3 * t]; V g = cross(m.P[I[1]] - m.P[I[0]], m.P[I[2]] - m.P[I[0]]); for (int k = 0; k < 3; k++) gn[I[k]] += g; }
#pragma omp parallel for schedule(dynamic, 64)
        for (uint32_t v = 0; v < m.nv; v++) { Rng r(v + 1, ii * 104729 + 5); V n = xfn(in.nm, m.N[v]), g = xfn(in.nm, gn[v]); if (dot(n, g) < 0) g = n; Rec o = gather(xfp(in.m, m.P[v]) + n * (2 * EPS), n, g, vspp, r); float* q = &R[(off + v) * 6]; q[0] = o.e.x; q[1] = o.e.y; q[2] = o.e.z; V d = o.l0 > 1e-9f ? o.d * (1 / o.l0) : V(0); q[3] = d.x; q[4] = d.y; q[5] = d.z; }
        off += m.nv; }
      save(out + "/vertex.f32", R.data(), R.size() * 4); fprintf(stderr, "  %zu vertices  %.0fs\n", total, omp_get_wtime() - t0); } }
  // instances
  { vector<uint32_t> L; for (size_t i = 0; i < insts.size(); i++) if (insts[i].mode == 3) L.push_back(i); if (!L.empty()) { vector<float> R(L.size() * 12), G(cspp ? L.size() * 8 : 0), Q(cspp && whole ? L.size() * 96 : 0);
#pragma omp parallel for schedule(dynamic, 16)
      for (long k = 0; k < (long)L.size(); k++) { const Inst& in = insts[L[k]]; const Mesh& m = meshes[in.mesh]; V lo(1e9f), hi(-1e9f); for (auto& p : m.P) { lo = V(min(lo.x, p.x), min(lo.y, p.y), min(lo.z, p.z)); hi = V(max(hi.x, p.x), max(hi.y, p.y), max(hi.z, p.z)); } Rng r(k + 1, 31337); V half = xfp(in.m, hi) - xfp(in.m, (lo + hi) * .5f); float near2 = dot(half, half) * .64f; gatherSH(xfp(in.m, (lo + hi) * .5f), ispp, r, L[k], EPS, &R[k * 12], near2);
        if (cspp) for (int c = 0; c < 8; c++) { float q[12]; V u((c & 1 ? .43f : -.43f) * (hi.x - lo.x), (c & 2 ? .43f : -.43f) * (hi.y - lo.y), (c & 4 ? .43f : -.43f) * (hi.z - lo.z)); gatherSH(xfp(in.m, (lo + hi) * .5f + u), cspp, r, L[k], EPS, q); G[k * 8 + c] = lum(V(q[0], q[1], q[2])); if (whole) memcpy(&Q[(k * 8 + c) * 12], q, sizeof q); } }
      if (cspp) save(out + "/inst8.f32", G.data(), G.size() * 4); if (cspp && whole) save(out + "/inst96.f32", Q.data(), Q.size() * 4);          // how bright it is at each corner of the thing: dark where others press on it
      save(out + "/inst.f32", R.data(), R.size() * 4); fprintf(stderr, "  %zu loose things  %.0fs\n", L.size(), omp_get_wtime() - t0); } }
  // probes
  for (size_t g = 0; g < grids.size(); g++) { const Grid& G = grids[g]; size_t n = (size_t)G.n[0] * G.n[1] * G.n[2]; vector<float> R(n * 12); vector<uint8_t> ok(n);
#pragma omp parallel for schedule(dynamic, 8)
    for (long k = 0; k < (long)n; k++) { int x = k % G.n[0], y = (k / G.n[0]) % G.n[1], z = k / (G.n[0] * G.n[1]); Rng r(k + 1, 271828 + g); ok[k] = gatherSH(G.o + V(x * G.s.x, y * G.s.y, z * G.s.z), pspp, r, 0xffffffff, 1e-4f, &R[k * 12]); }
    for (int pass = 0; pass < 12; pass++) { vector<uint8_t> o2 = ok; for (size_t k = 0; k < n; k++) if (!ok[k]) { int x = k % G.n[0], y = (k / G.n[0]) % G.n[1], z = k / (G.n[0] * G.n[1]); float s[12] = { 0 }; int c = 0; for (int dz = -1; dz <= 1; dz++) for (int dy = -1; dy <= 1; dy++) for (int dx = -1; dx <= 1; dx++) { int X = x + dx, Y = y + dy, Z = z + dz; if (X < 0 || Y < 0 || Z < 0 || X >= (int)G.n[0] || Y >= (int)G.n[1] || Z >= (int)G.n[2]) continue; size_t j = X + (size_t)G.n[0] * (Y + (size_t)G.n[1] * Z); if (!ok[j]) continue; c++; for (int q = 0; q < 12; q++) s[q] += R[j * 12 + q]; } if (c) { for (int q = 0; q < 12; q++) R[k * 12 + q] = s[q] / c; o2[k] = 1; } } ok.swap(o2); }
    save(out + "/probe" + std::to_string(g) + ".f32", R.data(), R.size() * 4); fprintf(stderr, "  %zu probes  %.0fs\n", n, omp_get_wtime() - t0); }
  return 0;
}
