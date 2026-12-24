/* Every face that a ray from o along d crosses, for tools/backs.py: how far off each is, and which. Returns how many.
     gcc -O3 -march=native -shared -fPIC rays.c -o rays.so                                                          */
int hits(const float *T, int n, const double *o, const double *d, double *t, int *who, int most) {
    int k = 0;
    for (int i = 0; i < n; i++) {
        const float *p = T + 9 * i;
        double ax = p[3] - p[0], ay = p[4] - p[1], az = p[5] - p[2], bx = p[6] - p[0], by = p[7] - p[1], bz = p[8] - p[2];
        double hx = d[1] * bz - d[2] * by, hy = d[2] * bx - d[0] * bz, hz = d[0] * by - d[1] * bx, q = ax * hx + ay * hy + az * hz;
        if (q > -1e-12 && q < 1e-12) continue;
        double sx = o[0] - p[0], sy = o[1] - p[1], sz = o[2] - p[2], u = (sx * hx + sy * hy + sz * hz) / q;
        if (u < -1e-6 || u > 1 + 1e-6) continue;
        double vx = sy * az - sz * ay, vy = sz * ax - sx * az, vz = sx * ay - sy * ax, v = (d[0] * vx + d[1] * vy + d[2] * vz) / q;
        if (v < -1e-6 || u + v > 1 + 1e-6) continue;
        double z = (bx * vx + by * vy + bz * vz) / q;
        if (z > .02 && k < most) { t[k] = z; who[k++] = i; }
    }
    return k;
}
