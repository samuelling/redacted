// What the hands feel. A controller holds two weights that can be set spinning, a heavy one on the left and a light one on the right, and a page may turn them. On a Mac, Safari and Chrome pass that on;
// on Windows, Chrome does for an Xbox controller and not for a PS5's; an iPhone does not. A PS5's can also be spoken to directly in Chrome (ps5.js), and then its trigger can push back.
// The rule here: what is let through is light, and what is held back is heavy. Leaf through the files with the shoulder buttons, and you know which ones are black without looking.
import { pad, five } from './pad.js';
import { set } from './hands.js';
import * as own from './ps5.js';
// each a row of [milliseconds, heavy, light], from 0 to 1. Below nothing: nothing at all, not even the hum of the room
const DEAD = -1, TAP = {
  paper: [[42, .04, .28]], stone: [[40, .14, .34]], dirt: [[54, .32, .26]], carpet: [[46, .18, .08]],          // a step, by what is underfoot
  land: [[80, .75, .40], [90, .30, 0]],
  door: [[36, .12, .55], [50, 0, 0], [40, .12, .42], [260, .28, .06], [460, .15, .03]],          // a latch, and two heavy leaves
  page: [[34, 0, .42]], held: [[110, .85, .32], [120, .36, 0]],          // a file that opens, and one that is held back
  bar: [[38, .13, .28]],          // the crosshair comes onto something struck out
  lever: [[44, .30, .50]], stop: [[90, .40, .16]], flash: [[30, 0, .50]],
  mark: [[70, .32, .12], [120, 0, 0], [70, .24, .08]],          // the cross on the ballroom floor, from which the gaps close into somebody
  creak: [[30, 0, .20], [34, 0, 0], [30, 0, .25], [26, 0, 0], [30, 0, .16]], ring: [[1150, .04, .36]],
  cut: [[160, DEAD, DEAD], [60, .48, .36], [90, .16, 0]],          // the missing minute: everything stops, and goes on
  fall: [[200, DEAD, DEAD], [130, 1, .55], [300, .52, .17], [420, .21, .06]],          // and in the ballroom two thousand pieces drop by an inch
  wake: [[300, 0, 0], [1300, .06, .30]], test: [[170, .9, .5]] };
const now = () => performance.now(), MOST = 16; let taps = [], hum = [0, 0], used = 0, out = [0, 0], till = 0, bar = 0, hard = false;

/** the weights of the controller in use, if this browser lets a page turn them */
const weights = (g = pad.g) => { if (own.connected() && five()) return own.weights; const a = g?.vibrationActuator; return a?.playEffect && (a.effects?.includes('dual-rumble') ?? a.canPlayEffectType?.('dual-rumble') ?? true) ? a : null; };
export const can = () => !!weights();
/** One of the above. k: how strong; wait: in so many thousandths of a second. A controller that nobody has touched for three minutes lies on a table, and is left alone */
export function tap(name, k = 1, wait = 0) { if (!pad.on || !(k > .06) || now() - pad.at > 180000) return; if (name === 'bar') { if (now() < bar) return; bar = now() + 380; } play(name, k, wait); }
/** for whoever sets how strong it is, whatever hand they do it with */
export const test = () => { taps = taps.filter(q => q.L !== TAP.test); play('test', 1, 0); };
function play(name, k, wait) { if (!set.rumble || !weights()) return; if (taps.length > 5) taps.shift(); taps.push({ t: now() + wait, k, L: TAP[name] }); beat(); }
// The strongest of all that goes on now. What is sent runs out by itself, so nothing can get stuck; it is sent again only when it changes or is about to end.
function beat() {
  const a = weights(), t = now(); let h = hum[0], l = hum[1], end = t + 700, dead = false;
  taps = taps.filter(q => { let u = t - q.t, i = 0; if (u < 0) { end = Math.min(end, q.t); return true; } while (i < q.L.length && u >= q.L[i][0]) u -= q.L[i++][0]; if (i === q.L.length) return false; const [ms, H, W] = q.L[i]; end = Math.min(end, t + ms - u); if (H < 0) dead = true; else { h = Math.max(h, H * q.k); l = Math.max(l, W * q.k); } return true; });
  const lv = v => dead ? 0 : Math.round(Math.min(1, v * set.rumble) * MOST * 2) / (MOST * 2), n = [lv(h), lv(l)], still = !n[0] && !n[1]; if (!a) return;
  if (still) { if (t < till - 8) try { a.reset?.()?.catch?.(() => {}); } catch (_) {} out = n; till = 0; return; }
  if (n[0] === out[0] && n[1] === out[1] && (t < till - 60 || end <= till + 1)) return; out = n; till = end; try { a.playEffect('dual-rumble', { startDelay: 0, duration: Math.max(20, Math.round(end - t)), strongMagnitude: n[0], weakMagnitude: n[1] })?.catch?.(() => {}); } catch (_) {}
}
/** the minute that is missing from the jail's video: felt in every room, most of all under the furniture, and in front of the screens they come on again */
export function cut(name, P) { tap(name === 'ball' ? 'fall' : 'cut'); if (name === 'wing') tap('wake', 1 / (1 + (P.x ** 2 + (P.y - 126) ** 2) / 169)); }
export function quiet() { taps = []; hum = [0, 0]; beat(); }

/** can a trigger be made to resist: by its own motor, or if not, in the rumble */
export const resists = () => set.push && (own.connected() && five() || set.rumble > 0 && can());
/** What the right trigger is up against, once a frame. v: something that is held back. It has to be pulled all the way, and strains in the hand; where the page can speak to the controller itself the trigger pushes back, and then gives.
 *  show: only to let somebody try it. */
export function against(v, show = false) {
  const was = hard; hard = !!v && resists() && (show || pad.on && now() - pad.at < 60000); if (was && !hard && pad.pull > .25) pad.fresh = false;          // whoever turns away with it half down does not open the next thing
  pad.need = hard ? .9 : .4; own.stiff(hard && five());
}
/** What hums in a place, once a frame: the generators in the wreck, the screens the Host is made of, the washing machines, five hundred markers at their lines, the lift, and the Monument.
 *  A hand stops feeling what goes on and on; so does this, to about a third in half a minute, and it is fresh again soon after you walk away.
 *  P: where you stand; o: { time, still: a page is open, lift: its speed, stone: how far off its wall is } */
export function room(dt, name, P, o) {
  let h = 0, l = 0, here = 0; if (pad.on && !o.still && now() - pad.at < 40000) {
    const far = (x, y, k) => 1 / (1 + ((P.x - x) ** 2 + (P.y - y) ** 2) / (k * k)), add = (a, b, there = Math.max(a, b)) => { h = Math.max(h, a); l = Math.max(l, b); here = Math.max(here, there); };
    if (name === 'wing') { add(.34 * far(-20.4, 16.7, 5), .10 * far(-20.4, 16.7, 5)); add(.04 * far(0, 126, 13), .19 * far(0, 126, 13)); }
    if (name === 'ground') { const w = far(10, 17, 3); add(.30 * w * (.6 + .4 * Math.sin(o.time * 5.34)), .06 * w, w * .3); }
    if (name === 'dining') { const u = o.time % 4 / 4; add(0, u < .45 ? .20 * Math.sqrt(Math.sin(u / .45 * Math.PI)) : 0, 1); }
    if (o.stone !== undefined) { const w = 1 / (1 + (o.stone / 7) ** 2); add(.24 * w, 0); } if (o.lift > .05) add(Math.min(.34, .10 + .035 * o.lift), .05);
    if (Math.max(h, l) < .03) h = l = 0;
  }
  used += ((here > .03 ? 1 : 0) - used) * Math.min(1, dt / (here > .03 ? 14 : 5)); const k = 1 - .68 * used, p = hard && !pad.b[7] ? Math.max(0, Math.min(1, (pad.pull - .12) / .7)) : 0; hum = [Math.max(h * k, p && .08 + .52 * p * p), Math.max(l * k, .30 * p)]; if (taps.length || hum[0] || hum[1] || out[0] || out[1]) beat();
}
document.addEventListener('visibilitychange', () => { if (document.hidden) quiet(); }); addEventListener('padlost', () => { taps = []; hum = out = [0, 0]; till = 0; });
