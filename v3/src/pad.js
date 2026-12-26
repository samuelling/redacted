// A controller: which one it is, what is pressed on it, and the opening screens, which it can pass on its own. What it feels like in the hand is in feel.js, what its buttons do in the rooms in hands.js.
// Safari, Chrome and newer Firefoxes give every maker's buttons in one order, counted from 0: ✕ ○ □ △ (on an Xbox controller A B X Y), L1 R1 L2 R2, Create, Options, the sticks pressed in, the D-pad up, down, left and right,
// the PS button, the touchpad. A Firefox older than 153 gives a PlayStation's as they come down the wire; here they are put in that order.
import { rect } from './turn.js';
import { heard } from './ps5.js';
const SONY = /\b0?54c\b|dual ?(sense|shock)|playstation/i, PS5 = /dual ?sense|\b0?(ce6|df2)\b/i, WIRE = [1, 2, 0, 3, 4, 5, 6, 7, 8, 9, 10, 11], N = 18, now = () => performance.now(), none = () => Array(N).fill(false);
/** on: it was the last thing used; g: the controller; at: when it was last touched; b: what is down; e: what has just gone down; r: the same, and again every so often while it stays down; walk, look: the sticks */
export const pad = { on: false, g: null, at: -1e9, b: none(), e: none(), r: none(), walk: [0, 0], look: [0, 0], run: false, next: Array(N).fill(0), page: null, need: .4, pull: 0, fresh: true };          // pull: how far the right trigger is down, need: how far it has to be; fresh: it has been let go since it last strained at something, and until then only a full pull counts
// a stick at rest is never quite in the middle, and pushed as far as it goes not quite at its end
const stick = (x = 0, y = 0) => { const l = Math.hypot(x, y); if (!(l > .13)) return [0, 0]; const k = Math.min(1, (l - .13) / .82) / l; return [x * k, y * k]; };
function sense(g) {
  const wire = g.mapping !== 'standard' && SONY.test(g.id), n = g.buttons.length, at = i => !wire ? i : i < 12 ? WIRE[i] : i < 16 ? n - 16 + i : i - 4;
  const v = i => g.buttons[at(i)]?.value || 0, pull = v(7), b = none().map((_, i) => i === 7 ? pull > (pad.b[7] ? .25 : pad.fresh ? pad.need : .9) : v(i) > .4), walk = stick(g.axes[0], g.axes[1]), look = wire ? stick(g.axes[2], g.axes[5]) : stick(g.axes[2], g.axes[3]);
  return { g, b, pull, walk, look, used: pull > .15 || b.some(Boolean) || !!(walk[0] || walk[1] || look[0] || look[1]) };
}
/** Once a frame. Of several the one that was used last. menu: there is something to choose from, so the left stick is a D-pad too. page: which page is open; a button still down from before it opened does no more until it is let go.
 *  Gives true when it has just been taken up. */
export function read(menu = false, every = 120, page = null) {
  const L = [], own = heard(); if (own) L.push(sense(own)); for (const g of navigator.getGamepads?.() || []) if (g?.connected && g.axes.length > 1 && !(own && PS5.test(g.id))) L.push(sense(g));
  const mine = s => s.g.index === pad.g?.index, s = L.find(s => s.used && mine(s)) || L.find(s => s.used) || L.find(mine) || L[0], t = now(); if (!s) { const was = pad.on; pad.g = null; pad.e = none(); pad.r = none(); pad.b = none(); if (was) { off(); dispatchEvent(new Event('padlost')); } return false; }
  if (menu) { const [x, y] = s.walk, X = Math.abs(x), Y = Math.abs(y); if (Math.max(X, Y) > .5) s.b[Y >= X ? y < 0 ? 12 : 13 : x < 0 ? 14 : 15] = true; }
  if (page !== pad.page) { pad.page = page; pad.next = s.b.map((d, i) => d ? Infinity : 0); }
  pad.e = s.b.map((d, i) => d && !pad.b[i]); pad.r = s.b.map((d, i) => { if (pad.e[i]) { pad.next[i] = t + 400; return true; } if (!d || t < pad.next[i]) return false; pad.next[i] = t + every; return true; });
  if (s.pull < .25) pad.fresh = true; Object.assign(pad, { g: s.g, b: s.b, pull: s.pull, walk: s.walk, look: s.look }); if (!s.used) return false; pad.at = t; if (pad.on) return false; pad.on = true; document.body.classList.add('padded'); name(); return true;
}
/** a key, a mouse or a finger has been used instead */
export function off() { if (!pad.on) return; pad.on = pad.run = false; document.body.classList.remove('padded'); name(); }

// ------------------------------------------------------------------ what its buttons are called
export const sony = () => SONY.test(pad.g?.id || ''), five = () => PS5.test(pad.g?.id || '');
export const names = () => sony() ? { a: '✕', b: '○', x: '□', y: '△', l1: 'L1', r1: 'R1', l2: 'L2', r2: 'R2', view: /shock|0?9cc|0?5c4/i.test(pad.g.id) ? 'Share' : 'Create', menu: 'Options' } : { a: 'A', b: 'B', x: 'X', y: 'Y', l1: 'LB', r1: 'RB', l2: 'LT', r2: 'RT', view: 'View', menu: 'Menu' };
/** the names on the screen that go with what is in use: <kbd data-p="y">F</kbd> says F to a keyboard, and to a controller △ */
function name() { const K = names(); for (const k of document.querySelectorAll('[data-p]')) { k.dataset.key ??= k.textContent; k.textContent = pad.on ? K[k.dataset.p] || k.dataset.p : k.dataset.key; k.classList.toggle('sym', /^[✕○□△]$/.test(k.textContent)); } document.body.style.setProperty('--ok', `"${K.a}"`); }

// ------------------------------------------------------------------ going from one thing to choose to the next
export const choices = root => [...root.querySelectorAll('button:not(.x), input, select, summary, a')].filter(b => b.offsetParent && !b.disabled && !b.readOnly);
export function along(L, d) { if (!L.length) return; const i = L.indexOf(document.activeElement); L[i < 0 ? d > 0 ? 0 : L.length - 1 : (i + d + L.length) % L.length].focus(); }
/** left or right: the nearest on that side in the same row */
export function beside(L, d) {
  const a = document.activeElement; if (!L.includes(a)) { along(L, d); return; } const box = n => { const r = rect(n); return { n, x: (r.left + r.right) / 2, y: (r.top + r.bottom) / 2, h: r.bottom - r.top }; }, o = box(a), off = q => Math.abs(q.y - o.y) * 3 + Math.abs(q.x - o.x);
  L.map(box).filter(q => (q.x - o.x) * d > 8 && Math.abs(q.y - o.y) < (q.h + o.h) / 2).sort((p, q) => off(p) - off(q))[0]?.n.focus();
}
/** a slider moves by a twentieth */
export function slide(i, d) { const a = +i.min, b = +i.max, s = +i.step || 1; i.value = +i.value + d * Math.max(1, Math.round((b - a) / 20 / s)) * s; for (const e of ['input', 'change']) i.dispatchEvent(new Event(e)); }

/** The opening screens, once a frame. Left and right go from field to field, up and down set the one you are on, the lower button presses what is marked. */
export function front(root) {
  const a = document.activeElement, field = a && /^(SELECT|INPUT)$/.test(a.tagName) && a.type !== 'checkbox' && root.contains(a), woke = read(true, field ? 62 : 150), { e, r } = pad, L = choices(root); if (!pad.on || !L.length) return;
  if (!root.contains(a) || a === root) { const go = root.querySelector('.go'), D = r.slice(12, 16).some(Boolean); if (go.disabled ? D : woke || D || e[0]) (go.id === 'begin' && !go.disabled ? go : L[0]).focus(); return; }          // while it loads, the lower button has nothing to press
  if (e[14] || e[15]) { along(L, e[14] ? -1 : 1); return; } if (e[1]) { along(L, -1); return; }
  if (r[12] || r[13]) {
    const d = r[12] ? 1 : -1; if (!field) { along(L, -d); return; } if (a.tagName === 'SELECT') { const n = a.options.length - 1, i = a.selectedIndex; a.selectedIndex = i ? (i - 1 - d + n) % n + 1 : 1; return; }          // a list goes down, a number goes up
    const lo = +a.min, hi = Math.min(+a.max, new Date().getFullYear()), v = +a.value; a.value = !v ? hi > 1000 ? 1990 : 1 : v + d > hi ? hi > 1000 ? hi : lo : v + d < lo ? hi > 1000 ? lo : hi : v + d; return;
  }
  if (e[0]) { if (field) along(L, 1); else a.click(); }
}

// ------------------------------------------------------------------ a screen goes dark when nobody touches it, and a controller is not a touch
let lamp = null, asking = false, due = 0;
/** v: keep it lit. Safari wants to be asked once under a finger or a key, hence the call as you walk in */
export async function awake(v) { if (asking || !navigator.wakeLock || v === !!lamp || document.hidden) return; asking = true; try { if (v) { lamp = await navigator.wakeLock.request('screen'); lamp.addEventListener('release', () => { lamp = null; }); } else await lamp.release(); } catch (_) {} asking = false; }
/** now and then: as long as the controller is in somebody's hands, and four minutes more */
export function watch() { const t = now(); if (t < due) return; due = t + 5000; awake(pad.on && t - pad.at < 240000); }

for (const k of ['keydown', 'pointerdown']) addEventListener(k, off, true);
{ let far = 0, t0 = 0; addEventListener('mousemove', e => { if (!pad.on) return; const t = now(); if (t - t0 > 700) far = 0; t0 = t; far += Math.abs(e.movementX) + Math.abs(e.movementY); if (far > 60) off(); }, { capture: true, passive: true }); }          // a nudge of the table is not a hand on the mouse
