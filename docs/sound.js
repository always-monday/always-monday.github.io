'use strict';
/* The kitchen, heard. Everything is synthesised; each blow, rub and turn is placed on the phase of the picture. */
window.RoomSound = () => {
  const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return null;
  const ac = new AC(), out = ac.createGain(), lim = ac.createDynamicsCompressor(); out.gain.value = 0; out.connect(lim).connect(ac.destination);
  const R = Math.random, buf = (sec, fn) => { const b = ac.createBuffer(1, sec * ac.sampleRate, ac.sampleRate), d = b.getChannelData(0); fn(d); return b };
  const white = buf(3, d => { for (let i = 0; i < d.length; i++) d[i] = R() * 2 - 1 }), brown = buf(4, d => { let y = 0; for (let i = 0; i < d.length; i++) { y = (y + (R() * 2 - 1) * .02) / 1.02; d[i] = y * 3.2 } });
  // a small stone-floored room
  const hall = ac.createConvolver(); hall.buffer = (() => { const n = .42 * ac.sampleRate | 0, b = ac.createBuffer(2, n, ac.sampleRate); for (let c = 0; c < 2; c++) { const d = b.getChannelData(c); let y = 0; for (let i = 0; i < n; i++) { y += ((R() * 2 - 1) - y) * .45; d[i] = y * Math.pow(1 - i / n, 3.2) } } return b })(); const wet = ac.createGain(); wet.gain.value = .35; hall.connect(wet).connect(out);
  const bus = ac.createGain(); bus.connect(out); bus.connect(hall);
  const filt = (type, f, q = 1) => { const n = ac.createBiquadFilter(); n.type = type; n.frequency.value = f; n.Q.value = q; return n };
  function bed(b, ...fs) { const s = ac.createBufferSource(), g = ac.createGain(); s.buffer = b; s.loop = true; g.gain.value = 0; let n = s; for (const f of fs) n = n.connect(f); n.connect(g).connect(bus); s.start(0, R() * 2); return g.gain }
  const to = (p, v, t = .12) => p.setTargetAtTime(v, ac.currentTime, t);
  function puff({ f = 800, q = 1, type = 'bandpass', g = .3, a = .004, d = .12, src = white, rate = 1, at = 0, f1 }) { const t = ac.currentTime + at, s = ac.createBufferSource(), n = filt(type, f, q), e = ac.createGain(); s.buffer = src; s.playbackRate.value = rate; if (f1) n.frequency.exponentialRampToValueAtTime(f1, t + d); e.gain.setValueAtTime(0, t); e.gain.linearRampToValueAtTime(g, t + a); e.gain.exponentialRampToValueAtTime(.0002, t + a + d); s.connect(n).connect(e).connect(bus); s.start(t, R() * 2); s.stop(t + a + d + .05) }
  function ping(f, g, d, at = 0, type = 'sine', f1) { const t = ac.currentTime + at, o = ac.createOscillator(), e = ac.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); if (f1) o.frequency.exponentialRampToValueAtTime(f1, t + d); e.gain.setValueAtTime(0, t); e.gain.linearRampToValueAtTime(g, t + .002); e.gain.exponentialRampToValueAtTime(.0002, t + d); o.connect(e).connect(bus); o.start(t); o.stop(t + d + .02) }
  const fire = bed(brown, filt('bandpass', 260, .5)), gas = bed(white, filt('highpass', 5200), filt('lowpass', 9000)), water = bed(white, filt('bandpass', 1500, .8)), rub = bed(white, filt('bandpass', 1900, 1.2)), wood = bed(brown, filt('bandpass', 130, 2.2)), wind = bed(brown, filt('lowpass', 420));
  // the mangle's dry axle
  const ax = ac.createOscillator(), axf = filt('bandpass', 900, 9), axg = ac.createGain(); ax.type = 'sawtooth'; ax.frequency.value = 74; axg.gain.value = 0; ax.connect(axf).connect(axg).connect(bus); ax.start();
  // the wireless: a voice too far away to make out
  const vo = ac.createOscillator(), vg = ac.createGain(), vb = ac.createGain(), box = filt('bandpass', 1150, .6); vo.type = 'sawtooth'; vo.frequency.value = 118; vg.gain.value = 0; vb.gain.value = 0; const F = [filt('bandpass', 520, 6), filt('bandpass', 1350, 8), filt('bandpass', 2450, 9)]; F.forEach((f, i) => { const g = ac.createGain(); g.gain.value = [1, .55, .25][i]; vo.connect(f).connect(g).connect(vg) }); vg.connect(box).connect(vb).connect(bus); vo.start(); const mains = ac.createOscillator(), mg = ac.createGain(); mains.frequency.value = 100; mg.gain.value = 0; mains.connect(mg).connect(bus); mains.start();
  // an electric motor: the cleaner of 1970, the small one that cleans by itself, the arm
  const mo = ac.createOscillator(), mf = filt('lowpass', 900, 1.2), mv = ac.createGain(), air = bed(white, filt('bandpass', 1100, .5)); mo.type = 'sawtooth'; mo.frequency.value = 148; mv.gain.value = 0; mo.connect(mf).connect(mv).connect(bus); mo.start();
  const MOTOR = { c06: [148, .05, .11], d04: [310, .006, .016], e01: [205, .002, .003], e02: [205, .0015, .002], e03: [205, .002, .003], e04: [205, .002, .003] }, SCREEN = { b08: .30, c08: .16, c09: .28 }, HISS = { c02: .012, d06: .020, e02: .012 };
  let on = false, last = {}, syll = 0, tick = 0, bulb = 0, gasOn = 1, coin = false;
  const thump = () => { ping(92, .55, .16, 0, 'sine', 52); puff({ f: 420, q: .7, g: .34, d: .09, src: brown }); puff({ f: 1100, f1: 420, q: .9, g: .20, d: .26, at: .05 }) };
  const drip = () => ping(700 + R() * 900, .03, .05, 0, 'sine', 1500 + R() * 900);
  const HITS = { a05: [[.98, thump]], a12: [[.5, () => puff({ f: 1700, q: .5, g: .05, d: .2 })]], a08: [[.4, () => { ping(3100, .012, .12); puff({ f: 2600, q: 2, g: .02, d: .07 }) }]], b05: [[.4, () => { ping(3100, .012, .12); puff({ f: 2600, q: 2, g: .02, d: .07 }) }]], a04: [[.5, () => puff({ f: 1300, q: 1, g: .05, d: .16 })]], a01: [[.35, () => { puff({ f: 900, q: 1.4, g: .14, d: .05 }); puff({ f: 500, q: 1, g: .12, d: .09, at: .07 }) }]], b02: [[.35, () => { puff({ f: 900, q: 1.4, g: .14, d: .05 }); puff({ f: 500, q: 1, g: .12, d: .09, at: .07 }) }]] };
  const stir = [[.25, () => puff({ f: 620, q: 2.2, g: .07, d: .12 })], [.75, () => puff({ f: 540, q: 2.2, g: .06, d: .12 })]]; HITS.a11 = HITS.b10 = stir; HITS.a09 = HITS.b09 = [[.5, () => puff({ f: 1500, q: .5, g: .06, d: .22 })]];      // a wooden spoon in an iron pot; damp cloth shaken out
  HITS.c02 = HITS.d06 = [[.25, () => puff({ f: 1500, q: 1.6, g: .05, d: .10 })], [.75, () => puff({ f: 1300, q: 1.6, g: .045, d: .10 })]]; HITS.d07 = [[.5, () => puff({ f: 1700, q: .5, g: .05, d: .2 })]]; HITS.d01 = [[.45, () => puff({ f: 900, q: .6, g: .07, d: .2 })]]; HITS.c07 = [[.3, () => ping(2700, .008, .10)]]; HITS.f02 = [[.5, () => { ping(2500, .014, .12); ping(3350, .008, .09, .02) }]];
  const wet_ = { a02: .11, a03: .16, c01: .07, c07: .05, e03: .05, e05: .035 }, RUB = { a06: [.13, 2], b03: [.12, 2], a10: [.10, 1], b06: [.035, 1], b07: [.03, 1], c07: [.05, 1], c08: [.028, 1], e01: [.030, 1], e03: [.05, 1] }, TURN = { a07: 1, b04: 1 };
  document.addEventListener('visibilitychange', () => { if (document.hidden) ac.suspend(); else if (on) ac.resume() });
  return {
    toggle() { on = !on; ac.resume(); to(out.gain, on ? .9 : 0, .15); return on },
    update(v, { playing, mode, dt, clip, passing }) {
      if (!on) return; const w = v.w, c = v.a.clip, live = playing && !!c && !!clip, ph = live ? clip.loop ? ((v.a.t * clip.fps) / clip.n) % 1 : Math.min(.999, (v.a.t * clip.fps) / clip.n) : 0, k = c, was = last.k === k ? last.ph : ph, crossed = x => live && ((was < x && ph >= x) || (ph < was && (was < x || ph >= x)) && was !== ph), coal = (v.year ?? 1900) < 1958, fk = coal ? Math.min(1, w.fire[1]) : 0, day = !passing;
      to(fire, .10 * fk); if (R() < dt * 7 * fk) puff({ f: 1500 + R() * 3500, q: 2, g: .02 + .10 * R() ** 4, a: .001, d: .008 + .03 * R() });
      const go = (v.year ?? 1900) < 1934 && w.gas[1] > .3; to(gas, go ? .010 : live && HISS[k] || 0, .05); if (go && !gasOn) puff({ f: 700, f1: 300, q: .6, g: .22, d: .16 }); gasOn = go;
      const b = w.bulb[1] > .4; if (b !== !!bulb && Math.abs(w.bulb[1] - bulb) > .3) { puff({ f: 2400, q: 1.5, g: .5, a: .0008, d: .018 }); ping(1500, .10, .03, .004, 'square'); puff({ f: 900, q: 2, g: .25, a: .001, d: .03, at: .012 }) } bulb = b ? w.bulb[1] : 0; to(mg.gain, b ? .0035 : 0);
      to(water, live && wet_[k] ? wet_[k] * (clip.loop ? 1 : ph < .75 ? Math.min(1, ph * 6) : 0) : 0, .06); if (live && wet_[k] && R() < dt * 16) drip();
      const r = live && RUB[k]; to(rub, r ? r[0] * Math.abs(Math.sin(Math.PI * r[1] * ph)) ** 1.5 : 0, .03);
      const t = live && TURN[k]; to(wood, t ? .30 + .12 * Math.sin(2 * Math.PI * ph) : 0, .06); to(axg.gain, t ? .05 * Math.max(0, Math.sin(2 * Math.PI * ph + .6)) ** 3 : 0, .03); if (t) to(ax.frequency, 66 + 16 * Math.sin(2 * Math.PI * ph), .05);
      if (HITS[k]) for (const [x, f] of HITS[k]) if (crossed(x)) f();
      if (k === 'a13' && live) { if (!coin && ph > .5) { coin = true; ping(4300, .06, .22); ping(5700, .04, .16, .03); } } else coin = false;
      const talk = live && !!SCREEN[k]; to(vb.gain, talk ? SCREEN[k] : 0, .2); if (talk && (syll -= dt) < 0) { const gap = R() < .14; syll = gap ? .25 + R() * .3 : .09 + R() * .13; to(vg.gain, gap ? 0 : .5 + R() * .5, .022); to(vo.frequency, 104 + R() * 36 - (gap ? 14 : 0), .05); to(F[0].frequency, 320 + R() * 420, .03); to(F[1].frequency, 950 + R() * 1100, .03) }
      const m = live && MOTOR[k]; to(mv.gain, m ? m[1] : 0, .10); to(air, m ? m[2] : 0, .10); if (m) to(mo.frequency, m[0] * (1 + .03 * Math.sin(2 * Math.PI * ph)), .06);
      if (live && (k === 'd03' && R() < dt * 7 || k === 'f01' && R() < dt * 4)) puff({ f: 2300 + R() * 900, q: 3, g: .018 + .014 * R(), a: .001, d: .02 });
      if (day && mode === 'play' && playing && (tick -= dt) < 0) { tick = .5; last.tk = !last.tk; puff({ f: last.tk ? 3100 : 2500, q: 6, g: .035, a: .0008, d: .014 }) }
      to(wind, passing || mode === 'years' ? .14 : 0, .3); last.k = k; last.ph = ph;
    }
  };
};
