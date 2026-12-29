/* ---------------------------------------------------------------- the short film: 1900 to 2030, and the later it gets the faster it goes */
const FPS = 30, CUTS = [
  { y: 1900, c: 'a01', d: 2.0, off: .5, s: '早上五点，先点炉子' },
  { y: 1900, c: 'a05', d: 1.6, off: .3, s: '洗个衣服，得忙一整天' },
  { y: 1900, c: 'a07', d: 1.4, off: .3, s: '床单拧不动，得用绞衣机' },
  { y: 1900, c: 'a14', d: 1.2, off: .5, s: '晚上点煤气灯补衣服' },
  { light: 2.7 },
  { y: 1935, c: 'b03', d: 1.3, off: .4, s: '衣服还是得手搓' },
  { y: 1935, c: 'b07', d: 1.2, off: 1.5, s: '熨斗的电，从灯头上接' },
  { road: [[0, 1935.02, '', .55], [.35, 1952.6, '', .68], [.45, 1953.3, '买了电视', .68], [1.05, 1953.8, '', .48], [1.25, 1957.6, '', .47], [1.35, 1958.3, '换了煤气灶', .47], [1.95, 1958.8, '', .72], [2.15, 1962.7, '', .74], [2.25, 1963.5, '买了洗衣机', .74], [2.85, 1964, '', .34], [3.0, 1966.7, '', .32], [3.1, 1967.4, '有冰箱和热水了', .32], [3.7, 1967.9, '', .32], [3.85, 1969.98, '', .5]], pan: 10, lead: .4 },
  { y: 1970, c: 'c04', d: 1.3, off: .3, aim: .80, s: '上午洗完衣服，下午上班' },
  { road: [[0, 1970.02, '', .74], [.25, 1977.7, '', .74], [.35, 1978.4, '洗衣机全自动了', .74], [.95, 1978.9, '', .28], [1.1, 1987.7, '', .25], [1.2, 1988.5, '有微波炉了', .25], [1.8, 1989, '', .66], [1.95, 2000.8, '', .66], [2.05, 2001.5, '有电脑了', .66], [2.6, 2002, '', .38], [2.75, 2012.8, '', .36], [2.85, 2013.5, '有洗碗机了', .34], [3.4, 2014, '', .33], [3.6, 2020.98, '', .33]], pan: 10 },
  { y: 2021, c: 'f01', d: 1.1, off: .5, aim: .33, s: '上班上学都在家' },
  { road: [[0, 2021.02, '', .6], [.2, 2022.85, '', .66], [.3, 2023.3, '有扫地机器人了', .66], [.85, 2023.9, '', .5], [.93, 2024.2, '换了电磁炉', .5], [1.45, 2024.4, '', .5], [1.5, 2025.98, '', .5]], pan: 10, night: 1, lead: .6 },
  { y: 2026, c: 'd06', d: .8, off: .2, s: '今天他做饭' },
  { road: [[0, 2026.02, '', .52], [.2, 2029.5, '', .55], [.28, 2029.68, '装了机械臂', .55], [.82, 2029.8, '', .81], [.9, 2029.93, '机器人来了', .81], [1.65, 2029.98, '机器人来了', .81], [1.7, 2029.99, '', .81]], pan: 10, lead: .3 },
  { y: 2030, c: 'e02', d: .75, off: .6, aim: .42, s: '下楼就有早饭' },
  { y: 2030, c: 'e04', d: 1.35, off: 1.25, aim: .585, s: '系围裙的是 Claude，另一个是 GPT' },
  { y: 2030, c: 'e03', d: 2.65, off: .1, aim: [.17, .60, .5], s: '一个洗锅，一个擦地，机械臂炒菜', s2: '瞎猜的，2030 年再看准不准', s2t: 1.4 }];
for (const q of CUTS) if (q.fit) { const z = q.fit / q.road.at(-1)[0]; for (const r of q.road) r[0] *= z }
let filmLen = 0; for (const q of CUTS) { q.d ??= q.light ?? q.road.at(-1)[0]; q.t0 = filmLen; filmLen += q.d }
const FF = Math.round(filmLen * FPS), startOf = q => { let s = 0; for (const k of MON[q.y]) { if (k.c === q.c) return s; s += k.d } throw q.c }, aimOf = (q, l) => q.aim === undefined ? aim(l) ?? (M.clips[q.c].crop[0] + M.clips[q.c].crop[2]) / 2 / M.w : q.aim.length ? lerp(q.aim[0], q.aim[1], smooth(q.aim[2], q.aim[2] + .9, l.t)) : q.aim;
let cx = .5, fpace = 0, fturn = 0;
function cut(q, t, now) { dip = false; landed = 0; const v = monday(q.y, startOf(q) + Math.min(q.off + t, MON[q.y].find(k => k.c === q.c).d - GAP - .001), now); v.b = null; v.x = 0; v.wb = null; v.veil = 0; v.say = q.s2 && t > (q.s2t || 2.05) ? q.s2 : q.s; v.year = q.y; v.cx = aimOf(q, v.a); v.num = q.y; return v }
function filmAt(n) {                                              // the frame n of the film; to be asked for in order
  const now = n / FPS + 20, T = n / FPS, dt = 1 / FPS, k = CUTS.findLastIndex(q => T >= q.t0 - 1e-6), q = CUTS[k], t = T - q.t0, prevQ = CUTS[k - 1], nextQ = CUTS[k + 1];
  if (n === 0) { fpace = 0; fturn = 0 }
  if (q.c) { const v = cut(q, t, now); cx = v.cx; v.first = n === 0; if (k === CUTS.length - 1) v.veil = smooth(q.d - .45, q.d - .05, t); return v }
  let v;
  if (q.light) (t => {                                                  // 1900 to 1935: the gas goes out, somebody finds the switch, and then one sees what the walls look like
    const ON = 2.62, y = t < 1.9 ? lerp(1900.02, 1932.9, Math.pow(clamp(t / 1.9), 1.2)) : t < 3.5 ? lerp(1932.9, 1933.6, smooth(2.2, 2.5, t)) : lerp(1933.6, 1934.99, smooth(3.5, 4.4, t)), h = lerp(20, 10.6, smooth(3.55, 4.55, t));
    const lamp = t < ON ? 1 - smooth(1.9, 2.15, t) : smooth(ON, ON + .05, t) * (1 - smooth(4.1, 4.4, t));
    v = { a: whenYear(y), b: null, x: 0, h, w: mixture(t < 2.35 ? 1932.8 : 1934, h, now, { lamp, fire: .9 }), year: y, say: t > ON && t < 3.75 ? '通电了' : '', look: .54 }; v.num = Math.floor(y + .001);
  })(t * 4.7 / q.light); else {
    const R = q.road, g = along(t, R), y = g.y, rate = Math.min(1, clamp(Math.abs((R[g.i + 1][1] - R[g.i][1]) / (R[g.i + 1][0] - R[g.i][0])) / 6 - .2)); fpace += (rate - fpace) * (1 - Math.exp(-dt * 6)); fturn += dt * 2 * Math.PI * .5 * fpace; let h = 12.2 + 4.3 * Math.sin(fturn) * fpace, lamp = passLamp(h);
    if (q.night) { const e = smooth(q.d - Math.min(.95, q.d * .42), q.d - Math.min(.25, q.d * .1), t); h = lerp(h, 16.7, e); lamp = Math.max(lamp * (1 - e), smooth(q.d - .55, q.d - .42, t)) } else h = lerp(h, 10.8, smooth(q.d - .9, q.d - .2, t));
    v = { a: whenYear(y), b: null, x: 0, h, w: mixture(y, h, now, { lamp }), year: y, say: R[g.i][2] || '', look: R[g.i][3] }; v.num = Math.floor(y + (y > 2029.5 ? .45 : .001));
  }
  const goal = nextQ && t > q.d - (q.lead || .8) ? aimOf(nextQ, { clip: nextQ.c, t: nextQ.off }) : v.look; cx += (goal - cx) * (1 - Math.exp(-dt * (q.pan || 5.2))); v.cx = cx;
  if (t < .24 && prevQ) { const p = cut(prevQ, prevQ.d + t, now); p.b = v.a; p.wb = v.w; p.x = smooth(0, .24, t); p.cx = v.cx; p.year = v.year; p.num = v.num; p.say = ''; p.h = p.x > .5 ? v.h : p.h; return p }
  if (nextQ && t > q.d - .34) { const m = cut(nextQ, 0, now); v.b = { clip: nextQ.c, t: Math.max(0, nextQ.off + GAP + t - q.d) }; v.wb = m.w; v.x = smooth(q.d - .34, q.d, t); if (v.x > .5) v.h = m.h }
  return v;
}
let ty = null, tc = null, fPeg = null, fDone = null, fTags = [];
const WIDE = innerWidth > innerHeight, LX0 = WIDE ? 570 : 70, LX1 = WIDE ? 1850 : 1010, sag = x => (WIDE ? 1188 : 1782) + (WIDE ? 14 : 20) * (1 - Math.pow((2 * x - LX0 - LX1) / (LX1 - LX0), 2));    // the washing line: how far the film is, with each year hung where the film gets to it
function hangLine() {
  const at = {}; for (let n = 0; n < FF; n++) { const y = filmAt(n).num; for (let k = 1900; k <= y; k++) at[k] ??= n } const X = y => LX0 + (LX1 - LX0) * at[y] / (FF - 1);
  let d = `M${LX0} ${sag(LX0)}`; for (let x = LX0 + 10; x <= LX1; x += 10) d += `L${x} ${sag(x).toFixed(2)}`; let s = '';
for (const m of window.film.marks) { const n = Math.round(m * FPS), x = LX0 + (LX1 - LX0) * n / (FF - 1); s += `<circle class="k" data-n="${n}" cx="${x.toFixed(1)}" cy="${sag(x).toFixed(1)}" r="6"/>` }
  for (const y of [1900, 1935, 1970, 2000, 2030]) { const x = y === 1900 ? LX0 + 42 : X(y), h = sag(x); s += `<g class="t" data-n="${at[y]}"><path d="M${x - 43} ${h + 1}h86l-3 45q-40 6 -80 0z"/><text x="${x}" y="${h + 36}">${y}</text></g>` }
  document.body.insertAdjacentHTML('beforeend', `<svg id="fl" viewBox="0 0 ${innerWidth} ${innerHeight}"><path class="r" d="${d}"/><path class="r on" d="${d}" pathLength="1000"/>${s}<g id="fp"><path d="M-8 -30q8 -9 16 0l-1.500 50q-1 3 -4 3l-1 -20h-3l-1 20q-3 0 -4 -3z"/><path class="g" d="M-8 -13h16"/></g></svg>`);
  fPeg = $('fp'); fDone = document.querySelector('#fl .on'); fTags = [...document.querySelectorAll('#fl [data-n]')];
}
function slide(n) { const p = n / (FF - 1), x = LX0 + (LX1 - LX0) * p; fPeg.setAttribute('transform', `translate(${x.toFixed(2)} ${sag(x).toFixed(2)})`); fDone.style.strokeDasharray = `${(p * 1000).toFixed(2)} 1100`; for (const g of fTags) g.classList.toggle('past', n >= +g.dataset.n) }
function words(v, dt) { if (ty.textContent !== String(v.num)) ty.textContent = v.num; if (tc.dataset.s !== v.say) { tc.dataset.s = v.say; if (v.say) { tc.textContent = v.say; tc.age = v.first ? 1 : 0 } else tc.out = 1 } tc.age = (tc.age || 0) + dt; if (v.say) tc.out = 0; else tc.out = (tc.out || 0) + dt; const on = v.say ? smooth(0, .12, tc.age) : 1 - smooth(0, .16, tc.out); tc.style.opacity = on * (1 - (v.veil || 0) * .0) }
async function filmFrame(n) {
  tick++; const keep = [cx, fpace, fturn], keepEx = ex; let v, ok = false, tries = 0;
  while (!ok && tries++ < 900) { [cx, fpace, fturn] = keep; ex = keepEx; v = filmAt(n); shown = 0; for (const l of [v.a, v.b]) if (l) for (const f of files(l)) f && want(f); if (M.when && v.a.i !== undefined) want(M.when[v.a.i]); ok = draw(v, n / FPS + 20, 1 / FPS) && !loading; if (!ok) await new Promise(r => setTimeout(r, 12)) }
  [cx, fpace, fturn] = keep; ex = keepEx; v = filmAt(n); was = n ? was : ''; await new Promise(r => requestAnimationFrame(() => { ex = keepEx; draw(v, n / FPS + 20, 1 / FPS); words(v, 1 / FPS); slide(n); r() })); return ok ? n : 'late ' + n;
}
function filmSetup() {
  document.body.insertAdjacentHTML('beforeend', '<div id="fy"></div><div id="fc"></div><div id="fz"></div>'); document.head.insertAdjacentHTML('beforeend', `<style>#foot,#about,#wait{display:none!important}#stage{position:fixed;inset:0 0 auto 0!important;height:1500px}#stage:after{content:'';position:absolute;inset:auto 0 0 0!important;height:330px!important;background:linear-gradient(to top,var(--night) 3%,rgba(10,8,6,.86) 30%,rgba(10,8,6,.42) 62%,rgba(10,8,6,0))!important}
#fy{position:fixed;left:62px;top:1316px;font:400 268px/1 "Old Standard TT",serif;font-variant-numeric:lining-nums tabular-nums;letter-spacing:-.015em;color:var(--ink);text-shadow:0 3px 22px rgba(0,0,0,.55)}#fc{position:fixed;left:72px;right:60px;top:1600px;font:400 56px/1.35 "Songti SC","Noto Serif SC",serif;color:var(--ink);opacity:0;white-space:nowrap}
#fl{position:fixed;left:0;top:0;width:100%;height:100%}#fl .r{fill:none;stroke:var(--rope);stroke-width:3.5;opacity:.34}#fl .on{opacity:1;stroke-width:4.5}#fl .k{fill:#5e543f}#fl .k.past{fill:var(--rope)}#fl .t path{fill:#4a4438}#fl .t text{font:400 36px/1 "Old Standard TT",serif;font-variant-numeric:lining-nums;text-anchor:middle;fill:#b9ad98}#fl .t.past path{fill:var(--linen)}#fl .t.past text{fill:#2a2118}#fp path{fill:var(--peg);stroke:#3a2714;stroke-width:1.500}#fp .g{fill:none;stroke:#7d7f80;stroke-width:4}${WIDE ? `#stage{inset:0 0 auto 0!important;height:1080px!important}#stage:after{height:46px!important;background:linear-gradient(to top,var(--night),rgba(10,8,6,0))!important}#fy{left:50px;top:1072px;font-size:216px;text-shadow:none}#fc{left:566px;top:1080px;font-size:68px}` : ''}</style>`); hangLine(); ty = $('fy'); tc = $('fc'); size();
}
async function filmSound() {                                      // the same sounds as in the page, worked out beside the picture
  const sr = 48000, off = new OfflineAudioContext(2, Math.ceil(sr * FF / FPS), sr), go_ = OfflineAudioContext.prototype.resume; off.resume = () => Promise.resolve(); window.AudioContext = function () { return off }; const s = window.RoomSound(); s.toggle(); const V = []; for (let n = 0; n < FF; n++) V.push(filmAt(n)); let lastN = V[0].num, lastTick = -1, lastSay = '';
  const step = n => { const v = V[n], c = v.x > .5 && v.b ? { ...v, a: v.b, w: v.wb } : v, q = CUTS.findLast(q => n / FPS >= q.t0 - 1e-6); s.update(c, { playing: true, mode: 'play', dt: 1 / FPS, clip: c.a.clip && M.clips[c.a.clip], passing: !q.c });
    if (v.num !== lastN && n - lastTick >= 2) { s.puff({ f: 2100 + 500 * (n & 2), q: 7, g: .055, a: .0006, d: .012 }); lastTick = n } lastN = v.num; const T = n / FPS, go = CUTS.at(-1).t0, w = T => T < go ? (Math.pow(4.2, T / go) - 1) * go / Math.log(4.2) : 1e3 + T - go; if (Math.floor(w(T)) !== Math.floor(w(T - 1 / FPS))) { const k = Math.floor(w(T)) & 1; s.puff({ f: k ? 1750 : 2350, q: 9, g: .05, a: .0006, d: .02 }); s.puff({ f: k ? 420 : 560, q: 5, g: .035, a: .001, d: .035 }) } if (!q.c && v.say && v.say !== lastSay) { s.ping(150, .22, .20, .02, 'sine', 62); s.puff({ f: 900, f1: 260, q: .9, g: .13, d: .16 }) } lastSay = v.say };
  for (let n = 1; n < FF; n++) off.suspend(n / FPS).then(() => { step(n); go_.call(off) }); step(0); const b = await off.startRendering(), A = b.getChannelData(0), B = b.getChannelData(1), o = new Int16Array(A.length * 2); let pk = 0; for (let i = 0; i < A.length; i++) pk = Math.max(pk, Math.abs(A[i]), Math.abs(B[i])); const g = .80 / pk; for (let i = 0; i < A.length; i++) { o[2 * i] = A[i] * g * 32767; o[2 * i + 1] = B[i] * g * 32767 } let str = ''; const u = new Uint8Array(o.buffer); for (let i = 0; i < u.length; i += 32768) str += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(str);
}
window.film = { frame: filmFrame, setup: filmSetup, sound: filmSound, n: FF, len: filmLen, last: CUTS.at(-1).t0 + .1, marks: CUTS.flatMap(q => q.road ? q.road.filter((r, i) => r[2] && r[2] !== (q.road[i - 1] || [])[2]).map(r => q.t0 + r[0]) : q.light ? [q.t0 + 2.62 * q.light / 4.7] : []), cuts: CUTS.map(q => [q.c || (q.light ? 'light' : 'road'), +q.t0.toFixed(2), +q.d.toFixed(2)]) };
