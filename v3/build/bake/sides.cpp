// Which side of each triangle a visitor sees.  sides in.bin out.bin
//  in : u32 nt, ne, ns; T nt*9f; eyes ne*3f       out: nt * { u32 front, back }
#include <embree4/rtcore.h>
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <cstdint>
#include <thread>
#include <atomic>
template <class X> static void rd(FILE* f, X* p, size_t n) { if (n && fread(p, sizeof(X), n, f) != n) { fprintf(stderr, "short\n"); exit(2); } }
int main(int, char** a) {
  FILE* f = fopen(a[1], "rb"); uint32_t h[3]; rd(f, h, 3); std::vector<float> T(h[0] * 9), E(h[1] * 3); rd(f, T.data(), T.size()); rd(f, E.data(), E.size()); fclose(f); RTCDevice dev = rtcNewDevice("threads=2"); RTCScene sc = rtcNewScene(dev); RTCGeometry g = rtcNewGeometry(dev, RTC_GEOMETRY_TYPE_TRIANGLE); float* v = (float*)rtcSetNewGeometryBuffer(g, RTC_BUFFER_TYPE_VERTEX, 0, RTC_FORMAT_FLOAT3, 12, h[0] * 3); uint32_t* t = (uint32_t*)rtcSetNewGeometryBuffer(g, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT3, 12, h[0]); for (size_t i = 0; i < T.size(); i++) v[i] = T[i]; for (uint32_t i = 0; i < h[0] * 3; i++) t[i] = i; rtcCommitGeometry(g); rtcAttachGeometry(sc, g); rtcReleaseGeometry(g); rtcCommitScene(sc);
  std::vector<std::atomic<uint32_t>> F(h[0]), B(h[0]); std::atomic<uint32_t> nx{0}; auto job = [&]() { while (true) { uint32_t e = nx++; if (e >= h[1]) return; uint64_t s = e * 7919ull + 88172645463325252ull; auto rnd = [&]() { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return (s >> 40) / 16777216.f; }; const float* O = &E[e * 3];
    for (uint32_t i = 0; i < h[0]; i++) for (uint32_t k = 0; k < h[2]; k++) { const float* q = &T[i * 9]; float u = rnd(), w = rnd(); if (u + w > 1) { u = 1 - u; w = 1 - w; } u = .02f + .94f * u; w = .02f + .94f * w; if (u + w > .98f) { u *= .5f; w *= .5f; } float P[3], d[3], l = 0; for (int c = 0; c < 3; c++) { P[c] = q[c] * (1 - u - w) + q[3 + c] * u + q[6 + c] * w; d[c] = P[c] - O[c]; l += d[c] * d[c]; } l = sqrtf(l); RTCRayHit r; r.ray.org_x = O[0]; r.ray.org_y = O[1]; r.ray.org_z = O[2]; r.ray.dir_x = d[0] / l; r.ray.dir_y = d[1] / l; r.ray.dir_z = d[2] / l; r.ray.tnear = .01f; r.ray.tfar = l + .004f; r.ray.mask = -1; r.ray.flags = 0; r.ray.time = 0; r.hit.geomID = RTC_INVALID_GEOMETRY_ID; rtcIntersect1(sc, &r, nullptr); if (r.hit.geomID == RTC_INVALID_GEOMETRY_ID || r.ray.tfar < l - .012f) continue; float ex[3], ey[3]; for (int c = 0; c < 3; c++) { ex[c] = q[3 + c] - q[c]; ey[c] = q[6 + c] - q[c]; } float n[3] = {ex[1] * ey[2] - ex[2] * ey[1], ex[2] * ey[0] - ex[0] * ey[2], ex[0] * ey[1] - ex[1] * ey[0]}; (n[0] * d[0] + n[1] * d[1] + n[2] * d[2] < 0 ? F : B)[i]++; } } };
  std::thread A(job), C(job); A.join(); C.join(); f = fopen(a[2], "wb"); for (uint32_t i = 0; i < h[0]; i++) { uint32_t o[2] = {F[i], B[i]}; fwrite(o, 4, 2, f); } fclose(f); return 0; }
