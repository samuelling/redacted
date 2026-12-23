// How much of the open each corner of a thing sees past the thing itself: the inside of a bucket, the underside of a seat.  selfao in.bin out.bin [rays]
//  in : u32 nm; meshes nm*{ u32 nv, nt; f32 reach; P nv*3f; N nv*3f; T nt*3u }      out: nv bytes each, 255 wide open
#include <embree4/rtcore.h>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <thread>
#include <vector>
template <class X> static void rd(FILE* f, X* p, size_t n) { if (n && fread(p, sizeof(X), n, f) != n) { fprintf(stderr, "short\n"); exit(2); } }
struct M { uint32_t nv, nt; float reach; std::vector<float> P, N; std::vector<uint32_t> T; std::vector<uint8_t> O; };
int main(int c, char** a) {
  FILE* f = fopen(a[1], "rb"); uint32_t n; rd(f, &n, 1); std::vector<M> L(n); int rays = c > 3 ? atoi(a[3]) : 96;
  for (auto& m : L) { rd(f, &m.nv, 1); rd(f, &m.nt, 1); rd(f, &m.reach, 1); m.P.resize(m.nv * 3); m.N.resize(m.nv * 3); m.T.resize(m.nt * 3); m.O.resize(m.nv); rd(f, m.P.data(), m.P.size()); rd(f, m.N.data(), m.N.size()); rd(f, m.T.data(), m.T.size()); } fclose(f);
  RTCDevice dev = rtcNewDevice("threads=1"); std::atomic<uint32_t> nx{0};
  auto job = [&]() { while (true) { uint32_t i = nx++; if (i >= n) return; M& m = L[i]; RTCScene s = rtcNewScene(dev); RTCGeometry g = rtcNewGeometry(dev, RTC_GEOMETRY_TYPE_TRIANGLE);
      float* v = (float*)rtcSetNewGeometryBuffer(g, RTC_BUFFER_TYPE_VERTEX, 0, RTC_FORMAT_FLOAT3, 12, m.nv); for (size_t k = 0; k < m.P.size(); k++) v[k] = m.P[k]; uint32_t* t = (uint32_t*)rtcSetNewGeometryBuffer(g, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT3, 12, m.nt); for (size_t k = 0; k < m.T.size(); k++) t[k] = m.T[k];
      rtcCommitGeometry(g); rtcAttachGeometry(s, g); rtcReleaseGeometry(g); rtcCommitScene(s); uint64_t q = i * 7919ull + 88172645463325252ull; auto rnd = [&]() { q ^= q << 13; q ^= q >> 7; q ^= q << 17; return (q >> 40) / 16777216.f; }; const float e = m.reach * .012f;
      for (uint32_t j = 0; j < m.nv; j++) { float nxx = m.N[j * 3], ny = m.N[j * 3 + 1], nz = m.N[j * 3 + 2], sg = nz >= 0 ? 1.f : -1.f, A = -1 / (sg + nz), C = nxx * ny * A, tx = 1 + sg * nxx * nxx * A, ty = sg * C, tz = -sg * nxx, bx = C, by = sg + ny * ny * A, bz = -ny; float open = 0;
        for (int k = 0; k < rays; k++) { float u = (k + rnd()) / rays, w = 6.2831853f * rnd(), r = std::sqrt(u), z = std::sqrt(1 - u), x = r * std::cos(w), y = r * std::sin(w); RTCRayHit h; h.ray.org_x = m.P[j * 3] + nxx * e; h.ray.org_y = m.P[j * 3 + 1] + ny * e; h.ray.org_z = m.P[j * 3 + 2] + nz * e; h.ray.dir_x = tx * x + bx * y + nxx * z; h.ray.dir_y = ty * x + by * y + ny * z; h.ray.dir_z = tz * x + bz * y + nz * z; h.ray.tnear = 0; h.ray.tfar = m.reach; h.ray.time = 0; h.ray.mask = -1; h.ray.flags = 0; h.hit.geomID = RTC_INVALID_GEOMETRY_ID; h.hit.instID[0] = RTC_INVALID_GEOMETRY_ID; rtcIntersect1(s, &h); if (h.hit.geomID == RTC_INVALID_GEOMETRY_ID) open += 1; else { float d = h.ray.tfar / m.reach; open += d * d * .7f; } }
        open /= rays; open = open / (1 - .45f * (1 - open)); m.O[j] = (uint8_t)std::lround(std::fmin(1.f, .12f + .88f * open) * 255); }          // light also comes back off the thing's own sides
      rtcReleaseScene(s); } };
  std::thread A(job), B(job); A.join(); B.join(); f = fopen(a[2], "wb"); for (auto& m : L) fwrite(m.O.data(), 1, m.O.size(), f); fclose(f); return 0; }
