// A phone is held sideways here, as in Betamax. iPhones let no page turn the screen, and most of them are locked upright; so instead of asking for a turn, the page lies down by itself
// (the script at the head of index.html) and the person turns the phone. This works with the lock on, where a page that waits to be turned would wait for ever.
// Whoever needs the size of the picture, or the place of a finger on it, asks here and not the window.
export const view = window.__view;
const again = () => { for (const d of [0, 120, 350, 800]) setTimeout(() => view.fit(), d); };          // Safari gives the old size for a while after a turn
for (const e of ['resize', 'orientationchange', 'fullscreenchange', 'webkitfullscreenchange', 'pageshow']) addEventListener(e, again);
window.visualViewport?.addEventListener('resize', again); let tick = 0; if (view.iph) addEventListener('scroll', () => { tick ||= requestAnimationFrame(() => { tick = 0; view.fit(); }); }, { passive: true });
/** where on the page a finger or the mouse is */
export const at = e => view.turned ? [e.clientY, view.h - e.clientX] : [e.clientX, e.clientY];
/** where on the page an element is */
export const rect = n => { const r = n.getBoundingClientRect(); return view.turned ? { left: r.top, right: r.bottom, top: view.h - r.right, bottom: view.h - r.left } : r; };
/** from now on sideways, or as the phone is held */
export function sideways(v, top) { if (view.want === v) return; view.want = v; if (view.hand && top) scrollTo(0, 0); view.fit(); again(); }
/** what the page is long now it stays, though its text goes: shorter, it would be pulled back, and Safari's bar would come down again */
export const stay = () => { if (view.iph && !view.turned) document.documentElement.style.setProperty('--page', document.documentElement.scrollHeight + 'px'); };
/** all of the screen, where a page may have it; and there the turn can be asked for too */
export const full = () => document.fullscreenElement || document.webkitFullscreenElement;
const ask = document.documentElement.requestFullscreen || document.documentElement.webkitRequestFullscreen;
export const canFull = !!ask && !!(document.fullscreenEnabled ?? document.webkitFullscreenEnabled);
export function fill() { if (full()) { (document.exitFullscreen || document.webkitExitFullscreen).call(document); return; } const p = ask.call(document.documentElement, { navigationUI: 'hide' }), wide = () => { if (view.hand && view.want) try { screen.orientation?.lock?.('landscape')?.catch?.(() => {}); } catch (_) {} }; p?.then ? p.then(wide, () => {}) : setTimeout(wide, 250); }
/** an iPhone gives all of its screen only to a page on the Home Screen */
export const home = () => /iPhone|iPod/.test(navigator.userAgent) && !(navigator.standalone === true || matchMedia('(display-mode: standalone), (display-mode: fullscreen)').matches);
// two fingers on a page would enlarge it and leave the room enlarged behind it
for (const k of ['gesturestart', 'gesturechange']) document.addEventListener(k, e => { if (view.want && e.cancelable) e.preventDefault(); }, { passive: false });

// ------------------------------------------------------------------ a finger that scrolls a page that lies on its side
// Which way that goes would be up to the browser, and they do not agree. So here it goes along the page as it lies, and runs on after a flick as long as it does elsewhere on a phone.
let S = null, run = 0, moved = -1e9; const now = () => performance.now(), roomy = n => { for (; n && n !== document.body; n = n.parentElement) if (n.scrollHeight > n.clientHeight + 1 && /auto|scroll/.test(getComputedStyle(n).overflowY)) return n; return null; };
addEventListener('pointerdown', e => { if (run) { cancelAnimationFrame(run); run = 0; moved = now() + 400; } S = null; if (!view.turned || e.pointerType === 'mouse' || !e.isPrimary || e.target.type === 'range') return; const n = roomy(e.target), y = at(e)[1]; if (n) S = { n, id: e.pointerId, y0: y, top: n.scrollTop, on: false, way: [[e.timeStamp, y]] }; }, true);
addEventListener('pointermove', e => { if (!S || e.pointerId !== S.id) return; const y = at(e)[1]; S.way.push([e.timeStamp, y]); if (S.way.length > 12) S.way.shift(); if (!S.on) { const d = y - S.y0; if (Math.abs(d) < 7) return; S.on = true; S.y0 += Math.sign(d) * 7; } S.n.scrollTop = S.top + S.y0 - y; }, true);
for (const k of ['pointerup', 'pointercancel']) addEventListener(k, e => {
  if (!S || e.pointerId !== S.id) return; const { n, on, way } = S; S = null; if (!on) return; moved = now(); const T = e.timeStamp, a = way.find(w => T - w[0] < 100), v = a && T > a[0] ? (a[1] - at(e)[1]) / (T - a[0]) : 0; if (k !== 'pointerup' || Math.abs(v) < .05) return;          // how fast it went in its last tenth of a second
  let u = v, y = n.scrollTop, last = now(); const go = () => { const h = Math.min(40, now() - last), was = n.scrollTop; last = now(); y += u * h; u *= .998 ** h; n.scrollTop = y; run = Math.abs(u) > .025 && !(h > 0 && Math.abs(y - was) > 1 && n.scrollTop === was) ? requestAnimationFrame(go) : 0; }; run = requestAnimationFrame(go);
}, true);
addEventListener('click', e => { if (now() < moved + 60) { e.preventDefault(); e.stopPropagation(); } }, true);          // the finger was scrolling, or stopping what ran on
document.addEventListener('touchmove', e => { if (view.turned && e.cancelable && !(view.iph && !S?.on && e.target.closest?.('#intro, #bar'))) e.preventDefault(); }, { passive: false });          // but on the opening page and the menu a swipe along the phone is left to Safari, for its bar
