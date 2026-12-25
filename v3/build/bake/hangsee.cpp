// For the furniture that hangs in the East Room: what is over every place a cable is tied to, and which pieces can be seen from which part of the floor.
//   hangsee in out       (written and read by build/lib/hang.py)
#include <embree4/rtcore.h>
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <cstdint>
#include <algorithm>
#include <omp.h>
using std::vector; struct M { vector<float> P; vector<uint32_t> I; RTCScene s; };
static uint32_t u4(FILE* f) { uint32_t v; if (fread(&v, 4, 1, f) != 1) exit(1); return v; }
int main(int, char** a) {
  FILE* f = fopen(a[1], "rb"); uint32_t nm = u4(f), ni = u4(f), np = u4(f), nc = u4(f), ne = u4(f), nr = u4(f); vector<M> m(nm); RTCDevice d = rtcNewDevice("threads=2"); for (auto& q : m) { uint32_t nv = u4(f), nt = u4(f); q.P.resize(nv * 3); q.I.resize(nt * 3); if (fread(q.P.data(), 12, nv, f) != nv || fread(q.I.data(), 12, nt, f) != nt) return 1; q.s = rtcNewScene(d); RTCGeometry g = rtcNewGeometry(d, RTC_GEOMETRY_TYPE_TRIANGLE); std::copy(q.P.begin(), q.P.end(), (float*)rtcSetNewGeometryBuffer(g, RTC_BUFFER_TYPE_VERTEX, 0, RTC_FORMAT_FLOAT3, 12, nv)); std::copy(q.I.begin(), q.I.end(), (uint32_t*)rtcSetNewGeometryBuffer(g, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT3, 12, nt)); rtcCommitGeometry(g); rtcAttachGeometry(q.s, g); rtcCommitScene(q.s); }
  RTCScene top = rtcNewScene(d); for (uint32_t i = 0; i < ni; i++) { uint32_t k = u4(f); float p[3]; if (fread(p, 4, 3, f) != 3) return 1; RTCGeometry g = rtcNewGeometry(d, RTC_GEOMETRY_TYPE_INSTANCE); rtcSetGeometryInstancedScene(g, m[k].s); float t[12] = {1, 0, 0, p[0], 0, 1, 0, p[1], 0, 0, 1, p[2]}; rtcSetGeometryTransform(g, 0, RTC_FORMAT_FLOAT3X4_ROW_MAJOR, t); rtcCommitGeometry(g); rtcAttachGeometryByID(top, g, i); } rtcCommitScene(top);
  vector<float> P(np * 4), T(np); if (np && fread(P.data(), 16, np, f) != np) return 1; vector<int32_t> W(np); vector<float> E(size_t(nc) * ne * 3); if (nc && fread(E.data(), 12, size_t(nc) * ne, f) != size_t(nc) * ne) return 1; vector<float> G(size_t(nc) * 8); if (nc && fread(G.data(), 32, nc, f) != nc) return 1; fclose(f);          // P: x y z and the piece it belongs to; G: what a view from there has to pass (axis, at, two ranges), or axis < 0
  auto shoot = [&](float x, float y, float z, float dx, float dy, float dz, float& t) { RTCRayHit h; h.ray.org_x = x; h.ray.org_y = y; h.ray.org_z = z; h.ray.dir_x = dx; h.ray.dir_y = dy; h.ray.dir_z = dz; h.ray.tnear = 0; h.ray.tfar = 1e9f; h.ray.mask = -1; h.ray.flags = 0; h.ray.time = 0; h.hit.geomID = h.hit.instID[0] = RTC_INVALID_GEOMETRY_ID; rtcIntersect1(top, &h); t = h.ray.tfar; return h.hit.geomID == RTC_INVALID_GEOMETRY_ID ? -1 : (int)h.hit.instID[0]; };
#pragma omp parallel for schedule(dynamic, 64)
  for (long i = 0; i < (long)np; i++) { float z = P[i * 4 + 2] + .004f; int me = (int)P[i * 4 + 3]; for (int k = 0; k < 40; k++) { float t; int w = shoot(P[i * 4], P[i * 4 + 1], z, 0, 0, 1, t); if (w < 0) { T[i] = 1e9f; W[i] = -1; break; } if (w != me) { T[i] = z + t; W[i] = w; break; } z += t + 1e-4f; T[i] = 1e9f; W[i] = -1; } }
  vector<uint8_t> S(size_t(nc) * ni, 0);
#pragma omp parallel for schedule(dynamic, 1)
  for (long c = 0; c < (long)nc; c++) for (uint32_t e = 0; e < ne; e++) { const float* o = &E[(size_t(c) * ne + e) * 3]; const float* g = &G[c * 8]; uint32_t r = c * 7919 + e * 104729 + 17; auto rnd = [&]() { r ^= r << 13; r ^= r >> 17; r ^= r << 5; return (r >> 8) / 16777216.f; }; for (uint32_t k = 0; k < nr; k++) { float dx, dy, dz;
        if (g[0] >= 0) { float u = g[2] + (g[3] - g[2]) * rnd(), v = g[4] + (g[5] - g[4]) * rnd(); dx = g[1] - o[0]; dy = u - o[1]; dz = v - o[2]; } else { float z = o[2] < 0 ? .02f + .98f * rnd() : -.12f + 1.12f * rnd(), p = 6.2831853f * rnd(), q = sqrtf(1 - z * z); dx = q * cosf(p); dy = q * sinf(p); dz = z; }
        float t; int w = shoot(o[0], o[1], o[2], dx, dy, dz, t); if (w >= 0) S[size_t(c) * ni + w] = 1; } }
  f = fopen(a[2], "wb"); fwrite(T.data(), 4, np, f); fwrite(W.data(), 4, np, f); fwrite(S.data(), 1, S.size(), f); fclose(f); return 0; }
