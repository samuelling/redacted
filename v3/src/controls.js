// The page of controls: what does what, and how fast. Esc opens it, as in Betamax.
import { set, save, touching } from './hands.js';
import { pad, names } from './pad.js';
import { can, test } from './feel.js';
import { view, at, rect } from './turn.js';
const el = (t, c, ...k) => { const e = document.createElement(t); if (c) e.className = c; e.append(...k); return e; }, key = (...L) => L.map(k => el('kbd', /^[✕○□△]$/.test(k) ? 'sym' : '', k)), mix = (...L) => { const o = []; L.forEach((x, i) => { if (i) o.push(' or '); o.push(...[].concat(x)); }); return o; };
const sv = p => { const s = el('span', 'ico'); s.innerHTML = `<svg viewBox="0 0 24 24">${p}</svg>`; return s; }, icon = k => { const b = document.querySelector(`#touch [data-k=${k}] svg`); return sv(b ? b.innerHTML : ''); };
const BOARD = () => [[key('W', 'A', 'S', 'D'), 'Walk'], [key('Shift'), 'Run'], [key('Space'), 'Jump'], [key('C'), 'Crouch, and stand up again'], ['Mouse', 'Look'], [mix('Click', key('E')), 'Open what you are looking at'], [mix('Right button', key('Q')), 'Look closer. The wheel sets how close'], [key('F', 'I', 'M'), 'Files, About and Rooms, as on the bar'], [mix(key('Esc'), key('P')), 'This page, and your cursor back']];
const STICKS = () => { const K = names(); return [['Left stick', 'Walk. Press it to run'], ['Right stick', 'Look'], [mix(key(K.r2), key(K.x)), 'Open what you are looking at'], [key(K.l2), 'Look closer. The D-pad sets how close'], [key(K.a), 'Jump'], [key(K.b), 'Crouch. On a page, put it away'], [key(K.l1, K.r1), 'The file before, and the next'], [key(K.y), 'Files'], [key('D-pad ↑'), 'About this room'], [key(K.view), 'Rooms'], [key(K.menu), 'This page']]; };
const THUMBS = () => [['Left thumb', 'Walk. Push well past the ring to run'], ['Right thumb', 'Look'], ['Tap', 'Open the thing you tap'], [icon('open'), 'Open the thing in the middle'], [icon('near'), 'Look closer, until you tap it again'], [icon('crouch'), 'Crouch, and stand up again']];
// A browser's own slider goes by which way a finger moves on the screen, and on a page that lies on its side takes the drag for a scroll. Under a finger these go by the place on the page.
function follow(i) {
  const to = e => { const r = rect(i), a = +i.min, b = +i.max, s = +i.step, t = Math.min(1, Math.max(0, (at(e)[0] - r.left - 7) / (r.right - r.left - 14))), v = a + Math.round(t * (b - a) / s) * s; if (Math.abs(v - i.value) < s / 9) return; i.value = v; i.dispatchEvent(new Event('input')); }; let id = null;
  i.addEventListener('touchstart', e => { if (e.cancelable) e.preventDefault(); }, { passive: false }); i.addEventListener('pointerdown', e => { if (e.pointerType === 'mouse') return; id = e.pointerId; try { i.setPointerCapture(id); } catch (_) {} to(e); });
  i.addEventListener('pointermove', e => { if (e.pointerId === id) to(e); }); for (const k of ['pointerup', 'pointercancel']) i.addEventListener(k, e => { if (e.pointerId === id) { id = null; save(); } });
}
/** H: { phone, hand: one that is held sideways, home: an iPhone that could have the page on its Home Screen, drawn(): how fine the picture is, wide(), still(), flash(), change(name) } */
export function controls(root, H) {
  const dl = el('dl'); for (const [k, t] of pad.on ? STICKS() : touching() ? THUMBS() : BOARD()) dl.append(el('dt', '', ...[].concat(k)), el('dd', '', t));
  const pads = pad.on ? [] : [el('p', 'fine', pad.g ? 'Your controller is connected. Press a button on it, and this page says what each one does.' : 'A PS5 or Xbox controller works too. Connect it, and press any button.')];
  const slide = (n, k, a, b, s, say) => { const i = Object.assign(el('input'), { type: 'range', min: a, max: b, step: s }), o = el('output'), u = () => { o.textContent = say(+i.value); }; i.value = set[k]; i.oninput = () => { set[k] = +i.value; H.change(k); u(); }; i.onchange = save; u(); follow(i); return el('label', 's', el('span', '', n), i, o); };
  const across = () => { const h = H.wide() * Math.PI / 360, up = view.h > view.w ? Math.min(82, H.wide() * 1.18) * Math.PI / 360 : h; return Math.round(2 * Math.atan(Math.tan(up) * view.w / view.h) * 180 / Math.PI) + '°'; }, pc = v => Math.round(v * 100) + '%';
  const box = (n, on, f) => { const i = Object.assign(el('input'), { type: 'checkbox', checked: on }); i.onchange = () => { f(i.checked); save(); }; return el('label', 'c', i, el('span', '', n)); };
  const rumble = () => !pad.g ? [] : can() ? [slide('Rumble', 'rumble', 0, 1, .05, v => { if (v !== felt) { felt = v; test(); } return v ? pc(v) : 'Off'; })] : [el('p', 'fine', 'This browser does not pass rumble on to this controller. On a Mac, Safari and Chrome do.')]; let felt = set.rumble;
  const big = () => document.getElementById('touch').style.setProperty('--bs', set.btn);
  root.replaceChildren(el('div', 'how', dl, ...pads), el('div', 'sets',
    slide('Look speed', 'sens', .2, 3, .05, v => v.toFixed(2)), slide('Look speed, closer', 'near', .3, 1.4, .05, v => v.toFixed(2)), slide('Field of view', 'fov', -12, H.phone ? 14 : 22, 1, across), slide('Volume', 'vol', 0, 1, .05, pc), ...rumble(), ...(touching() && !pad.on ? [slide('Button size', 'btn', .75, 1.4, .05, v => { big(); return pc(v); })] : []),
    el('div', 'cs', box('Invert up and down', set.invert, v => { set.invert = v; }), ...(touching() ? [] : [box('Arrow keys look', set.arrows, v => { set.arrows = v; })]), box('Hold the view steady', H.still(), v => { set.still = v; H.change('still'); }), box('Camera flash', H.flash(), v => { set.flash = v; H.change('flash'); }), ...(H.hand ? [box('Always sideways', set.side, v => { set.side = v; H.change('side'); })] : [])), ...(H.home ? [el('p', 'fine', `${view.turned ? 'To be rid of Safari’s bars' : 'Swipe up on the menu, and Safari’s bar shrinks. To be rid of it'}, use Share, then Add to Home Screen.`)] : []), el('p', 'fine', H.drawn())));
}
if (set.btn !== 1) addEventListener('DOMContentLoaded', () => document.getElementById('touch')?.style.setProperty('--bs', set.btn));
