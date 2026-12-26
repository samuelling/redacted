// The PS5 controller spoken to directly, in browsers that let a page do so (WebHID: Chrome and Edge on a computer) and once the visitor has picked it in the browser's own dialog. Two things need this: the motor in the right
// trigger, which no browser's gamepad interface reaches, and rumble on Windows, where Chrome has none for this controller. Everything else does without.
// The packets are those of Sony's own driver in the Linux kernel (drivers/hid/hid-playstation.c); the trigger's effects are as in SDL and in Nielk1's notes. All it is ever sent: the two weights, and the right trigger.
const SONY = 0x054c, KIND = { 0x0ce6: 'DualSense', 0x0df2: 'DualSense Edge' }, now = () => performance.now();
const FREE = [0x05], STIFF = [0x25, 1 << 2 | 1 << 7, 0, 7];          // the trigger left alone, and one that resists as hard as it can from a fifth of the way down to four fifths, and there gives
let dev = null, air = false, better = false, seq = 0, last = null, at = -1e9, flying = 0, again = false, fails = 0, stop = 0, sent = { h: 0, l: 0, stiff: false }; const want = { ...sent };
export const able = !!navigator.hid;
export const connected = () => !!dev;

// ------------------------------------------------------------------ what it sends: sticks, triggers and buttons. By cable, and over the air the long way (0x31) or the short (0x01)
const axis = v => Math.max(-1, Math.min(1, (v - 127.5) / 127.5)), state = { index: 'ps5', connected: true, id: 'DualSense Wireless Controller (Vendor: 054c Product: 0ce6)', mapping: 'standard', axes: [0, 0, 0, 0], buttons: Array.from({ length: 18 }, () => ({ value: 0 })) };
/** the controller as a gamepad, in the order every browser uses; null while nothing has been heard from it for a second and a half, and then the browser's own word for it will do */
export function heard() {
  if (!dev || !last || now() - at > 1500) return null; const { id, d } = last, n = d.byteLength, long = id === 0x31 && n >= 11, o = long ? 1 : 0, short = id === 1 && n < 12; if (!long && id !== 1 || n < 9) return null; const u = i => d.getUint8(o + i);
  const [B, L2, R2] = short ? [[u(4), u(5), u(6)], u(7), u(8)] : [[u(7), u(8), u(9)], u(4), u(5)], hat = B[0] & 15, on = (k, v) => { state.buttons[k].value = +!!v; }; for (let i = 0; i < 4; i++) state.axes[i] = axis(u(i));
  on(0, B[0] & 32); on(1, B[0] & 64); on(2, B[0] & 16); on(3, B[0] & 128); on(4, B[1] & 1); on(5, B[1] & 2); state.buttons[6].value = L2 / 255; state.buttons[7].value = R2 / 255; on(8, B[1] & 16); on(9, B[1] & 32); on(10, B[1] & 64); on(11, B[1] & 128);
  on(12, hat === 7 || hat < 2); on(13, hat > 2 && hat < 6); on(14, hat > 4 && hat < 8); on(15, hat > 0 && hat < 4); on(16, B[2] & 1); on(17, B[2] & 2); return state;
}

// ------------------------------------------------------------------ what it is sent
const CRC = Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? n >>> 1 ^ 0xEDB88320 : n >>> 1; return n >>> 0; });
function packet() {
  const b = new Uint8Array(air ? 77 : 47), c = air ? b.subarray(2, 49) : b, turn = want.h || want.l || sent.h || sent.l;
  if (turn) { c[0] |= 2; if (better) c[38] |= 4; else c[0] |= 1; const k = better ? 255 : 127; c[2] = Math.round(want.l * k); c[3] = Math.round(want.h * k); }          // on the older firmware the same number is twice as strong
  if (want.stiff !== sent.stiff) { c[0] |= 4; c.set(want.stiff ? STIFF : FREE, 10); }
  if (air) { b[0] = seq << 4; seq = seq + 1 & 15; b[1] = 0x10; let r = ~0; for (const v of [0xA2, 0x31, ...b.subarray(0, 73)]) r = r >>> 8 ^ CRC[(r ^ v) & 255]; new DataView(b.buffer).setUint32(73, ~r >>> 0, true); } Object.assign(sent, want); return b;
}
// A few may be on their way at once: a page that draws slowly hears late that one has arrived, and a short thud would not wait. More than that, and only the latest goes when there is room
function send() {
  if (!dev) return; if (flying > 3) { again = true; return; } again = false; flying++; const d = dev;
  d.sendReport(air ? 0x31 : 0x02, packet()).then(() => { fails = 0; }, () => { if (d !== dev) return; if (++fails > 4) { drop(); return; } sent = { h: 1, l: 1, stiff: !want.stiff }; again = true; return new Promise(r => setTimeout(r, 60)); }).then(() => { flying--; if (again && d === dev) send(); });          // one that was lost: everything is said again
}
/** the same two calls a browser's own rumble has */
export const weights = { effects: ['dual-rumble'],
  playEffect(_, { duration, strongMagnitude: h, weakMagnitude: l }) { clearTimeout(stop); stop = setTimeout(() => weights.reset(), duration); want.h = h; want.l = l; send(); return Promise.resolve('complete'); },
  reset() { clearTimeout(stop); if (want.h || want.l || sent.h || sent.l) { want.h = want.l = 0; send(); } return Promise.resolve('complete'); } };
export function stiff(v) { if (!dev || want.stiff === !!v) return; want.stiff = !!v; send(); }

// ------------------------------------------------------------------ taking it, and letting it go
function drop() { const d = dev; dev = last = null; clearTimeout(stop); Object.assign(want, { h: 0, l: 0, stiff: false }); Object.assign(sent, want); if (d) { d.oninputreport = null; d.close?.()?.catch?.(() => {}); dispatchEvent(new Event('ps5')); } }
async function take(d) {
  if (dev || !d || d.vendorId !== SONY || !KIND[d.productId]) return false; if (!d.opened) await d.open(); fails = 0; seq = 0; last = null;
  air = d.collections.some(c => c.outputReports?.some(r => r.reportId === 0x31) || c.inputReports?.some(r => r.reportId === 0x31)); if (air) try { await d.receiveFeatureReport(0x05); } catch (_) {}          // over the air it sends little until this has been asked for
  better = d.productId === 0x0df2; try { const f = await d.receiveFeatureReport(0x20), o = f.getUint8(0) === 0x20 && f.byteLength > 45 ? 0 : -1; better ||= f.getUint16(44 + o, true) >= 0x0215; } catch (_) {}          // from this version on it knows a finer kind of rumble
  d.oninputreport = e => { last = { id: e.reportId, d: e.data }; at = now(); }; dev = d; dispatchEvent(new Event('ps5')); return true;
}
/** Ask. The browser shows its own dialog, and wants a click or a key before it does. Gives 'yes', 'no', 'click' (it was not one) or 'busy' (something else holds the controller) */
export async function ask() {
  let L; try { L = await navigator.hid.requestDevice({ filters: Object.keys(KIND).map(k => ({ vendorId: SONY, productId: +k, usagePage: 1, usage: 5 })) }); } catch (e) { return e?.name === 'SecurityError' ? 'click' : 'no'; } if (!L?.length) return 'no'; try { return await take(L[0]) || dev ? 'yes' : 'no'; } catch (_) { return 'busy'; }
}
/** the one that was picked on an earlier visit, without asking again */
export async function back() { if (!able) return; try { for (const d of await navigator.hid.getDevices()) if (await take(d).catch(() => false)) return; } catch (_) {} }
if (able) { navigator.hid.addEventListener('connect', () => setTimeout(back, 400)); navigator.hid.addEventListener('disconnect', e => { if (e.device === dev) drop(); }); }
// it must never be left stiff, or spinning, for whatever comes after this page
const rest = () => { if (!dev) return; clearTimeout(stop); Object.assign(want, { h: 0, l: 0, stiff: false }); if (sent.h || sent.l || sent.stiff) dev.sendReport(air ? 0x31 : 0x02, packet()).catch(() => {}); }; addEventListener('pagehide', rest); document.addEventListener('visibilitychange', () => { if (document.hidden) rest(); });
