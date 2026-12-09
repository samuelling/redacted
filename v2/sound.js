// Sound for the house: six kinds of room tone, one to a room, made in the browser as the visitor walks.
//
//   cello        a low string drone, bowed, in a long reverb                  (CC0 cello section samples)
//   musicbox     nursery tunes put into the minor, on a music box that keeps running down
//   pads         slow synthesizer pads over a pulse, after the horror scores of the late seventies
//   caribbean    steel pan, bass and shaker, heard as if from the next room
//   playground   children playing in a playground, somewhere outside           (a CC0 field recording)
//   voices       chords played on one sung note, in reverb and delay           (a CC0 recording of a held note)
//
// Everything but the three recordings is synthesised. A cue is a function that writes the next bar of itself onto the
// audio clock; the page calls tick() a few times a second and each cue stays half a second ahead. The same code runs in
// an OfflineAudioContext, which is how the cues are checked and how previews are made (see preview()).

export const ROOM_CUE = {
  grounds: 'caribbean',
  halls: 'cello', grand_stair: 'cello', east_room: 'playground', green_room: 'voices', blue_room: 'voices', red_room: 'pads',
  state_dining: 'musicbox', family_dining: 'musicbox', pantry: 'pads',
  center_hall: 'cello', library: 'cello', vault: 'cello', cabinet_room: 'cello',
  doctor: 'pads', map_room: 'pads', theater: 'pads', ww_hall: 'pads', kitchen: 'pads', press_room: 'pads',
  china_room: 'musicbox', vermeil: 'playground', roosevelt_room: 'playground',
  oval_office: 'voices', dip_room: 'caribbean', bath: 'caribbean', east_wing: 'caribbean',
  hall2: 'cello', landing2: 'cello', lincoln: 'cello',
  bedroom2: 'musicbox', master: 'musicbox', queens: 'voices', yellow_oval: 'voices',
  treaty: 'playground', west_sitting: 'playground', gym: 'caribbean',
  hall3: 'cello', landing3: 'cello', solarium: 'voices', mirror_room: 'voices', store_room: 'pads', fan_room: 'pads', game_room: 'musicbox', control_room: 'pads', linen_room: 'playground',
  b_hall: 'pads', b_landing: 'cello', plant: 'pads', switch_room: 'pads', tank_room: 'voices', stores: 'caribbean', workshop: 'playground',
  s_hall: 'cello', s_landing: 'pads', s_office: 'pads', s_bed: 'musicbox', s_kitchen: 'caribbean', s_sitting: 'voices', s_sundry: 'playground',
};
export const CUE_NAME = { cello: 'cello drone', musicbox: 'music box', pads: 'synthesizer pads', caribbean: 'steel pan', playground: 'a playground', voices: 'voices' };
const SAMPLES = { cello_D2: 'cello_D2.mp3', cello_A2: 'cello_A2.mp3', cello_F2: 'cello_F2.mp3', cello_C3: 'cello_C3.mp3', voice: 'voice_G3.mp3', playground: 'playground.mp3' };

const st = (n) => Math.pow(2, n / 12);
function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

export class Sound {
  constructor(ctx, base = 'data/audio/') {
    this.ctx = ctx; this.base = base; this.buf = {}; this.cues = {}; this.cur = null; this.r = rng(1987);
    const c = ctx;
    this.master = c.createGain(); this.master.gain.value = .9;
    const lim = c.createDynamicsCompressor(); lim.threshold.value = -10; lim.knee.value = 8; lim.ratio.value = 6; lim.attack.value = .004; lim.release.value = .25;
    this.master.connect(lim); lim.connect(c.destination);
    // one long room: decaying noise that darkens as it dies
    const len = Math.floor(c.sampleRate * 5.2), ir = c.createBuffer(2, len, c.sampleRate), r = rng(7);
    for (let ch = 0; ch < 2; ch++) { const d = ir.getChannelData(ch); let lp = 0; for (let i = 0; i < len; i++) { const t = i / len, k = .08 + .5 * Math.pow(1 - t, 3); lp += k * ((r() * 2 - 1) - lp); d[i] = lp * Math.pow(1 - t, 2.2) * Math.exp(-t * 3.2) * (i < 600 ? i / 600 : 1); } }
    this.verb = c.createConvolver(); this.verb.buffer = ir; const vg = c.createGain(); vg.gain.value = 1.6; this.verb.connect(vg); vg.connect(this.master);
    // an echo that feeds the room
    this.echo = c.createDelay(2); this.echo.delayTime.value = .47; const fb = c.createGain(); fb.gain.value = .5; const fl = c.createBiquadFilter(); fl.type = 'lowpass'; fl.frequency.value = 2400;
    this.echo.connect(fl); fl.connect(fb); fb.connect(this.echo); fl.connect(this.verb); const eg = c.createGain(); eg.gain.value = .5; fl.connect(eg); eg.connect(this.master);
    for (const [name, o] of Object.entries(CUES)) this.cues[name] = this.bus(name, o);
  }

  bus(name, o) {
    const c = this.ctx, inp = c.createGain(), tone = c.createBiquadFilter(), out = c.createGain(); tone.type = 'lowpass'; tone.frequency.value = o.lp || 16000; out.gain.value = 0;
    inp.connect(tone); tone.connect(out); const dry = c.createGain(), wet = c.createGain(), ech = c.createGain(); dry.gain.value = o.dry; wet.gain.value = o.wet; ech.gain.value = o.echo || 0;
    out.connect(dry); dry.connect(this.master); out.connect(wet); wet.connect(this.verb); out.connect(ech); ech.connect(this.echo);
    return { name, o, inp, out, next: 0, on: false, s: {}, r: rng(name.length * 977 + 13) };
  }

  async load() {
    await Promise.all(Object.entries(SAMPLES).map(async ([k, f]) => {
      try { const a = await (await fetch(this.base + f)).arrayBuffer(); this.buf[k] = await this.ctx.decodeAudioData(a); } catch (e) { /* the cue falls back to its synthesiser, or stays silent */ }
    }));
  }

  // -------- the page's side
  setCue(name, fade = 2.6) {
    if (name === this.cur) return; const t = this.ctx.currentTime;
    for (const q of Object.values(this.cues)) {
      const on = q.name === name;
      if (on && !q.on) { q.on = true; q.next = Math.max(q.next, t + .06); q.out.gain.cancelScheduledValues(t); q.out.gain.setTargetAtTime(q.o.level, t, fade / 3); }
      if (!on && q.on) { q.on = false; q.out.gain.cancelScheduledValues(t); q.out.gain.setTargetAtTime(0, t, fade / 3); }
    }
    this.cur = name;
  }

  tick() { const t = this.ctx.currentTime; for (const q of Object.values(this.cues)) if (q.on) { let n = 0; while (q.next < t + .5 && n++ < 8) q.next = q.o.step(this, q, q.next); } }

  mute(m) { this.master.gain.setTargetAtTime(m ? 0 : .9, this.ctx.currentTime, .15); }

  // -------- for an OfflineAudioContext: write `seconds` of one cue from time zero
  preview(name, seconds) { const q = this.cues[name]; q.out.gain.setValueAtTime(0, 0); q.out.gain.linearRampToValueAtTime(q.o.level, 1.5); q.next = .05; while (q.next < seconds) q.next = q.o.step(this, q, q.next); }

  // -------- voices the cues share
  env(g, t, peak, a, hold, rel) { g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(peak, t + a); g.gain.setValueAtTime(peak, t + a + hold); g.gain.linearRampToValueAtTime(0, t + a + hold + rel); }

  sample(q, key, t, { rate = 1, offset = 0, dur = 4, a = .5, rel = 1, gain = 1, loop = null, pan = 0 } = {}) {
    const b = this.buf[key]; if (!b) return false; const c = this.ctx, s = c.createBufferSource(), g = c.createGain(); s.buffer = b; s.playbackRate.value = rate;
    if (loop) { s.loop = true; s.loopStart = loop[0]; s.loopEnd = Math.min(loop[1], b.duration - .05); }
    this.env(g, t, gain, a, Math.max(0, dur - a - rel), rel); let node = g; if (pan && c.createStereoPanner) { const p = c.createStereoPanner(); p.pan.value = pan; g.connect(p); node = p; }
    s.connect(g); node.connect(q.inp); s.start(t, Math.min(offset, b.duration - .1)); s.stop(t + dur + .05); return true;
  }

  osc(q, t, type, f, { peak = .2, a = .005, dec = .4, dur = null, detune = 0, to = null, glide = null } = {}) {
    const c = this.ctx, o = c.createOscillator(), g = c.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); o.detune.value = detune;
    if (glide) o.frequency.exponentialRampToValueAtTime(f * glide[0], t + glide[1]);
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(peak, t + a);
    const end = dur == null ? t + a + dec * 5 : t + dur;
    if (dur == null) g.gain.setTargetAtTime(0, t + a, dec); else { g.gain.setValueAtTime(peak, Math.max(t + a, end - dec)); g.gain.linearRampToValueAtTime(0, end); }
    o.connect(g); g.connect(to || q.inp); o.start(t); o.stop(end + .02); return g;
  }

  noise(q, t, { peak = .1, dec = .05, type = 'highpass', f = 6000, Q = .7, to = null } = {}) {
    const c = this.ctx; if (!this.nz) { const n = c.sampleRate, b = c.createBuffer(1, n, n), d = b.getChannelData(0), r = rng(3); for (let i = 0; i < n; i++) d[i] = r() * 2 - 1; this.nz = b; }
    const s = c.createBufferSource(), fl = c.createBiquadFilter(), g = c.createGain(); s.buffer = this.nz; s.loop = true; fl.type = type; fl.frequency.value = f; fl.Q.value = Q;
    g.gain.setValueAtTime(peak, t); g.gain.setTargetAtTime(0, t, dec); s.connect(fl); fl.connect(g); g.connect(to || q.inp); s.start(t, this.r() * .9); s.stop(t + dec * 6 + .02);
  }
}

// ------------------------------------------------------------------ cello: a drone on D, bowed in overlapping breaths
function cello(S, q, t) {
  const r = q.r, has = S.buf.cello_D2;
  const voice = (key, rate, gain, pan) => {
    if (has) S.sample(q, key, t + r() * .6, { rate: rate * st((r() - .5) * .12), offset: .3 + r() * 1.2, dur: 6.4, a: 2.3, rel: 2.7, gain, pan });
    else { const f = { cello_D2: 73.42, cello_A2: 110, cello_F2: 87.31, cello_C3: 130.81 }[key] * rate; for (const d of [-7, 6]) S.osc(q, t, 'sawtooth', f, { peak: gain * .12, a: 2.3, dec: 2.7, dur: 6.4, detune: d }); }
  };
  voice('cello_D2', 1, .9, -.15); if (r() < .85) voice('cello_A2', 1, .6, .2);
  const c = r(); if (c < .22) voice('cello_F2', 1, .42, .35); else if (c < .4) voice('cello_D2', 2, .3, -.35); else if (c < .52) voice('cello_C3', 1, .34, .3); else if (c < .6) voice('cello_A2', .5, .5, 0);
  return t + 3.3 + r() * .5;
}

// ------------------------------------------------------------------ music box: nursery tunes, in the minor, running down
// Traditional tunes, as steps of the scale and beats. They are played on the harmonic minor, so each comes out wrong.
const TUNES = [
  [[0, 1], [0, 1], [4, 1], [4, 1], [5, 1], [5, 1], [4, 2], [3, 1], [3, 1], [2, 1], [2, 1], [1, 1], [1, 1], [0, 2], [4, 1], [4, 1], [3, 1], [3, 1], [2, 1], [2, 1], [1, 2], [4, 1], [4, 1], [3, 1], [3, 1], [2, 1], [2, 1], [1, 2], [0, 1], [0, 1], [4, 1], [4, 1], [5, 1], [5, 1], [4, 2], [3, 1], [3, 1], [2, 1], [2, 1], [1, 1], [1, 1], [0, 2]],
  [[0, 1], [1, 1], [2, 1], [0, 1], [0, 1], [1, 1], [2, 1], [0, 1], [2, 1], [3, 1], [4, 2], [2, 1], [3, 1], [4, 2], [4, .5], [5, .5], [4, .5], [3, .5], [2, 1], [0, 1], [4, .5], [5, .5], [4, .5], [3, .5], [2, 1], [0, 1], [0, 1], [-3, 1], [0, 2], [0, 1], [-3, 1], [0, 2]],
  [[4, 1.5], [5, .5], [4, 1], [3, 1], [2, 1], [3, 1], [4, 2], [1, 1], [2, 1], [3, 2], [2, 1], [3, 1], [4, 2], [4, 1.5], [5, .5], [4, 1], [3, 1], [2, 1], [3, 1], [4, 2], [1, 2], [4, 2], [2, 1], [0, 3]],
  [[2, 1], [1, 1], [0, 1], [1, 1], [2, 1], [2, 1], [2, 2], [1, 1], [1, 1], [1, 2], [2, 1], [4, 1], [4, 2], [2, 1], [1, 1], [0, 1], [1, 1], [2, 1], [2, 1], [2, 1], [2, 1], [1, 1], [1, 1], [2, 1], [1, 1], [0, 4]],
  [[2, .5], [2, .5], [4, 2], [2, .5], [2, .5], [4, 2], [2, .5], [4, .5], [7, 1], [6, 1], [5, 1], [5, 1], [4, 1], [1, .5], [2, .5], [3, 1], [1, 1], [1, .5], [2, .5], [3, 2], [1, .5], [3, .5], [6, .5], [5, .5], [4, 1], [6, 1], [7, 2]],
];
const HM = [0, 2, 3, 5, 7, 8, 11];
const deg = (d) => 12 * Math.floor(d / 7) + HM[((d % 7) + 7) % 7];
function tine(S, q, t, f, v = 1) {
  const tau = Math.min(1.1, .55 * Math.sqrt(880 / f));
  S.osc(q, t, 'sine', f, { peak: .22 * v, a: .002, dec: tau }); S.osc(q, t, 'sine', f * 2.01, { peak: .05 * v, a: .002, dec: tau * .35 }); S.osc(q, t, 'sine', f * 6.27, { peak: .035 * v, a: .001, dec: .035 });
  S.noise(q, t, { peak: .02 * v, dec: .006, type: 'bandpass', f: 5200, Q: 2 });
}
function musicbox(S, q, t) {
  const s = q.s, r = q.r;
  if (!s.tune || s.i >= s.tune.length) {                 // wound up again: another tune, another key, and a pause while the spring is turned
    const first = !s.tune; s.tune = TUNES[Math.floor(r() * TUNES.length)]; s.i = 0; s.root = 880 * st([0, -2, 3, -4][Math.floor(r() * 4)]); s.beat = .44 + r() * .08; s.slow = 1; s.wow = r() * 6;
    if (!first) { const w = t + 1.2; for (let k = 0; k < 7; k++) S.noise(q, w + k * .21, { peak: .012, dec: .02, type: 'bandpass', f: 1800, Q: 3 }); return t + 3.4 + r() * 2; }
  }
  const [d, beats] = s.tune[s.i], f = s.root * st(deg(d)) * (1 + .004 * Math.sin(s.wow + t * 1.7));
  tine(S, q, t, f, .9 + r() * .2);
  if (s.i % 4 === 0 || beats >= 2) tine(S, q, t + .012, s.root * st(deg(d - 2) - 12), .55);                 // the comb's lower teeth: a third below, an octave down
  if (beats >= 2 && r() < .6) tine(S, q, t + s.beat * s.slow, s.root * st(deg(d + 2)), .4);
  s.i++; s.slow *= 1.012 + (s.i > s.tune.length - 8 ? .035 : 0);                                       // the spring runs down, and at the end it nearly stops
  return t + beats * s.beat * s.slow * (1 + (r() - .5) * .03);
}

// ------------------------------------------------------------------ pads: a pulse, a slow chord, a figure that does not resolve
const PAD_CHORDS = [[0, 3, 7], [0, 3, 7], [-4, 0, 3], [0, 3, 7], [5, 8, 12], [0, 3, 7], [-1, 3, 6], [-1, 2, 6]];      // i i VI i iv i, then two bars leaning on the leading note
function pads(S, q, t) {
  const s = q.s, r = q.r, c = S.ctx, bar = 2.6, e8 = bar / 8, root = 82.41; s.bar = (s.bar || 0);
  const ch = PAD_CHORDS[s.bar % PAD_CHORDS.length], low = root * st(ch[0] < -2 ? ch[0] + 12 : ch[0]) / (ch[0] > 4 ? 2 : 1);
  if (!s.lp) { s.lp = c.createBiquadFilter(); s.lp.type = 'lowpass'; s.lp.frequency.value = 500; s.lp.Q.value = 5; s.lp.connect(q.inp); s.pf = c.createBiquadFilter(); s.pf.type = 'lowpass'; s.pf.frequency.value = 900; s.pf.Q.value = 1.2; s.pf.connect(q.inp); }
  // the pulse: eighth notes on the root, the filter opening and closing over eight bars
  const open = 260 + 520 * (.5 - .5 * Math.cos((s.bar % 8) / 8 * Math.PI * 2)); s.lp.frequency.setTargetAtTime(open, t, .8);
  for (let i = 0; i < 8; i++) { const tt = t + i * e8, acc = i % 4 === 0 ? 1 : .72; S.osc(q, tt, 'sawtooth', low, { peak: .16 * acc, a: .004, dec: .09, to: s.lp }); S.osc(q, tt, 'square', low / 2, { peak: .1 * acc, a: .004, dec: .11, to: s.lp }); }
  // the pad: each chord swells in under the last
  s.pf.frequency.setTargetAtTime(700 + 900 * r(), t, 1.5);
  for (const n of ch) for (const d of [-9, 0, 8]) S.osc(q, t, 'sawtooth', root * 2 * st(n), { peak: .028, a: 1.1, dec: 1.4, dur: bar + 1.3, detune: d, to: s.pf });
  // the figure: high, dry, an eighth-note pattern over the chord, every other pair of bars
  if (s.bar % 4 < 2 || s.bar % 16 > 11) { const tones = [ch[0] + 12, ch[2] + 12, ch[1] + 24, ch[2] + 12, ch[0] + 24, ch[2] + 12, ch[1] + 24, ch[2] + 12];
    for (let i = 0; i < 8; i++) { const f = root * 2 * st(tones[i]), tt = t + i * e8; S.osc(q, tt, 'triangle', f, { peak: .075, a: .003, dec: .13 }); S.osc(q, tt, 'sine', f * 2, { peak: .03, a: .003, dec: .07 }); } }
  // now and then something scrapes
  if (s.bar % 16 === 15) { const g = c.createGain(); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.05, t + bar * .95); g.gain.linearRampToValueAtTime(0, t + bar); const f = c.createBiquadFilter(); f.type = 'bandpass'; f.Q.value = 6; f.frequency.setValueAtTime(400, t); f.frequency.exponentialRampToValueAtTime(5200, t + bar); f.connect(g); g.connect(q.inp); S.noise(q, t, { peak: 1, dec: bar, f: 300, to: f }); }
  s.bar++; return t + bar;
}

// ------------------------------------------------------------------ caribbean: steel pan over bass and shaker
const MAJ = [0, 2, 4, 5, 7, 9, 11], CAR_CH = [[0, 2, 4], [3, 5, 7], [4, 6, 8], [0, 2, 4], [0, 2, 4], [5, 7, 9], [3, 5, 7], [4, 6, 8]];      // I IV V I  I vi IV V, as scale steps
const RHY = [[1, 0, 1, 1, 0, 1, 1, 0], [1, 1, 0, 1, 0, 1, 0, 1], [1, 0, 0, 1, 1, 0, 1, 0], [0, 1, 1, 0, 1, 1, 0, 1], [1, 0, 1, 0, 0, 1, 1, 1]];
const mj = (d) => 12 * Math.floor(d / 7) + MAJ[((d % 7) + 7) % 7];
function pan(S, q, t, f, v = 1, long = false) {
  const d = long ? .7 : .42;
  S.osc(q, t, 'sine', f, { peak: .2 * v, a: .003, dec: d, glide: [.994, .05] }); S.osc(q, t, 'sine', f * 2, { peak: .11 * v, a: .003, dec: d * .55 }); S.osc(q, t, 'sine', f * 3.01, { peak: .04 * v, a: .002, dec: d * .2 });
}
function caribbean(S, q, t) {
  const s = q.s, r = q.r, beat = .577, e8 = beat / 2, bar = beat * 4, C4 = 261.63; s.bar = (s.bar || 0); if (s.at == null) s.at = 9;
  const ch = CAR_CH[s.bar % CAR_CH.length], sw = (i) => (i % 2 ? .035 : 0);                                // the off-beats sit a little late
  // lead: a syncopated line that leans on the chord at the start of each bar, sometimes doubled a third below
  const rh = RHY[Math.floor(r() * RHY.length)], rest = s.bar % 8 === 7 && r() < .5;
  for (let i = 0; i < 8 && !rest; i++) if (rh[i]) {
    const onChord = i === 0 || i === 4 || r() < .35; let d = s.at + Math.round((r() - .5) * 4); d = Math.max(3, Math.min(13, d));
    if (onChord) d = ch.map((x) => x + 7 * Math.round((d - x) / 7)).sort((a, b) => Math.abs(a - d) - Math.abs(b - d))[0];
    s.at = d; const tt = t + i * e8 + sw(i), last = i === 7 || !rh[i + 1] && !rh[i + 2]; pan(S, q, tt, C4 * st(mj(d)), .8 + r() * .25, last);
    if (r() < .3) pan(S, q, tt, C4 * st(mj(d - 2)), .5, last);
    if (last && r() < .5) for (let k = 1; k < 5; k++) pan(S, q, tt + k * e8 / 3, C4 * st(mj(d)), .42 - k * .05);        // a roll on a held note
  }
  // the strum: two notes of the chord on every off-beat
  for (let b = 0; b < 4; b++) { const tt = t + b * beat + e8 + .035; pan(S, q, tt, C4 / 2 * st(mj(ch[1] + 7)), .3); pan(S, q, tt, C4 / 2 * st(mj(ch[2] + 7)), .3); }
  // bass: the root, the root again early, the fifth
  const lo = C4 / 4 * st(mj(ch[0])) * (ch[0] > 4 ? .5 : 1);
  for (const [bt, mul] of [[0, 1], [1.5, 1], [3, 1.5]]) { S.osc(q, t + bt * beat, 'sine', lo * mul, { peak: .3, a: .008, dec: .17 }); S.osc(q, t + bt * beat, 'triangle', lo * mul * 2, { peak: .05, a: .008, dec: .1 }); }
  // shaker in sixteenths, a low drum answering in the second half, and a wood block on a two-bar pattern
  for (let i = 0; i < 16; i++) S.noise(q, t + i * e8 / 2 + (i % 2 ? .012 : 0), { peak: i % 4 === 2 ? .05 : .022, dec: .018, f: 7000 });
  for (const bt of [2.5, 3, 3.5]) S.osc(q, t + bt * beat + sw(1), 'sine', bt === 3 ? 196 : 247, { peak: .16, a: .003, dec: .05, glide: [.8, .06] });
  for (const bt of s.bar % 2 ? [1, 2] : [0, 1.5, 3]) S.osc(q, t + bt * beat, 'sine', 1900, { peak: .05, a: .001, dec: .018 });
  s.bar++; return t + bar;
}

// ------------------------------------------------------------------ playground: a recording, looped across its own ends
function playground(S, q, t) {
  const b = S.buf.playground; if (!b) return t + 4;
  const over = 5, dur = b.duration; S.sample(q, 'playground', t, { dur, a: over, rel: over, gain: 1 }); return t + dur - over;
}

// ------------------------------------------------------------------ voices: one held note, played as chords
const VOX = [[-12, -5, 0, 3, 7], [-4, 0, 3, 7, 10], [-7, 0, 3, 8], [-5, 0, 2, 7], [-12, -5, 0, 3, 10], [-9, -2, 0, 5, 8], [-7, -4, 3, 8, 12], [-5, 2, 6, 9]];
function voices(S, q, t) {
  const s = q.s, r = q.r; s.i = (s.i || 0); const ch = VOX[s.i % VOX.length], len = 8.5 + r() * 2;
  ch.forEach((n, k) => {
    const tt = t + k * .35 + r() * .5, gain = (k === 0 ? .5 : .34) * (n > 8 ? .7 : 1);
    if (!S.sample(q, 'voice', tt, { rate: st(n), offset: .4 + r() * 2, dur: len + 4.5, a: 2.6, rel: 5, gain, loop: [.6, 10.6], pan: (k / (ch.length - 1) - .5) * 1.2 })) {
      // no recording: a sung vowel made of a buzz and three formants
      const c = S.ctx, mix = c.createGain(); S.env(mix, tt, gain * .5, 2.6, len - 3, 5); mix.connect(q.inp);
      for (const [f, Q, g] of [[700, 9, 1], [1150, 10, .5], [2700, 12, .2]]) { const bp = c.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = f; bp.Q.value = Q; const gg = c.createGain(); gg.gain.value = g; bp.connect(gg); gg.connect(mix); for (const d of [-6, 5]) { const o = c.createOscillator(); o.type = 'sawtooth'; o.frequency.value = 196 * st(n); o.detune.value = d; o.connect(bp); o.start(tt); o.stop(tt + len + 5); } }
    }
  });
  s.i++; return t + len;
}

const CUES = {
  cello: { step: cello, level: .8, dry: .5, wet: .55, lp: 2600 },
  musicbox: { step: musicbox, level: .75, dry: .7, wet: .32, echo: .05 },
  pads: { step: pads, level: 1.0, dry: .75, wet: .3, echo: .08, lp: 7000 },
  caribbean: { step: caribbean, level: .5, dry: .5, wet: .4, lp: 3400 },
  playground: { step: playground, level: .85, dry: .45, wet: .45, lp: 5000 },
  voices: { step: voices, level: .72, dry: .3, wet: .7, echo: .5, lp: 6000 },
};
