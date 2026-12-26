// Hands, as in Betamax, without the rifle. The mouse is taken raw and unsmoothed when you walk in, given back when a page opens and taken again when it closes. A controller works too (pad.js).
// On a phone the left thumb walks and the right one looks. This file only says what is asked for; main.js asks once a frame (poll) and moves you.
import { view, at } from './turn.js';
import { pad, read, watch } from './pad.js';
const KEY = 'redacted-hands', held = new Set(), once = new Set(), F = new Map(), now = () => performance.now();
export const keys = held, set = { sens: 1, near: .7, fov: 0, vol: .9, rumble: .8, push: true, btn: 1, invert: false, arrows: false, still: null, flash: null, side: true };
try { Object.assign(set, JSON.parse(localStorage.getItem(KEY) || '{}')); } catch (_) {}
export const save = () => { try { localStorage.setItem(KEY, JSON.stringify(set)); } catch (_) {} };
export const inp = { f: 0, r: 0, run: false, near: false, dx: 0, dy: 0, lx: 0, ly: 0, hit: k => once.has(k) };
let el, on, T = null, right = false, drag = null, touched = -1e9, finger = matchMedia('(pointer: coarse)').matches;          // finger: the last thing used was one, and not a mouse

// ------------------------------------------------------------------ the mouse, held
let can = true, raw = true, had = false, freed = false, lostAt = -1e9, again = 0, refuse = null;
export const locked = () => !!el && document.pointerLockElement === el;
export const lockable = () => can;
/** is there a middle of the picture to aim with, or only a cursor */
export const aimed = () => locked() || !!T || pad.on;
/** Take the mouse. at: the place of the click that asked for it; a browser that will not give it up opens what was clicked instead */
export function lock(at, second) {
  clearTimeout(again); if (!can || locked() || finger) return; let done = false;
  const no = () => { if (done) return; done = true; if (pad.on) return; if (had) { if (!second) again = setTimeout(() => { if (!on.busy() && document.hasFocus()) lock(null, true); }, 1300); else on.loose(); } else if (at) { if (raw || !was) { can = false; on.drags(); } on.open(...at); } }, was = raw;          // (refused the plain mouse too, and not only the raw one)
  const ask = o => { try { const p = el.requestPointerLock(o); refuse = p?.catch ? null : no; p?.catch?.(e => { if (o && e?.name === 'NotSupportedError') { raw = false; ask(); } else no(); }); } catch (_) { no(); } };
  ask(raw ? { unadjustedMovement: true } : undefined);
}
/** give it back, because a page wants it */
export function free() { clearTimeout(again); if (locked()) { freed = true; document.exitPointerLock(); } }
export function release() { held.clear(); right = false; drag = null; once.clear(); inp.dx = inp.dy = 0; }

// ------------------------------------------------------------------ keys. The ones you walk with go by their place on the board, the others by their letter
const PAGE = { f: 'files', i: 'about', m: 'places', p: 'controls' }, ACT = { Space: 'jump', KeyC: 'crouch' };
export function init(canvas, calls) {
  el = canvas; on = calls; can = !!el.requestPointerLock && !calls.cursor; addEventListener('pointerdown', e => { finger = e.pointerType !== 'mouse'; if (finger) touched = now(); }, true); addEventListener('pointermove', e => { if (e.pointerType === 'mouse') finger = false; }, { capture: true, passive: true });
  addEventListener('keydown', e => {
    if (!on.begun() || e.metaKey || e.ctrlKey || e.altKey) return; const k = e.key.toLowerCase(), c = e.code, busy = on.busy();
    if (k === 'escape') { if (now() - lostAt < 300) return; if (busy) on.back(); else if (!locked()) on.controls(); return; }          // while the mouse is held the browser keeps Esc for itself, lets the mouse go, and lost() is called
    if (/INPUT|SELECT|TEXTAREA/.test(e.target?.tagName) && !/range|checkbox/.test(e.target.type)) return;          // writing
    if (/^(Enter|Space)$/.test(c) && e.target !== el && e.target?.closest?.('button, a, summary, input')) return;
    if (PAGE[k]) { if (!e.repeat) on[PAGE[k]](); return; }
    if (busy && on.page(k)) { e.preventDefault(); return; }
    if (e.target?.type === 'range' && !/^Key/.test(c)) return; if (/^Arrow|^Space$/.test(c)) e.preventDefault(); held.add(c); if (e.repeat) return;
    if (k === 'e' || k === 'enter') { if (busy) on.back(); else on.open(); return; }
    if (busy) { if (/^Key[WASD]$/.test(c)) on.back(); return; }          // walk, and the page is put away
    if (ACT[c]) once.add(ACT[c]);
  });
  addEventListener('keyup', e => held.delete(e.code)); addEventListener('blur', release);
  document.addEventListener('pointerlockchange', () => { if (locked()) { had = true; if (on.busy()) free(); } else { release(); if (freed) freed = false; else { lostAt = now(); if (on.begun() && !on.busy()) on.controls(); } } on.held?.(locked()); });
  document.addEventListener('pointerlockerror', () => refuse?.());
  // ---------------------------------------------------------------- mouse: the left button opens, the right one looks closer, the wheel says how close
  const which = e => e.button === 2 || e.button === 0 && e.ctrlKey ? 2 : e.button;
  el.addEventListener('mousedown', e => {
    if (!on.begun() || now() - touched < 900) return; const b = which(e); if (b === 1) e.preventDefault(); if (locked()) { if (b === 0) on.open(); if (b === 2) right = true; return; }
    const was = on.shut(); if (b === 2) { right = true; return; } if (b) return; const [x, y] = at(e); if (can) { lock([x, y]); return; }
    drag = { was, x, y, x0: x, y0: y, t: now() };          // no mouse to be had: a drag looks, a click opens what the cursor is on
  });
  addEventListener('mousemove', e => { if (locked()) { if (Math.abs(e.movementX) + Math.abs(e.movementY) < 700) { inp.dx += e.movementX; inp.dy += e.movementY; } } else if (drag) { const [x, y] = at(e); inp.dx -= (x - drag.x) * 1.5; inp.dy -= (y - drag.y) * 1.5; drag.x = x; drag.y = y; } });
  addEventListener('mouseup', e => { if (which(e) === 2) right = false; if (drag && e.button === 0) { const d = drag, [x, y] = at(e); drag = null; right = false; if (!d.was && Math.hypot(x - d.x0, y - d.y0) < 7 && now() - d.t < 320) on.open(x, y); } });
  el.addEventListener('contextmenu', e => e.preventDefault());
  el.addEventListener('wheel', e => { if (!on.begun()) return; e.preventDefault(); on.wheel(Math.max(-60, Math.min(60, e.deltaMode ? e.deltaY * 20 : e.deltaY)) * (e.ctrlKey ? .01 : .002)); }, { passive: false });
  // ---------------------------------------------------------------- fingers
  el.addEventListener('pointerdown', e => { if (e.pointerType === 'mouse') return; touched = now(); if (!T) touch(); if (!on.begun()) return; free(); const was = on.shut(), [x, y] = at(e); if (T.m === null && x < view.w * .42) { T.m = e.pointerId; F.set(e.pointerId, { mv: 1, x, y, t: now(), far: 0, was }); T.st.style.left = x + 'px'; T.st.style.top = y + 'px'; T.st.classList.add('on'); } else F.set(e.pointerId, { x, y, x0: x, y0: y, t: now(), was }); hold(el, e); });
  addEventListener('pointermove', e => { const f = F.get(e.pointerId); if (!f) return; const [px, py] = at(e); if (f.mv) { const R = 52, x = px - f.x, y = py - f.y, l = Math.hypot(x, y), k = l > R ? R / l : 1; f.far = Math.max(f.far, l); T.st.firstElementChild.style.transform = `translate(${x * k}px, ${y * k}px)`; T.r = x * k / R; T.f = -y * k / R; T.run = l > R * 1.35 && y < -R * .8; } else { const h = view.w > view.h ? view.h : view.h * .68, k = 2.5 * 720 / Math.max(420, h); inp.dx += (px - f.x) * k; inp.dy += (py - f.y) * k; f.x = px; f.y = py; } });
  const end = e => { const f = F.get(e.pointerId); if (!f) return; F.delete(e.pointerId); touched = now(); const up = e.type === 'pointerup', [x, y] = at(e); if (f.mv) { T.m = null; T.f = T.r = 0; T.run = false; T.st.firstElementChild.style.transform = ''; T.st.classList.remove('on'); T.st.style.left = T.st.style.top = ''; if (up && !f.was && f.far < 9 && now() - f.t < 260) on.open(x, y); return; } f.b?.classList.remove('dn'); const still = Math.hypot(x - f.x0, y - f.y0) < (f.b ? 14 : 8) && now() - f.t < (f.b ? 600 : 320); if (up && still && !f.was) { if (!f.b) on.open(x, y); else if (f.b.dataset.k === 'open') on.open(); } };
  addEventListener('pointerup', end); addEventListener('pointercancel', end);
  // The browser has uses of its own for a finger, and none is wanted here. At the start: Safari's swipe from the edge, which goes back a page (held sideways, a thumb that walks forward from the lower edge makes just that swipe), and its loupe.
  // At the end: the click it sends to whatever is under the finger by then, which is the page the tap has just opened.
  for (const n of [el, document.getElementById('touch')]) for (const k of ['touchstart', 'touchend']) n.addEventListener(k, e => { if (e.cancelable) e.preventDefault(); }, { passive: false });
  if (matchMedia('(pointer: coarse)').matches) touch();
}
const hold = (n, e) => { try { n.setPointerCapture(e.pointerId); } catch (_) {} };
/** The left thumb's ring and the right thumb's buttons. A button is also a place to look from: the thumb need not leave it. */
function touch() {
  const root = document.getElementById('touch'); T = { f: 0, r: 0, m: null, near: false, run: false, st: root.querySelector('#stick') }; document.body.classList.add('touch'); root.hidden = false; const press = b => { if (b.dataset.k === 'near') near(!T.near); else if (b.dataset.k === 'crouch') once.add('crouch'); };
  for (const b of root.querySelectorAll('button')) {
    b.addEventListener('pointerdown', e => { e.preventDefault(); touched = now(); hold(b, e); b.classList.add('dn'); const [x, y] = at(e); F.set(e.pointerId, { b, x, y, x0: x, y0: y, t: now() }); press(b); });
    b.addEventListener('click', () => { if (now() - touched > 900) { if (b.dataset.k === 'open') on.open(); else press(b); } }); b.addEventListener('contextmenu', e => e.preventDefault());
  }
}
const near = v => { T.near = v; document.querySelector('#touch [data-k=near]').classList.toggle('on', v); };
export const touching = () => !!T;

// ------------------------------------------------------------------ a controller: triggers open and look closer, as they fire and aim in Betamax. In a list the D-pad or the left stick goes from one to the next
function gamepad(dt, busy) {
  const list = busy && on.list(), woke = read(list, 120, busy), { e, r, b, walk: [x, y], look: [lx, ly] } = pad; if (woke) on.pad?.(); if (!pad.on) return;
  if (busy) {
    if (e[7] && on.trying()) on.given(); else if (e[1] || e[2] || e[7] || e[9]) on.back(); else if (e[0]) on.press(); else if (e[3]) on.files(); else if (e[8] || e[17]) on.places();
    else if (r[4] || r[5]) on.page(r[4] ? 'arrowleft' : 'arrowright'); else if (r[12] || r[13]) on.roam(r[12] ? -1 : 1); else if (r[14] || r[15]) on.side(r[14] ? -1 : 1);
    const v = list || Math.abs(ly) > Math.abs(y) ? ly : y; if (v) on.scroll(v * Math.abs(v) * dt); return;
  }
  const l = Math.hypot(lx, ly); inp.lx += lx * l; inp.ly += ly * l; if (x || y) { inp.r = x; inp.f = -y; } if (b[6]) inp.near = true; if (b[10]) pad.run = true; if (Math.hypot(x, y) < .3) pad.run = false; if (pad.run) inp.run = true;
  if (e[0]) once.add('jump'); if (e[1]) once.add('crouch'); if (b[6] && (r[12] || r[13])) on.wheel(r[12] ? -.16 : .16);
  else if (e[7]) on.pull(); else if (e[2] || e[13]) on.open(); else if (e[3]) on.files(); else if (e[12]) on.about(); else if (e[8] || e[17]) on.places(); else if (e[9]) on.controls();
}
/** has anything been pressed on it since last time? */
export const pressed = () => { read(); return pad.on && pad.e.some(Boolean); };

/** what is asked for in this frame */
export function poll(dt) {
  const h = c => held.has(c) ? 1 : 0, busy = on.busy(), ax = h('ArrowRight') - h('ArrowLeft'), ay = h('ArrowUp') - h('ArrowDown');
  inp.f = h('KeyW') - h('KeyS'); inp.r = h('KeyD') - h('KeyA'); inp.lx = inp.ly = 0; if (set.arrows) { inp.lx = ax * .63; inp.ly = -ay * .58; } else { inp.r += ax; inp.f += ay; }
  inp.run = held.has('ShiftLeft') || held.has('ShiftRight'); inp.near = right || held.has('KeyQ') || !!T?.near; if (T && T.m !== null) { inp.f += T.f; inp.r += T.r; inp.run ||= T.run; }
  gamepad(dt, busy); watch(); if (busy) { inp.f = inp.r = inp.lx = inp.ly = inp.dx = inp.dy = 0; inp.run = inp.near = false; once.clear(); } return inp;
}
export const clear = () => { once.clear(); inp.dx = inp.dy = 0; };
