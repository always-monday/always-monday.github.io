/* ---------------------------------------------------------------- the sixty-second film: the years run backwards and the machines go, one by one */
const FPS = 30, CUTS = [
  { y: 2030, c: 'e04', d: 2.55, off: 1.25, aim: .585, s: '系围裙的是 Claude，另一个是 GPT' },
  { y: 2030, c: 'e03', d: 2.9, off: .1, aim: [.60, .17, 1.35], s: '一个擦地，一个洗锅，机械臂炒菜' },
  { y: 2030, c: 'e02', d: 2.0, off: .6, aim: .42, s: '下楼就有早饭' },
  { road: [[0, 2029.98, '', .80], [.45, 2029.93, '机器人没了', .80], [.65, 2029.82, '机器人没了', .70], [1.1, 2029.66, '机器人没了', .56], [1.3, 2029.54, '机械臂也没了', .56], [2.1, 2029.4, '', .52], [2.6, 2026, '', .52]], night: 1 },
  { y: 2026, c: 'd06', d: 1.95, off: .2, s: '今天他做饭' },
  { y: 2026, c: 'd04', d: 1.7, off: .5, s: '扫地机器人出来转一圈' },
  { road: [[0, 2025.98, '', .55], [.35, 2024.15, '', .5], [.5, 2023.93, '灶变回烧煤气的了', .5], [1.55, 2023.2, '', .66], [1.75, 2022.9, '扫地机器人没了', .66], [2.75, 2022.2, '', .5], [3.1, 2021, '', .36]] },
  { y: 2021, c: 'f01', d: 2.4, off: .5, aim: .33, s: '她上着班，还得给孩子看作业' },
  { road: [[0, 2020.98, '', .33], [.7, 2013.5, '', .42], [.9, 2012.9, '洗碗机没了', .42], [2.0, 2012.2, '', .66], [2.5, 2001.4, '', .66], [2.65, 2000.9, '电脑没了', .66], [3.7, 2000.2, '', .27], [4.2, 1988.4, '', .27], [4.35, 1987.8, '微波炉没了', .25], [5.4, 1987.1, '', .74], [5.9, 1978.4, '', .74], [6.05, 1977.8, '全自动洗衣机没了', .74], [7.1, 1977.2, '', .62], [8.0, 1970, '', .57]], night: 1 },
  { y: 1970, c: 'c08', d: 2.2, off: .2, s: '的确良衬衫，熨两下就平' },
  { y: 1970, c: 'c04', d: 1.7, off: .2, aim: .80, s: '衣服上午就洗完了，下午去上班' },
  { road: [[0, 1969.98, '', .24], [.45, 1967.4, '', .24], [.6, 1966.8, '冰箱没了，热水也没了', .22], [1.8, 1966.2, '', .76], [2.15, 1963.4, '', .74], [2.3, 1962.7, '洗衣机没了', .76], [3.35, 1962.1, '', .47], [3.7, 1958.4, '', .47], [3.85, 1957.7, '煤气灶没了，得烧煤', .47], [5.0, 1957.2, '', .68], [5.25, 1953.4, '', .68], [5.4, 1952.7, '电视没了', .68], [6.4, 1952.1, '', .5], [7.4, 1935.4, '', .56]], night: 1 },
  { y: 1935, c: 'b08', d: 1.6, off: .4, s: '边听收音机边织袜子' },
  { y: 1935, c: 'b07', d: 2.0, off: 1.5, s: '熨斗的电，从灯头上接' },
  { y: 1935, c: 'b03', d: 1.7, off: .4, s: '衣服用搓板搓' },
  { dark: 5.2 },
  { y: 1900, c: 'a14', d: 1.5, off: .5, s: '晚上点煤气灯补衣服' },
  { y: 1900, c: 'a07', d: 1.6, off: .4, s: '床单拧不动，得用绞衣机' },
  { y: 1900, c: 'a06', d: 1.5, off: .3, s: '领子最难洗' },
  { y: 1900, c: 'a05', d: 1.6, off: .4, s: '一桶一桶地捣' },
  { y: 1900, c: 'a01', d: 4.8, off: .15, s: '早上五点，先点炉子', s2: '洗个衣服，得忙一整天' }];
let filmLen = 0; for (const q of CUTS) { q.d ??= q.dark ?? q.road.at(-1)[0]; q.t0 = filmLen; filmLen += q.d }
const FF = Math.round(filmLen * FPS), startOf = q => { let s = 0; for (const k of MON[q.y]) { if (k.c === q.c) return s; s += k.d } throw q.c }, aimOf = (q, l) => q.aim === undefined ? aim(l) ?? (M.clips[q.c].crop[0] + M.clips[q.c].crop[2]) / 2 / M.w : q.aim.length ? lerp(q.aim[0], q.aim[1], smooth(q.aim[2], q.aim[2] + .9, l.t)) : q.aim;
let cx = .5, fpace = 0, fturn = 0;
function cut(q, t, now) { dip = false; landed = 0; const v = monday(q.y, startOf(q) + Math.min(q.off + t, MON[q.y].find(k => k.c === q.c).d - GAP - .001), now); v.b = null; v.x = 0; v.wb = null; v.veil = 0; v.say = q.s2 && t > 2.05 ? q.s2 : q.s; v.year = q.y; v.cx = aimOf(q, v.a); v.num = q.y; return v }
function filmAt(n) {                                              // the frame n of the film; to be asked for in order
  const now = n / FPS + 20, T = n / FPS, dt = 1 / FPS, k = CUTS.findLastIndex(q => T >= q.t0 - 1e-6), q = CUTS[k], t = T - q.t0, prevQ = CUTS[k - 1], nextQ = CUTS[k + 1];
  if (n === 0) { fpace = 0; fturn = 0 }
  if (q.c) { const v = cut(q, t, now); cx = v.cx; v.first = n === 0; if (k === CUTS.length - 1) v.veil = smooth(q.d - .75, q.d - .1, t); return v }
  let v;
  if (q.dark) {                                                   // 1935 back to 1900: the new paper goes, the light is switched off for good, gas again
    const OFF = 1.75, GASL = 2.25, y = t < .9 ? lerp(1934.99, 1933.6, smooth(.1, .9, t)) : t < OFF + .1 ? 1933.6 : t < 3.15 ? lerp(1933.6, 1932.9, smooth(OFF + .12, OFF + .42, t)) : lerp(1932.9, 1900.02, Math.pow(clamp((t - 3.15) / 1.75), 1.15)), h = lerp(11, 20, smooth(.25, 1.25, t));
    const lamp = t < OFF ? smooth(.85, .95, t) : t < GASL ? 1 - smooth(OFF, OFF + .05, t) : smooth(GASL, GASL + .45, t) * (.9 + .1 * wob(now * 9)), yy = t < GASL - .02 ? Math.max(y, t < OFF + .12 ? 1933.6 : y) : y;
    v = { a: whenYear(yy), b: null, x: 0, h, w: mixture(t < OFF + .2 ? 1934 : 1932.8, h, now, { lamp, fire: .9 }), year: yy, say: t > OFF - .02 && t < 3.3 ? '电也没了' : '', look: t < 3.4 ? .56 : .5 }; v.num = Math.floor(yy + .001);
  } else {
    const R = q.road, g = along(t, R), y = g.y, rate = Math.min(1, clamp(Math.abs((R[g.i + 1][1] - R[g.i][1]) / (R[g.i + 1][0] - R[g.i][0])) / 6 - .2)); fpace += (rate - fpace) * (1 - Math.exp(-dt * 6)); fturn += dt * 2 * Math.PI * .5 * fpace; let h = 12.2 + 4.3 * Math.sin(fturn) * fpace, lamp = passLamp(h);
    if (q.night) { const e = smooth(q.d - .95, q.d - .25, t); h = lerp(h, 16.7, e); lamp = Math.max(lamp * (1 - e), smooth(q.d - .55, q.d - .42, t)) } else h = lerp(h, 10.8, smooth(q.d - .9, q.d - .2, t));
    v = { a: whenYear(y), b: null, x: 0, h, w: mixture(y, h, now, { lamp }), year: y, say: R[g.i][2] || '', look: R[g.i][3] }; v.num = Math.floor(y + (y > 2029.5 ? .45 : .001));
  }
  const goal = nextQ && t > q.d - .8 ? aimOf(nextQ, { clip: nextQ.c, t: nextQ.off }) : v.look; cx += (goal - cx) * (1 - Math.exp(-dt * 4.2)); v.cx = cx;
  if (t < .24 && prevQ) { const p = cut(prevQ, prevQ.d + t, now); p.b = v.a; p.wb = v.w; p.x = smooth(0, .24, t); p.cx = v.cx; p.year = v.year; p.num = v.num; p.say = ''; p.h = p.x > .5 ? v.h : p.h; return p }
  if (nextQ && t > q.d - .34) { const m = cut(nextQ, 0, now); v.b = { clip: nextQ.c, t: Math.max(0, nextQ.off + GAP + t - q.d) }; v.wb = m.w; v.x = smooth(q.d - .34, q.d, t); if (v.x > .5) v.h = m.h }
  return v;
}
let ty = null, tc = null;
function words(v, dt) { if (ty.textContent !== String(v.num)) ty.textContent = v.num; if (tc.dataset.s !== v.say) { tc.dataset.s = v.say; if (v.say) { tc.textContent = v.say; tc.age = v.first ? 1 : 0 } else tc.out = 1 } tc.age = (tc.age || 0) + dt; if (v.say) tc.out = 0; else tc.out = (tc.out || 0) + dt; const on = v.say ? smooth(0, .12, tc.age) : 1 - smooth(0, .16, tc.out); tc.style.opacity = on * (1 - (v.veil || 0) * .0) }
async function filmFrame(n) {
  tick++; const keep = [cx, fpace, fturn], keepEx = ex; let v, ok = false, tries = 0;
  while (!ok && tries++ < 900) { [cx, fpace, fturn] = keep; ex = keepEx; v = filmAt(n); shown = 0; for (const l of [v.a, v.b]) if (l) for (const f of files(l)) f && want(f); if (M.when && v.a.i !== undefined) want(M.when[v.a.i]); ok = draw(v, n / FPS + 20, 1 / FPS) && !loading; if (!ok) await new Promise(r => setTimeout(r, 12)) }
  [cx, fpace, fturn] = keep; ex = keepEx; v = filmAt(n); was = n ? was : ''; await new Promise(r => requestAnimationFrame(() => { ex = keepEx; draw(v, n / FPS + 20, 1 / FPS); words(v, 1 / FPS); r() })); return ok ? n : 'late ' + n;
}
function filmSetup() {
  document.body.insertAdjacentHTML('beforeend', '<div id="fy"></div><div id="fc"></div><div id="fz"></div>'); document.head.insertAdjacentHTML('beforeend', `<style>#foot,#about,#wait{display:none!important}#stage{position:fixed;inset:0 0 auto 0!important;height:1500px}#stage:after{content:'';position:absolute;inset:auto 0 0 0!important;height:330px!important;background:linear-gradient(to top,var(--night) 3%,rgba(10,8,6,.86) 30%,rgba(10,8,6,.42) 62%,rgba(10,8,6,0))!important}
#fy{position:fixed;left:62px;top:1356px;font:400 268px/1 "Old Standard TT",serif;font-variant-numeric:lining-nums tabular-nums;letter-spacing:-.015em;color:var(--ink);text-shadow:0 3px 22px rgba(0,0,0,.55)}#fc{position:fixed;left:72px;right:60px;top:1640px;font:400 56px/1.35 "Songti SC","Noto Serif SC",serif;color:var(--ink);opacity:0;white-space:nowrap}</style>`); ty = $('fy'); tc = $('fc'); size();
}
async function filmSound() {                                      // the same sounds as in the page, worked out beside the picture
  const sr = 48000, off = new OfflineAudioContext(2, Math.ceil(sr * FF / FPS), sr), go_ = OfflineAudioContext.prototype.resume; off.resume = () => Promise.resolve(); window.AudioContext = function () { return off }; const s = window.RoomSound(); s.toggle(); const V = []; for (let n = 0; n < FF; n++) V.push(filmAt(n)); let lastN = V[0].num, lastTick = -1, lastSay = '';
  const step = n => { const v = V[n], c = v.x > .5 && v.b ? { ...v, a: v.b, w: v.wb } : v, q = CUTS.findLast(q => n / FPS >= q.t0 - 1e-6); s.update(c, { playing: true, mode: 'play', dt: 1 / FPS, clip: c.a.clip && M.clips[c.a.clip], passing: !q.c });
    if (v.num !== lastN && n - lastTick >= 2) { s.puff({ f: 2100 + 500 * (n & 2), q: 7, g: .055, a: .0006, d: .012 }); lastTick = n } lastN = v.num; if (q.c && n % FPS === 0) { const k = n / FPS & 1; s.puff({ f: k ? 1750 : 2350, q: 9, g: .05, a: .0006, d: .02 }); s.puff({ f: k ? 420 : 560, q: 5, g: .035, a: .001, d: .035 }) } if (!q.c && v.say && v.say !== lastSay) { s.ping(150, .22, .20, .02, 'sine', 62); s.puff({ f: 900, f1: 260, q: .9, g: .13, d: .16 }) } lastSay = v.say };
  for (let n = 1; n < FF; n++) off.suspend(n / FPS).then(() => { step(n); go_.call(off) }); step(0); const b = await off.startRendering(), A = b.getChannelData(0), B = b.getChannelData(1), o = new Int16Array(A.length * 2); let pk = 0; for (let i = 0; i < A.length; i++) pk = Math.max(pk, Math.abs(A[i]), Math.abs(B[i])); const g = .80 / pk; for (let i = 0; i < A.length; i++) { o[2 * i] = A[i] * g * 32767; o[2 * i + 1] = B[i] * g * 32767 } let str = ''; const u = new Uint8Array(o.buffer); for (let i = 0; i < u.length; i += 32768) str += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(str);
}
window.film = { frame: filmFrame, setup: filmSetup, sound: filmSound, n: FF, len: filmLen, marks: CUTS.flatMap(q => q.road ? q.road.filter((r, i) => r[2] && r[2] !== (q.road[i - 1] || [])[2]).map(r => q.t0 + r[0]) : q.dark ? [q.t0 + 1.75] : []), cuts: CUTS.map(q => [q.c || (q.dark ? 'dark' : 'road'), +q.t0.toFixed(2), +q.d.toFixed(2)]) };
