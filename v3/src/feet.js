// Feet. The floor is kept as a grid of cells you may stand on, and a step taken cell by cell shivers along anything that is not square to the grid. So near an edge the step goes by a
// line as smooth as the wall it stands for: how far a place is from the nearest cell of the other kind, and which way is out.
const edge = [0, 0], F = { at: null, z: 0 };          // F.at(x, y) gives [height, zone] or null; F.z is the height you stand at
const okay = (x, y) => { const t = F.at(x, y); return t && Math.abs(t[0] - F.z) < .55 ? t : null; };
function clear(n, x, y) {
  const c = n.cell, u = (x - n.o[0]) / c - .5, v = (y - n.o[1]) / c - .5, i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, on = (i, j) => { const k = j * n.w + i; return i >= 0 && j >= 0 && i < n.w && !!n.ok[k] && Math.abs(n.h[k] - F.z) < .55; };
  const D = (i, j) => { const s = on(i, j); let m = 9; for (let p = -2; p < 3; p++) for (let q = -2; q < 3; q++) if (p * p + q * q < m && on(i + p, j + q) !== s) m = p * p + q * q; const d = Math.min(2.5, Math.sqrt(m) - .5); return s ? d : -d; }, A = D(i, j), B = D(i + 1, j), C = D(i, j + 1), E = D(i + 1, j + 1);
  const gx = (B - A) * (1 - b) + (E - C) * b, gy = (C - A) * (1 - a) + (E - B) * a, l = Math.hypot(gx, gy) || 1; edge[0] = gx / l; edge[1] = gy / l; return ((A * (1 - a) + B * a) * (1 - b) + (C * (1 - a) + E * a) * b) * c;
}
/** One step of (sx, sy) from me.p, as far as there is floor. Moves me.p and gives [height, zone], or null if you stay where you are.
 *  me.slip: up against the corner of a thing, where the way on is open within a foot to one side, you are eased round it; from -1 to 1, by the side. */
export function step(me, zone, at, sx, sy) {
  F.at = at; F.z = me.z; const P = me.p, s = Math.hypot(sx, sy), ux = sx / s, uy = sy / s, go = (x, y) => { const t = okay(P.x + x, P.y + y); if (t) { P.x += x; P.y += y; } return t; }, l = s * .3, by = () => Math.abs(sx) > l && go(sx, 0) || Math.abs(sy) > l && go(0, sy) || go(sx, 0) || go(0, sy);
  const n = zone.nav, ahead = n ? .1 + n.cell * .4 : 0, X = P.x + ux * ahead, Y = P.y + uy * ahead, g = n && okay(X, Y);          // floor that is not this grid's own, the next place through a door or the lift: straight on to it
  if (!n || zone.J.repeat || zone.stage?.on || g && (g[1] !== zone || zone.floor(X, Y) === null)) { me.slip = 0; return go(sx, sy) || by(); }
  const slip = me.slip || 0, wx = sx - sy * slip * .7, wy = sy + sx * slip * .7; let x = P.x + wx, y = P.y + wy, t = okay(x, y);
  const off = n.cell * .36; let d = clear(n, x, y) - off;          // a third of a cell in from the edge there is floor for certain, whichever way it turns
  if (!t || d < 0 && d < clear(n, P.x, P.y) - off - 1e-6) { d = clear(n, x, y) - off; for (let k = 0; k < 5 && d < 0; k++) { x += edge[0] * (.0005 - d); y += edge[1] * (.0005 - d); d = clear(n, x, y) - off; } t = okay(x, y); const mx = x - P.x, my = y - P.y; if (t && (t[1] !== zone || Math.hypot(mx, my) > s * 1.7 + .02 || mx * wx + my * wy < 0)) t = null; }
  const mx = t ? x - P.x : 0, my = t ? y - P.y : 0, on = (mx * ux + my * uy) / s, side = (my * ux - mx * uy) / s; let want = 0; if (on < (slip ? .85 : .35)) for (let k = .1; k < .35 && !want; k += .1) for (const e of slip < 0 || !slip && side < 0 ? [-1, 1] : [1, -1]) { const p = P.x - uy * e * k, q = P.y + ux * e * k; if (okay(p, q) && okay(p + ux * .12, q + uy * .12)) { want = e; break; } }
  me.slip = want > slip ? Math.min(want, slip + s / .12) : Math.max(want, slip - s / .12); if (t) { P.x = x; P.y = y; } if (Math.hypot(mx, my) > s * .05) { me.still = 0; return t; }
  // a gap too narrow for the smooth line, though there is floor in it: after a moment of pushing you squeeze through
  if ((me.still = (me.still || 0) + 1) > 8 && okay(P.x + sx * 4, P.y + sy * 4)) return go(sx, sy) || by(); return t;
}
/** What the feet do all at once at a wall, the eyes do over a tenth of a second. (vx, vy): how you really moved; me.v: how you meant to. Only what you did not ask for is softened, so walking and stopping stay as quick as the keys. */
export function soften(me, dt, vx, vy) {
  const g = me.give; g[2] -= vx - g[4] - (me.v[0] - g[6]); g[3] -= vy - g[5] - (me.v[1] - g[7]); g[4] = vx; g[5] = vy; g[6] = me.v[0]; g[7] = me.v[1]; const W = 18;
  for (let t = Math.min(dt, .05); t > 1e-6; t -= .008) { const h = Math.min(t, .008); for (let i = 0; i < 2; i++) { g[i + 2] += (-g[i] * W * W - g[i + 2] * 2 * W) * h; g[i] += g[i + 2] * h; } } const l = Math.hypot(g[0], g[1]); if (l > .1) { g[0] *= .1 / l; g[1] *= .1 / l; }
}
