'use strict';
/* One room, one camera. Every picture arrives split into its light sources (day, fire, gas, bulb, night);
   this script decides how much of each there is, adds them in linear light, and develops the result like film. */
{
const $ = id => document.getElementById(id), DIR = 'layers/';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t;
const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t) };
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const hash = n => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s) };
const wob = x => { const i = Math.floor(x), f = x - i; return lerp(hash(i), hash(i + 1), f * f * (3 - 2 * f)) };   // smooth noise 0..1

/* ---------------------------------------------------------------- the script */
// c clip, d seconds on screen, h hours it covers, s what is said
const MON = {
  1900: [
    { c: 'a01', d: 5.4, h: [5.10, 5.55], s0: '1900 年冬天，曼彻斯特北边。星期一洗衣服。', s: '五点起来，先把炉子点着' },
    { c: 'a02', d: 2.2, h: [5.60, 5.95], s: '水得一桶一桶接，只有凉水' },
    { c: 'a03', d: 2.2, h: [6.00, 7.40], s: '六桶水，一锅一锅烧' },
    { c: 'a04', d: 2.8, h: [7.75, 8.40], s: '早饭，面包加茶。丈夫六点就走了' },
    { c: 'a05', d: 3.4, h: [8.70, 10.3], s: '拿根铜头木棍，在桶里上下捣' },
    { c: 'a06', d: 2.8, h: [10.4, 11.3], s: '领子最难洗，得上搓板' },
    { c: 'a07', d: 3.0, h: [11.4, 12.4], s: '床单拧不动，得用绞衣机' },
    { c: 'a08', d: 2.4, h: [12.5, 12.9], s: '中午凑合一口，昨天剩的冷肉' },
    { c: 'a09', d: 2.6, h: [13.2, 14.2], s: '冬天外面干不了，挂屋里' },
    { c: 'a10', d: 2.8, h: [14.3, 15.3], s: '剩的肥皂水没倒，拿来擦地' },
    { c: 'a11', d: 2.6, h: [15.7, 17.2], s: '做晚饭。这边管晚饭叫 tea' },
    { c: 'a12', d: 2.4, h: [18.2, 19.6], s: '叠好，明天熨' },
    { c: 'a13', d: 3.2, h: [20.2, 20.4], s: '煤气没了，往表里塞一便士', cut: 1 },
    { c: 'a14', d: 3.6, h: [20.7, 21.9], s: '补衣服，补到快十点' }],
  1935: [
    { c: 'b02', d: 4.0, h: [6.70, 7.50], s0: '1935 年，儿媳妇当家了。', s: '早上头一件事，还是生炉子' },
    { c: 'b03', d: 3.2, h: [8.60, 10.4], s: '衣服还是用搓板搓' },
    { c: 'b04', d: 3.0, h: [10.6, 11.7], s: '绞衣机用的也是老的那台' },
    { c: 'b09', d: 2.4, h: [11.9, 12.7], s: '' },
    { c: 'b05', d: 2.4, h: [13.0, 13.5], s: '一点多才坐下吃饭' },
    { c: 'b06', d: 2.8, h: [15.9, 16.2], s: '烧煤落灰，天天得擦' },
    { c: 'b10', d: 2.8, h: [16.5, 17.2], s: '晚饭也在炉子上做' },
    { c: 'b07', d: 5.0, h: [17.6, 19.2], s0: '新买的电熨斗。', s: '家里没插座，线从灯头上接' },
    { c: 'b08', d: 4.4, h: [19.8, 22.2], s: '边听收音机边织袜子' }],
  1970: [
    { c: 'c01', d: 4.2, h: [7.10, 7.50], s0: '1970 年，又换了一代人。', s: '电水壶，插上就行' },
    { c: 'c03', d: 2.8, h: [8.70, 10.0], lamp: 0, s: '洗完得自己捞出来，放旁边那个桶甩干' },
    { c: 'c06', d: 2.8, h: [10.4, 11.2], s: '吸尘器，什么牌子都叫 Hoover' },
    { c: 'c04', d: 2.2, h: [12.2, 12.4], s: '中午出门，她下午有班' },
    { c: '', d: 3.0, h: [12.5, 16.6], lamp: 0, s: '家里没人' },
    { c: 'c02', d: 2.6, h: [17.3, 18.0], s: '下班回来接着做饭' },
    { c: 'c07', d: 2.6, h: [18.6, 19.0], s: '有热水了，洗碗不冻手' },
    { c: 'c08', d: 2.8, h: [19.5, 20.6], s: '的确良衬衫，熨两下就平' },
    { c: 'c09', d: 3.4, h: [20.9, 22.2], s: '九点，看新闻' }],
  2021: [
    { c: '', d: 2.5, h: [8.60, 9.30], lamp: 0, look: [.10, .86, .9], s: '2021 年 1 月，又封城，学校也关了' },
    { c: 'f01', d: 4.0, h: [9.60, 12.4], s: '她上着班，还得给孩子看作业' },
    { c: 'f02', d: 2.8, h: [13.2, 13.7], s: '三顿都在家吃，洗碗机一天转两回' }],
  2026: [
    { c: 'd01', d: 3.4, h: [7.20, 7.50], s0: '今年。', t0: 1.1, s: '衣服扔进去就不用管了' },
    { c: 'd03', d: 3.0, h: [8.80, 12.6], s: '今天在家上班' },
    { c: 'd04', d: 4.0, h: [13.0, 13.4], s: '扫地机器人出来转一圈' },
    { c: 'd06', d: 2.8, h: [17.8, 18.6], s: '今天他做饭' },
    { c: 'd07', d: 2.8, h: [19.2, 20.0], s: '叠衣服还得自己来' },
    { c: 'd08', d: 3.6, h: [20.4, 22.2], s: '顺手把明天的菜买了' }],
  2030: [
    { c: 'e01', d: 5.4, h: [5.15, 5.50], lamp: 0, s0: '2030 年，早上五点，人还没起。', t0: 2.6, s: '它俩已经忙上了' },
    { c: 'e02', d: 4.2, h: [7.60, 7.90], s: '下楼就有早饭' },
    { c: 'e03', d: 4.4, h: [10.2, 11.2], s: '一个擦地，一个洗锅，机械臂炒菜' },
    { c: 'e04', d: 3.9, h: [13.8, 14.4], s: '床单太大，得两个一起叠' },
    { c: 'e05', d: 3.6, h: [15.2, 15.5], lamp: 1, s: '就这盆花，她不让它们碰' },
    { c: 'e06', d: 5.6, h: [22.3, 23.6], lamp: 1, s: '人都睡了，它俩在下棋' }]
};
const LAST = { 1900: '', 1935: '早上六点多忙到晚上十点。', 1970: '洗衣服用不了一整天，下午就能出去上班了。', 2021: '人都在家，家务反倒多了。', 2026: '活少多了，谁有空谁干。', 2030: '都是瞎猜的，准不准，过四年就知道了。' };
const EVENTS = [[1911, '换了白瓷水槽'], [1915.5, '一战，家里有人当兵去了'], [1922, '铺了油毡'], [1925, '换了窗帘'], [1933.1, '通电了'], [1934.4, '重新糊了墙纸'], [1940, '二战，玻璃上贴纸条，怕炸碎了伤人'], [1953, '买了电视'], [1958, '煤炉拆了，改用煤气灶'], [1963, '全屋翻新，买了洗衣机'], [1967, '有热水了，还买了冰箱'], [1976, '换了彩电'], [1978, '装了暖气，换了全自动洗衣机'], [1988, '换了整套橱柜，还有微波炉'], [2001, '买了电脑，能在网上买菜了'], [2013, '又装修了，砖墙露出来，还添了洗碗机'], [2020.2, '疫情，上班上学都在家'], [2023, '买了扫地机器人'], [2024, '煤气灶换成了电磁炉'], [2029.56, '多了条机械臂，还搬进来两个机器人（猜的）']];
// the years between: [second, year, what changed, where to look (0 left, 1 right)]; it slows down where something goes
const PATH = [[0, 1900], [1.0, 1905.5], [2.1, 1911.1, '换了白瓷水槽', .16], [3.9, 1911.9, '', .16], [5.0, 1915.4, '一战，家里有人当兵去了', .52], [6.9, 1916.4, '', .52], [8.0, 1922.0, '铺了油毡，地好擦一点', .5], [9.7, 1922.9, '', .5], [10.5, 1925.0, '换了窗帘', .1], [12.1, 1925.8, '', .3], [13.6, 1932.9, '', .6]];
const DARK = 13.0, WIRE = 13.8, CLICK = 16.2, SOOT = 17.7, PALE = 20.6, PASS = 23, GAP = .034, TAILS = { 1900: 1.7, 1935: 2.9, 1970: 2.9, 2021: 1.5, 2026: 2.9, 2030: 7 }, LINGER = 1.5;      // seconds: gas out, cable goes up, light on, she sees the walls, new paper; a cut softened over 2 frames; the dark at the end of a day
// the later roads: [second, year, what changed, where to look]
const ROADS = { 1970: [[0, 1935.4], [1.6, 1939.7], [2.5, 1940.3, '二战，玻璃上贴纸条，怕炸碎了伤人', .1], [4.6, 1941.4, '', .1], [6.3, 1952.8], [7.0, 1953.3, '买了电视', .68], [8.6, 1954.2, '', .6], [9.5, 1957.8], [10.2, 1958.3, '煤炉拆了，改用煤气灶', .46], [12.4, 1959.2, '', .46], [13.3, 1962.2], [14.9, 1963.1, '全屋翻新', .5], [16.4, 1963.6, '里屋添了台洗衣机', .76], [18.2, 1964.3, '', .6], [18.9, 1966.8], [19.5, 1967.2, '有热水了，还买了冰箱', .2], [21.6, 1968.2, '', .2], [22.7, 1970]],
  2021: [[0, 1970], [1.3, 1975.3], [2.2, 1976.2, '换了彩电', .66], [4.2, 1976.8, '', .66], [5.0, 1978.2, '装了暖气，换了全自动洗衣机', .74], [7.2, 1979.4, '', .74], [8.6, 1986.6], [10.0, 1988.2, '换了整套橱柜，还有微波炉', .24], [12.2, 1989.4, '', .3], [13.5, 2000.2], [14.4, 2001.2, '买了电脑，能在网上买菜了', .66], [16.8, 2002.2, '', .66], [18.6, 2011.4], [20.8, 2013.2, '又装修了，这回流行露砖墙', .5], [22.8, 2013.9, '橱柜门后面还藏了台洗碗机', .22], [24.8, 2015.2, '', .3], [26.6, 2019.6, '', .12], [27.1, 2020.2, '疫情来了', .10], [28.5, 2021, '', .10]],
  2026: [[0, 2021], [1.2, 2022.4, '不封了，不过每周还有几天在家上班', .84], [3.6, 2022.9, '', .7], [3.9, 2023.1, '买了扫地机器人', .66], [5.3, 2023.6, '', .5], [6.3, 2024.05, '煤气灶换成了电磁炉', .5], [7.9, 2024.8, '', .5], [8.6, 2026]],
  2030: [[0, 2026], [1.5, 2026.8, '再往后就是猜的了', .5], [3.5, 2028.6, '', .52], [4.2, 2029.4, '', .55], [4.5, 2029.66, '灶台上面装了条机械臂', .55], [6.1, 2029.7, '', .66], [6.4, 2029.8, '搬进来两个机器人', .81], [6.8, 2029.91, '搬进来两个机器人', .81], [8.0, 2029.95, '系围裙的是 Claude，另一个是 GPT', .81], [11.0, 2030, '', .5]] };
const along = (t, PATH_ = PATH) => { let i = 0; while (i < PATH_.length - 2 && t >= PATH_[i + 1][0]) i++; const [a, ya] = PATH_[i], [b, yb] = PATH_[i + 1]; return { i, y: lerp(ya, yb, clamp((t - a) / (b - a))), rate: clamp((yb - ya) / (b - a) / 3 - .25) } };
const len = y => MON[y].reduce((s, k) => s + k.d, 0) + TAILS[y];
const ARRIVE = 1.25, lastOf = y => y === 1935 ? PASS : ROADS[y].at(-1)[0];      // the way into a Monday: dusk falls, a lamp is lit, and they are there
// the whole reel: a Monday, the years after it, the next Monday ... only as far as there are pictures
let ST = [1900, 1935, 1970, 2021, 2026, 2030], REEL = [], END = 0;
const clockwork = () => { ST = ST.filter(y => MON[y].some(k => k.c)); REEL = []; END = 0; ST.forEach((y, i) => { if (i) { const d = lastOf(y) + ARRIVE; REEL.push({ road: y, t0: END, len: d }); END += d } REEL.push({ day: y, t0: END, len: len(y) }); END += len(y) }) }; clockwork();
const part = p => REEL.findLast(q => p >= q.t0) || REEL[0], dayOf = y => REEL.find(q => q.day === y), roadOf = y => REEL.find(q => q.road === y);

/* ---------------------------------------------------------------- picture store */
const cv = $('c'), gl = cv.getContext('webgl2', { alpha: false, antialias: false, powerPreference: 'high-performance' });
let M = null; const store = new Map(), phone = Math.min(screen.width, screen.height) < 600, lean = phone || (navigator.maxTouchPoints > 1 && Math.min(screen.width, screen.height) < 1100), BUDGET = lean ? 300e6 : 620e6;       // phones and tablets get the pictures at two thirds of the size
let used = 0, tick = 0, loading = 0;
const grab = u => { let e = store.get(u); if (!e) { e = { u, blob: null, tex: null, busy: false, seen: 0, size: 0 }; store.set(u, e) } return e };
// phones: the small pictures of a scene come together, in one file
const packs = new Map(), pack = k => { let p = packs.get(k); if (!p) { p = fetch(`${DIR}s/${k}.json`).then(r => { if (!r.ok) throw r.status; return r.json() }); packs.set(k, p); p.catch(() => packs.delete(k)) } return p };
async function small(u) { const o = await pack(u.split('_')[0]), s = o[u]; if (!s) throw 404; const b = atob(s), a = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); o[u] = ' '; return new Blob([a], { type: 'image/webp' }) }
async function fetchBlob(e) { if (e.blob || e.busy || performance.now() < (e.wait || 0)) return; e.busy = true; try { if (lean && !/^(w\d|fire_)/.test(e.u)) e.blob = await small(e.u); else { const r = await fetch(DIR + e.u); if (!r.ok) throw r.status; e.blob = await r.blob() } } catch (_) { e.dead = (e.dead || 0) + 1; e.wait = performance.now() + Math.min(8000, 400 * 2 ** e.dead) } e.busy = false }
async function upload(e) {
  if (e.tex || e.up || !e.blob) return; e.up = true; loading++;
  try {
    const b = await createImageBitmap(e.blob, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, b);
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    e.size = b.width * b.height * 4; used += e.size; b.close(); e.tex = t; e.seen = tick;
    while (used > BUDGET) { let o = null; for (const x of store.values()) if (x.tex && x.seen < tick - 30 && (!o || x.seen < o.seen)) o = x; if (!o) break; gl.deleteTexture(o.tex); o.tex = null; used -= o.size }
  } catch (_) { e.dead = 99 }
  e.up = false; loading = Math.max(0, loading - 1);
}
function want(u) { if (!u) return null; const e = grab(u); e.seen = tick; if (e.dead > 3 && !e.blob) { fetchBlob(e); return none } if (e.dead === 99) return none;                      // a lost file leaves its light out rather than stopping the day
  if (!e.tex) { e.blob ? upload(e) : fetchBlob(e).then(() => upload(e)) } return e.tex }
const files = l => l.clip !== undefined && l.i === undefined ? M.clips[l.clip] ? [...Object.values(M.clips[l.clip].img.full), ...Object.values(M.clips[l.clip].img.atlas), ...(M.clips[l.clip].move ? [M.clips[l.clip].move.img] : [])] : [] : [l.i, l.j].flatMap(i => Object.values(M.states[i].img));

/* ---------------------------------------------------------------- shaders */
const VS = `#version 300 es
in vec2 p;out vec2 uv;void main(){uv=vec2(p.x*.5+.5,.5-p.y*.5);gl_Position=vec4(p,0.,1.);}`;
const DEC = `vec3 dec(vec3 y){return (exp2(y*11.0007)-1.)/256.;}`;
const FS_MIX = `#version 300 es
precision highp float;in vec2 uv;out vec4 o;uniform sampler2D a,b,w;uniform vec3 k;uniform int mode;uniform vec4 crop;uniform vec4 fr;uniform vec2 grid,mv;uniform sampler2D g;uniform float t,al,pl;uniform vec2 px;${DEC}
vec3 cell(vec2 q,float i){float c=mod(i,grid.x),r=floor(i/grid.x+.001);vec2 e=.6/(vec2(textureSize(b,0))/grid);return dec(texture(b,(vec2(c,r)+clamp(q,e,1.-e))/grid).rgb);}
vec3 way(vec2 q,float e,vec4 r){vec3 C=vec3(0.);if(r.z>0.)C+=r.z*cell(q-e*r.xy,fr.x);if(r.w>0.)C+=r.w*cell(q+(1.-e)*r.xy,fr.y);return C;}
void main(){vec3 c;
 if(mode==0){vec3 A=dec(texture(a,uv).rgb);c=A;vec2 q=(uv-crop.xy)/(crop.zw-crop.xy);
  if(all(greaterThan(q,vec2(0.)))&&all(lessThan(q,vec2(1.)))){vec2 s=(crop.zw-crop.xy)/px,d=min(q,1.-q)*s;d+=vec2(step(crop.x,.001)*step(q.x,.5)+step(.999,crop.z)*step(.5,q.x),step(crop.y,.001)*step(q.y,.5)+step(.999,crop.w)*step(.5,q.y))*99.;float m=smoothstep(0.,18.,min(d.x,d.y));float e=fr.z;vec3 C;if(mv.x>0.&&e>.001){ivec2 P=ivec2(gl_FragCoord.xy);vec4 r=texelFetch(g,P,0);C=way(q,e,r)*.36;for(int i=0;i<4;i++){vec4 n=texelFetch(g,P+ivec2((i&1)*2-1,(i&2)-1),0);C+=.16*way(q,e,distance(n.xy*s,r.xy*s)+abs(n.z-r.z)<.35?r:n);}}else C=mix(cell(q,fr.x),cell(q,fr.y),smoothstep(.38,.62,e));c=mix(A,C,m);}}
 else{vec3 W=texture(w,uv).rgb;float sf=mix(.02,1.,W.g);float m=clamp((t-(W.r-sf*.5*step(W.g,.9)-(W.r)*step(.9,W.g)))/sf,0.,1.);m=m*m*(3.-2.*m);vec3 A=(mode&2)!=0?dec(texture(a,uv).rgb):vec3(0.),B=(mode&4)!=0?dec(texture(b,uv).rgb):vec3(0.);c=mix(A,B,m);}
 if(pl>0.)c*=1.-pl*smoothstep(.16,.74,length((uv-vec2(.47,.47))*vec2(1.12,1.)));o=vec4(c*k,c.g*al);}`;      // pl: how far the lamplight falls away from the middle of the room
// between two phases: for every pixel, which movement brings something here, and in which of the two pictures it can be seen.
// Where several things pass, the one nearest the camera hides the rest; what it uncovers is taken only from the picture where it shows. Drawn once, used by every light.
const FS_WAY = `#version 300 es
precision highp float;precision highp int;in vec2 uv;out vec4 o;uniform sampler2D g;uniform vec4 crop,fr;uniform vec2 grid,mv,px;
ivec2 S;vec2 K;
vec3 F(vec2 q,float i,int back){int n=int(i+.5),c=int(grid.x+.5);ivec2 p=clamp(ivec2(floor(q*vec2(S))),ivec2(0),S-1)+ivec2(n%c,n/c+back*int(grid.y+.5))*S;vec3 t=texelFetch(g,p,0).rgb;return vec3((t.rg*255.-128.)/127.*mv,t.b);}
float len(vec2 v){return length(v*K);}
float ok(vec2 d,vec2 m){float r=len(d),T=1.6+.14*len(m);return 1.-smoothstep(T,T*1.8,r);}
void main(){vec2 q=(uv-crop.xy)/(crop.zw-crop.xy);float e=fr.z;o=vec4(0.,0.,1.-e,e);if(any(lessThan(q,vec2(0.)))||any(greaterThan(q,vec2(1.))))return;
 S=textureSize(g,0)/ivec2(int(grid.x+.5),int(grid.y+.5)*2);K=(crop.zw-crop.xy)/px;
 vec3 P=F(q,fr.x,0),Q=F(q,fr.y,1);float a=ok(P.xy,vec2(0.)),z=ok(Q.xy,vec2(0.)),top=-9.;vec2 M=vec2(0.);if(max(a,z)>.5)top=(a+z)*.006-(a>.5?P.z:Q.z);
 for(int k=0;k<38;k++){float n=float(k/2),R=n<.5?0.:n<6.5?9.:n<12.5?26.:50.,A=n*1.0472+(n<6.5||n>12.5?0.:.5236);vec2 at=q+R*vec2(cos(A),sin(A))/K,m;
  if((k&1)==0){m=F(at,fr.x,0).xy;if(len(m)<.8)continue;m=F(q-e*m,fr.x,0).xy;m=F(q-e*m,fr.x,0).xy;}else{m=-F(at,fr.y,1).xy;if(len(m)<.8)continue;m=-F(q+(1.-e)*m,fr.y,1).xy;m=-F(q+(1.-e)*m,fr.y,1).xy;}
  if(len(m)<.8)continue;P=F(q-e*m,fr.x,0);Q=F(q+(1.-e)*m,fr.y,1);float x=ok(P.xy-m,m),y=ok(-Q.xy-m,m);if(max(x,y)<.5)continue;float s=(x+y)*.006-(x>.5?y>.5?mix(P.z,Q.z,e):P.z:Q.z);if(s>top+.0005){top=s;M=m;a=x;z=y;}}
 float x=a*(1.-e),y=z*e;if(a+z<.5){o=vec4(0.);return;}if(x+y<1e-4){x=a;y=z;}o=vec4(M,vec2(x,y)/(x+y));}`;      // all zero: found in neither
// each point then follows the middle opinion of its neighbours, and one that found nothing takes theirs
const FS_MEND = `#version 300 es
precision highp float;precision highp int;in vec2 uv;out vec4 o;uniform sampler2D g;uniform vec4 crop,fr;uniform vec2 px;
void main(){vec2 q=(uv-crop.xy)/(crop.zw-crop.xy),K=(crop.zw-crop.xy)/px;float e=fr.z;ivec2 c=ivec2(gl_FragCoord.xy),Z=textureSize(g,0)-1;o=vec4(0.,0.,1.-e,e);if(any(lessThan(q,vec2(0.)))||any(greaterThan(q,vec2(1.))))return;
 vec4 v[9];for(int R=1;R<9;R+=R){int n=0;for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec4 s=texelFetch(g,clamp(c+ivec2(x,y)*R,ivec2(0),Z),0);if(s.z+s.w>.5)v[n++]=s;}
  if(n<4)continue;float top=1e9;for(int i=0;i<n;i++){float d=0.;for(int j=0;j<n;j++)d+=min(12.,length((v[i].xy-v[j].xy)*K))+5.*abs(v[i].z-v[j].z);if(d<top){top=d;o=v[i];}}return;}
 o=vec4(0.,0.,step(e,.5),1.-step(e,.5));}`;
const FS_DEV = `#version 300 es
precision highp float;in vec2 uv;out vec4 o;uniform sampler2D a,b;uniform sampler2D fs,co;uniform vec3 fa,amb;uniform vec2 fv;uniform float x,ex,T,asp,grain,gs;uniform vec4 view;uniform vec4 st[3];uniform vec3 stc;uniform float veil,flk,fw,mg;uniform vec4 fl,ck;uniform vec4 cb;
float hand(vec2 l,float a,float len,float w,float px){vec2 d=vec2(sin(a),cos(a));float t=clamp(dot(l,d),-.16,len);return smoothstep(w+px,w-px*.4,length(l-d*t)*(1.+.25*t/len));}
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<4;i++){s+=a*n(p);p=p*2.03+7.1;a*=.5;}return s;}
vec3 agx(vec3 v){v=mat3(.842479,.0423282,.0423757,.0784336,.878469,.0784336,.0792237,.0791661,.879143)*max(v,1e-9);v=clamp((log2(v)+12.47393)/16.5,0.,1.);vec3 q=v*v,r=q*q;v=15.5*r*q-40.14*r*v+31.96*r-6.868*q*v+.4298*q+.1191*v-.00232;float l=dot(v,vec3(.2126,.7152,.0722));v=pow(max(v,0.),vec3(1.16));l=dot(v,vec3(.2126,.7152,.0722));v=l+(v-l)*1.16;return mat3(1.196879,-.0528969,-.0529716,-.0980209,1.151903,-.0980435,-.0990297,-.0989612,1.151074)*v;}
// the fire is real: tongues of flame filmed over a pan, and a photograph of burning coal, both behind the bars of the grate
vec3 lick(vec2 p,float f){if(p.x<=0.||p.x>=1.||p.y<=0.||p.y>=1.)return vec3(0.);f=mod(f,fa.x);float i=floor(f),j=mod(i+1.,fa.x);vec2 G=vec2(fa.y,ceil(fa.x/fa.y)),e=.6/(vec2(textureSize(fs,0))/G),u=clamp(vec2(p.x,1.-p.y),e,1.-e);vec3 A=texture(fs,(vec2(mod(i,G.x),floor(i/G.x))+u)/G).rgb,B=texture(fs,(vec2(mod(j,G.x),floor(j/G.x))+u)/G).rgb;A=mix(A,B,f-i);return A*A*fa.z;}
vec3 tongue(vec2 p,vec2 at,vec2 sz,float f){return lick(vec2((p.x-at.x)/sz.x+.5,(p.y-at.y)/sz.y),f);}
vec3 hearth(vec2 q,vec3 c,float m){vec2 p=vec2((q.x-fl.x)/fl.z,(fl.y-q.y)/fl.w);if(abs(p.x)>1.15||p.y<-.22||p.y>1.1)return c;
 float heap=.47-.10*p.x*p.x+.05*sin(p.x*5.1+1.)+.035*sin(p.x*13.+.4),bed=smoothstep(heap+.03,heap-.03,p.y);vec2 u=vec2(p.x*(fv.x>.5?-.37:.41)+.5+.10*(fv.x-.5),clamp((p.y+.20)/.72,.01,.99)),h=vec2(0.,.5);u.y=clamp(u.y,.012,.988);
 vec3 g=texture(co,vec2(u.x,u.y*.5)).rgb,k=texture(co,vec2(u.x,u.y*.5+.5)).rgb;g=g*g*4.;k=k*k*.25;float br=.62+.55*n(vec2(p.x*2.2+T*.16,p.y*3.-T*.23))+.30*(n(vec2(p.x*5.-T*.35,p.y*6.+T*.21))-.5),low=smoothstep(.62,-.05,p.y);
 vec3 coal=g*(.55+1.5*low)*br*fw+vec3(.55,.055,.004)*low*low*.16*fw*br+k*(amb+vec3(.10,.034,.010)*fw);c=mix(c,coal,bed*m);
 float f=T*24.,gr=mix(.30,1.,smoothstep(.1,.85,fw)),d=fv.y-.5;vec3 F=tongue(p,vec2(-.18+.44*d,.24),vec2(1.55,1.02*(1.-.16*fv.x))*gr,f)+.9*tongue(p,vec2(.46+.30*d,.20),vec2(-1.25,.80+.20*fv.x)*gr,f+61.)+.8*tongue(p,vec2(-.70+.22*d,.16),vec2(1.0,.60+.22*fv.y)*gr,f+103.)+.55*tongue(p,vec2(.84-.3*fv.y,.14),vec2(.8,.44)*gr,f+27.);F*=1.-smoothstep(.66,.92,p.y);F.g=min(F.g,F.r*.60);F.b=min(F.b,F.g*.42);return c+F*m*fw*1.15;}
void main(){vec2 q=mix(view.xy,view.zw,uv);vec4 A4=texture(a,vec2(q.x,1.-q.y)),B4=texture(b,vec2(q.x,1.-q.y));vec3 c=mix(A4.rgb,B4.rgb,x);{vec2 e=1.2/vec2(textureSize(a,0)),r=vec2(q.x,1.-q.y);vec3 s=vec3(0.);for(int i=0;i<4;i++){vec2 d=e*(i<2?vec2(float(i)*2.-1.,0.):vec2(0.,float(i)*2.-5.));s+=mix(texture(a,r+d).rgb,texture(b,r+d).rgb,x);}s*=.25;c+=clamp((c-s)*.55,-.16*c,.20*c);}float fm=mix(A4.a,B4.a,x);if(fm>.004&&fl.z>0.&&fa.x>0.)c=hearth(q,c,min(1.,fm));if(fm>.004&&ck.z>0.){vec2 r=q-ck.xy;float D=ck.z*cb.y-ck.w*cb.x;vec2 l=vec2(r.x*cb.y-r.y*cb.x,ck.z*r.y-ck.w*r.x)/D;if(dot(l,l)<1.){float px=.6*length(vec2(dFdx(l.x),dFdy(l.y)));float m=max(hand(l,cb.w,.80,.052,px),hand(l,cb.z,.54,.080,px));c*=1.-.90*m*min(1.,fm);}}
 for(int i=0;i<3;i++)if(st[i].w>0.){vec2 d=(q-st[i].xy)*vec2(1.7778,1.);float s=st[i].z,y=-d.y/s;if(y>-.15&&y<3.2){float wd=s*(.34+.42*max(y,0.));vec2 m=vec2(d.x/s*1.7,d.y/s*.9+T*.42);float w=fbm(m+vec2(fbm(m*1.4+T*.1)*1.3,0.)+float(i)*9.);float e=exp(-pow((d.x+s*.35*(w-.5)*max(y,0.))/wd,2.))*smoothstep(-.15,.25,y)*smoothstep(3.2,.5,y);c+=stc*st[i].w*e*smoothstep(.34,.78,w);}}
 c*=ex;if(mg>.003){vec2 e=(q-vec2(.4807,.2493))*vec2(1920.,1080.);float d=pow(pow(abs(e.x)/12.5,1.55)+pow(abs(e.y)/16.5,1.55),.645),r=length(e);c+=mg*(vec3(1.,.90,.70)*7.*smoothstep(1.16,.70,d)+vec3(1.,.80,.50)*(.34*exp(-r/11.)+.05*exp(-r/46.)));}      // the gas mantle is white hot
 vec2 g=q-.5;c*=1.-.62*pow(dot(g*vec2(1.05,1.),g*vec2(1.05,1.)),1.25);
 c=agx(c);c=mix(c,vec3(0.),veil);
 // silver grain: clumps about two pixels wide, thickest in the middle greys, gone in the whites
 vec2 gp=mat2(.848,.530,-.530,.848)*gl_FragCoord.xy*gs+fract(T*vec2(7.13,3.71))*91.;float G=.8*n(gp)+.8*n(mat2(.469,-.883,.883,.469)*gp*1.7+31.)-.8,l=dot(c,vec3(.3,.6,.1));vec3 gc=vec3(n(gp+7.),n(gp+19.),n(gp+43.))-.5;c+=(G+gc*.35)*grain*(.30+1.9*sqrt(max(l,0.))*max(0.,1.-l*1.05));
 o=vec4(clamp(c,0.,1.),1.);}`;
function prog(fs) {
  const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, fs]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h)); gl.attachShader(p, h) }
  gl.bindAttribLocation(p, 0, 'p'); gl.linkProgram(p); const u = {}; for (let i = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS) - 1; i >= 0; i--) { const n = gl.getActiveUniform(p, i).name.replace('[0]', ''); u[n] = gl.getUniformLocation(p, n) } return { p, u };
}
let PM, PW, PN, PD, FA, FB, FC, FE, black, none;
function fbo(w, h) { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA16F, w, h); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return { f, t } }
let RW = 0, RH = 0;                                                // how large the lights are added together: smaller on phones, and wherever the machine cannot keep up
function canvasses(k) {
  RW = k || (lean ? 1280 : M.w); RH = Math.round(RW * M.h / M.w); for (const f of [FA, FB, FC, FE]) if (f) { gl.deleteFramebuffer(f.f); gl.deleteTexture(f.t) }
  FA = fbo(RW, RH); FB = fbo(RW, RH); [FC, FE] = [0, 1].map(() => { const f = fbo(RW, RH); for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, gl.NEAREST); return f });
}
function setup() {
  gl.getExtension('EXT_color_buffer_float') || gl.getExtension('EXT_color_buffer_half_float'); PM = prog(FS_MIX); PW = prog(FS_WAY); PN = prog(FS_MEND); PD = prog(FS_DEV); canvasses();
  const v = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, v); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  black = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, black); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB8, 1, 1, 0, gl.RGB, gl.UNSIGNED_BYTE, new Uint8Array([128, 255, 0]));
  none = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, none); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB8, 1, 1, 0, gl.RGB, gl.UNSIGNED_BYTE, new Uint8Array(3));
}
const bind = (unit, tex, loc) => { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, tex); gl.uniform1i(loc, unit) };

/* ---------------------------------------------------------------- light */
// how strong each source is, as colour multipliers; tints lean toward how the eye adapts to lamplight
const MODERN = 1958;                                               // no more coal: the 'fire' group is a gas ring, the 'gas' group screens and little lights
const TINT = { gas: [.90, 1.0, 1.22], fire: [.92, 1.0, 1.12], bulb: [.97, 1.0, 1.07], night: [1, 1, 1] };
function daylight(h) { const d = smooth(7.7, 9.5, h) * (1 - smooth(15.0, 16.9, h)), c = .74 + .42 * wob(h * 1.7 + 3); return [d * c, lerp(1, 0, smooth(0, .7, d))] }
function sky(h, k = 1) { const [d, blue] = daylight(h), noon = Math.exp(-Math.pow((h - 11.9) / 2.3, 2)), pm = smooth(12.6, 15.2, h), e = d * k * (.60 + .52 * noon); return [lerp(1.0 + .16 * pm, .52, blue) * e, lerp(1, .78, blue) * e, lerp(1.04 - .22 * pm, 1.35, blue) * e] }      // a low winter sun: cold early, brightest before noon, yellow by three
// the room brightens with the very flames in the grate
function blaze(now) { const F = M.fire; if (!F) return wob(now * 5.3); const at = k => { const f = (now % 600 * F.fps + k) % F.n, i = Math.floor(f); return lerp(F.e[i], F.e[(i + 1) % F.n], f - i) }; return .48 * at(0) + .32 * at(61) + .20 * at(103) }
function mixture(year, h, now, o = {}) {
  const lamp = o.lamp ?? (o.pass ? .5 * (1 - smooth(7.2, 8.8, h)) + .5 * smooth(15.5, 17.2, h) : (h < 8.55 ? 1 : 0) + smooth(15.6, 16.0, h) * (h < 22.4 ? 1 : 0)), fl = calm ? .5 : .75 * blaze(now) + .25 * wob(now * 1.3 + 2);
  const fire = (o.fire ?? 1) * (.80 + .42 * fl), late = year >= MODERN, gas = year < 1933.3 ? lamp * (.94 + .07 * wob(now * 3.1)) : (o.scr ?? (year > 1976 ? 1 : 0)), bulb = year >= 1933.3 ? lamp : 0, D = sky(h, o.day ?? 1);
  const dim = 1 - .60 * (1 - clamp(D[1] * 1.5));      // one lamp in a dark room; daylight hides the difference
  const lit = .62 * clamp(D[1]);                                // by day the fire keeps its colour and loses the walls
  return { lamp: year < 1933.3 ? gas : 0, day: D, fire: late ? [0, 1, 2].map(() => (o.ring || 0) * (.94 + .10 * wob(now * 5.1))) : TINT.fire.map(x => x * fire * (1 - lit)), gas: late ? [gas, gas, gas] : TINT.gas.map(x => x * gas * dim), bulb: TINT.bulb.map(x => x * bulb * (late ? 1 : dim)), pool: !late, flame: late ? [.01, .01, .01] : [fire, fire, fire], night: TINT.night.map(() => (1 - daylight(h)[0]) * .55 * ((h > 5.8 && h < 8.6) || (h > 15.8 && h < 17.8) ? 1 : .12)) };
}
const POOL = .66;
const LUM = { day: .085, fire: .014, gas: .049, bulb: .27, night: 0 };
const lumOf = (l, g) => l.clip ? (M.clips[l.clip].lum || LUM)[g] ?? 0 : lerp((M.states[l.i].lum || LUM)[g] ?? 0, (M.states[l.j].lum || LUM)[g] ?? 0, l.t);
const metre = (w, l) => Object.keys(LUM).reduce((s, g) => s + lumOf(l, g) * (w[g][0] + w[g][1] + w[g][2]) / 3, 0);
const iris = L => 2.02 * Math.pow(.10 / (L + .010), .44);         // the eye follows the light less than half way, so a dark room stays dark and a bright one bright

/* ---------------------------------------------------------------- what is on screen at any moment */
const roomOf = c => M.states.reduce((a, s) => s.year <= c.year + .01 ? s : a);
const whenYear = y => { const S = M.states; let i = 0; while (i < S.length - 2 && y >= S[i + 1].year) i++; return { i, j: i + 1, t: clamp((y - S[i].year) / (S[i + 1].year - S[i].year)) } };
function monday(year, t, now) {                                   // t seconds into that day
  const L = MON[year]; let k = 0, s = 0; while (k < L.length - 1 && t >= s + L[k].d) s += L[k++].d;
  const c = L[k], tv = q => ({ scr: q.c === 'c08' || q.c === 'c09' ? .74 + .52 * (calm ? .5 : wob(now * 1.3) * .6 + wob(now * 4.1 + 9) * .4) : undefined, ring: q.c === 'c02' ? 1 : 0 }), p = clamp((t - s) / c.d), over = t - s - c.d, h = over > 0 ? c.h[1] + Math.min(over, 1) * .3 : lerp(c.h[0], c.h[1], p), o = tv(c); if (c.lamp !== undefined) o.lamp = c.lamp;
  if (year === 1900 && k === 0) o.fire = lerp(.0, 1, smooth(.9, 3.4, t)) * (t < 3.4 ? .8 + .2 * wob(now * 7) : 1);      // the fire is laid, and catches
  const tt = t - s;
  if (c.cut) o.lamp = p < .12 ? 1 - smooth(.02, .11, p) : 0;                          // a mantle that has gone out waits for a match
  if (year === 1935 && c.c === 'b02') o.fire = lerp(.3, 1, p);
  let veil = dip && t < .9 ? 1 - smooth(0, .9, t) : 0; if (over > 0) { if (year < 2029 && h > 15) o.lamp = 1; veil = year === 2021 || year === ST.at(-1) ? veil : Math.max(veil, (LAST[year] ? .93 : 1) * smooth(.15, 1.0, over)) }
  if (year === 2021 && over > 0 && ST.at(-1) !== year) { const h2 = 12.3; return { a: { clip: c.c, t: t - s + GAP }, b: whenYear(year), x: smooth(.75, 1.45, over), h: c.h[1] + .08 * Math.min(over, 1), w: mixture(year, c.h[1], now, o), wb: mixture(year, h2, now, { pass: 1 }), say: over > .2 ? LAST[year] : c.s, year, veil: 0, end: over > 1, look: .5, soft: true } }      // one o'clock in the afternoon is no time for the dark
  const n = L[k + 1], x = n && t - s > c.d - GAP ? smooth(c.d - GAP, c.d, t - s) : 0;
  const say = q => q.s0 && (q !== c || tt < (c.t0 || Math.min(2.7, c.d * .52))) ? q.s0 : q.s;
  return { a: c.c ? { clip: c.c, t: t - s + (k ? GAP : 0) } : whenYear(year), b: x ? n.c ? { clip: n.c, t: t - s - c.d + GAP } : whenYear(year) : null, x, h: x ? lerp(h, n.h[0], x * .5) : h, w: mixture(year, h, now, o), wb: x ? mixture(year, n.h[0], now, { ...tv(n), lamp: n.cut ? 1 : n.lamp }) : null, say: over > 0 ? over > .5 ? over > 3.7 && year === ST.at(-1) ? '拖下面的木夹，可以看别的年份' : LAST[year] : over > .2 ? '' : c.s : say(x > .5 ? n : c), year, veil, end: over > 1, look: c.look ? lerp(c.look[0], c.look[1], smooth(c.look[2], c.look[2] + 1.1, tt)) : undefined };
}
let dip = true, landed = 0;                                        // dip: come out of black (the very start, or a jump); landed: let go on this year by hand
const passLamp = h => .5 * (1 - smooth(7.2, 8.8, h)) + .5 * smooth(15.5, 17.2, h);
function arrive(v, y, t, now, o) {                                // no black between the years and the day: the light goes, somebody switches the lamp on (if it is evening already, it stays lit)
  const T = lastOf(y); if (t < T - 1) return v; const g = v.h > 18 ? 0 : smooth(T - 1, T + .35, t), m = monday(y, 0, now), l = m.a, c = l.clip && M.clips[l.clip], P = c && c.loop ? c.n / c.fps : 0;
  const blue = y === 2021 ? lerp(v.h, 8.7, g) : lerp(v.h, 16.25, g) + .6 * smooth(T + .2, T + .95, t) * (g ? 1 : 0); v.w = mixture(v.year, blue, now, { ...o, lamp: (o.lamp ?? passLamp(v.h)) * (1 - g) }); v.h = blue; v.look = l.clip ? aim(l) ?? (c.crop[0] + c.crop[2]) / 2 / M.w : m.look ?? .5; v.soft = true; v.veil = 0;
  v.x = y > 2029 ? smooth(T + .58, T + .80, t) : smooth(T + .42, T + .98, t);      // two who rest and the same two at work: not four of them for long
   if (v.x > 0) { v.b = l.clip ? { clip: l.clip, t: P ? ((t - T - ARRIVE) % P + P) % P : 0 } : l; v.wb = m.w; if (v.x > .5) { v.h = m.h; v.say = m.say } } return v;
}
const TURN = .48; let turn = 0, pace = 0;                                                    // days going by, as an angle, so that slowing down never jumps
function passage(t, now, dt = .016) {                             // the years between, played
  if (landed) return arrive({ a: whenYear(1934.99), b: null, x: 0, h: 12.3, year: 1935, say: '' }, 1935, t, now, { pass: 1 });
  const q = along(t), y = t < WIRE ? q.y : t < PALE ? lerp(1932.9, 1933.6, smooth(WIRE, WIRE + 1.7, t)) : lerp(1933.6, 1935, smooth(PALE, PALE + 1.7, t)), s = t < DARK ? q.rate : 0, o = { pass: 1 }; pace += (s - pace) * (1 - Math.exp(-dt * 6)); turn += dt * 2 * Math.PI * (calm ? .10 : TURN) * pace;
  const v = { a: whenYear(y), b: null, x: 0, h: lerp(12.3, 12.3 + 7 * Math.sin(turn), calm ? .3 * pace : pace), year: y, veil: 1 - smooth(0, .7, t), say: PATH[q.i][2] ?? (PATH[q.i - 1] || [])[2] ?? '', look: PATH[q.i][3] ?? .5 };
  if (PATH[q.i][2] === '') v.say = '';
  if (t > DARK - 1.1) { const g = smooth(DARK - 1.1, DARK - .3, t); v.h = lerp(v.h, 21, g); o.lamp = t < CLICK ? lerp(lerp(.5 * smooth(14.8, 17.2, v.h), 1, g), 0, smooth(DARK - .2, DARK + .35, t)) : 1; o.fire = .9; v.look = .62; v.say = t < WIRE ? '' : t < CLICK - .1 ? '通电了' : t < SOOT + .3 ? '第一次开灯' : t < PALE ? '灯一亮，才看见墙有多黑' : '赶紧重新糊墙纸' }
  if (t > WIRE + 1.2 && t < PALE + .3) { v.x = smooth(WIRE + 1.2, WIRE + 1.7, t) * (1 - smooth(PALE, PALE + .3, t)); v.b = { clip: t < SOOT ? 't01' : 't02', t: Math.max(0, t - (t < SOOT ? CLICK - .15 : SOOT)) }; if (!M.clips[v.b.clip]) { v.b = null; v.x = 0 } }
  v.w = mixture(t > DARK + .4 ? Math.max(y, 1933.6) : Math.min(y, 1933.2), v.h, now, o); return arrive(v, 1935, t, now, o);
}
function road(y, t, now, dt = .016) {                               // the later years, played: slower where something changes
  const R = ROADS[y], T = R.at(-1)[0], q = along(t, R); if (landed || t > T) q.y = y; const s = Math.min(1, q.rate * 1.6) * (1 - smooth(T - 1.2, T - .2, t)); pace += (s - pace) * (1 - Math.exp(-dt * 6)); turn += dt * 2 * Math.PI * (calm ? .10 : TURN) * pace; const h = lerp(12.3, 12.3 + 5.5 * Math.sin(turn), calm ? .3 * pace : pace);
  return arrive({ a: whenYear(Math.min(q.y, y - .01)), b: null, x: 0, h, w: mixture(q.y, h, now, { pass: 1 }), year: q.y, veil: y === 2026 ? 0 : 1 - smooth(0, .7, t), say: t < LINGER ? LAST[ST[ST.indexOf(y) - 1]] : R[q.i][2] ?? '', look: R[q.i][3] ?? .5 }, y, t, now, { pass: 1 });
}
function years(y, now) {                                          // held or dragged by hand
  const s = clamp(speed / 14), beat = 12.4 + 7 * s * Math.sin(now * 2 * Math.PI * (calm ? .10 : TURN)), h = lerp(rest, beat, s); return { a: whenYear(y), b: null, x: 0, h, w: mixture(y, h, now, { pass: 1 }), year: y, veil: 0, say: event(y) };
}
const event = y => { let e = null; for (const [t, s] of EVENTS) if (y >= t && y < t + 3.2) e = `${Math.floor(t)} 年，${s}`; return e || '' };

/* ---------------------------------------------------------------- drawing */
const kal = (u, g, w) => { const f = g === 'flame'; gl.uniform3fv(u.k, f ? [0, 0, 0] : w[g].map(x => x / (M.gain && M.gain[g] || 1))); gl.uniform1f(u.al, f ? 1 : 0); gl.uniform1f(u.pl, w.pool && (g === 'gas' || g === 'bulb') ? POOL : 0) };      // the flame layer travels in alpha
function layer(L, w, to) {
  gl.bindFramebuffer(gl.FRAMEBUFFER, to.f); gl.viewport(0, 0, RW, RH); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.useProgram(PM.p); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); const u = PM.u; let ok = true;
  gl.uniform2f(u.px, 1 / M.w, 1 / M.h);
  if (L.clip) {
    const c = M.clips[L.clip]; let f = Math.max(0, L.t) * c.fps; f = c.loop ? f % c.n : Math.min(f, c.n - 1); const i = Math.floor(f), j = c.loop ? (i + 1) % c.n : Math.min(i + 1, c.n - 1); let mv = c.move && want(c.move.img); if (c.move && !mv) ok = false; if (mv === none) mv = null;
    const say = u => { gl.uniform4f(u.crop, c.crop[0] / M.w, c.crop[1] / M.h, c.crop[2] / M.w, c.crop[3] / M.h); gl.uniform4f(u.fr, i, j, f - i, 0); gl.uniform2f(u.grid, c.cols, c.rows); gl.uniform2f(u.mv, mv ? c.move.top[0] : 0, mv ? c.move.top[1] : 0); gl.uniform2f(u.px, 1 / M.w, 1 / M.h) };
    if (mv && f - i > .001) { gl.disable(gl.BLEND); gl.bindFramebuffer(gl.FRAMEBUFFER, FC.f); gl.useProgram(PW.p); bind(3, mv, PW.u.g); say(PW.u); gl.drawArrays(gl.TRIANGLES, 0, 3); for (const [A, B] of [[FC, FE], [FE, FC]]) { gl.bindFramebuffer(gl.FRAMEBUFFER, B.f); gl.useProgram(PN.p); bind(3, A.t, PN.u.g); say(PN.u); gl.drawArrays(gl.TRIANGLES, 0, 3) } gl.bindFramebuffer(gl.FRAMEBUFFER, to.f); gl.useProgram(PM.p); gl.enable(gl.BLEND) }
    gl.uniform1i(u.mode, 0); say(u); bind(3, FC.t, u.g);
    for (const g in c.img.full) { if (w[g][1] < .002) continue; const a = want(c.img.full[g]), b = c.img.atlas[g] ? want(c.img.atlas[g]) : none; if (!a || !b) { ok = false; continue } if (b === none && a !== none) { gl.uniform1i(u.mode, 2); gl.uniform1f(u.t, -9); bind(0, a, u.a); bind(1, a, u.b); bind(2, black, u.w); kal(u, g, w); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.uniform1i(u.mode, 0); continue } bind(0, a, u.a); bind(1, b, u.b); bind(2, black, u.w); kal(u, g, w); gl.drawArrays(gl.TRIANGLES, 0, 3) }
    const s = roomOf(c).img.night; if (s && w.night[0] > .01) { const a = want(s); if (a) { gl.uniform1i(u.mode, 2); bind(0, a, u.a); bind(1, a, u.b); bind(2, black, u.w); gl.uniform1f(u.t, -9); kal(u, 'night', w); gl.drawArrays(gl.TRIANGLES, 0, 3) } }
  } else {
    const A = M.states[L.i].img, B = M.states[L.j].img, W = M.when && M.when[L.i] ? want(M.when[L.i]) : black; gl.uniform1f(u.t, L.t);
    for (const g of ['day', 'fire', 'gas', 'bulb', 'night', 'flame']) { if (w[g][1] < .002) continue; const a = A[g] && L.t < 1 ? want(A[g]) : null, b = B[g] && L.t > 0 ? want(B[g]) : null; if ((A[g] && L.t < 1 && !a) || (B[g] && L.t > 0 && !b)) ok = false; if (!a && !b) continue; gl.uniform1i(u.mode, (a ? 2 : 0) | (b ? 4 : 0)); bind(0, a || b, u.a); bind(1, b || a, u.b); bind(2, W || black, u.w); kal(u, g, w); gl.drawArrays(gl.TRIANGLES, 0, 3) }
  }
  gl.disable(gl.BLEND); return ok;
}
let ex = 0, fx = .5, shown = 0, onto = null, was = '';
const LOW = { a10: 1, c06: 1, d04: 1, e03: .55, a07: .8, b04: .8 };                                 // on a low, wide screen: scenes that happen on the floor
const AIM = { e04: [.525, .59, 1.1], f01: [.30, .335, .8], a01: .47, b02: .47, b07: .27, d04: [[0, .66], [.35, .66], [1.35, .49], [1.75, .49], [2.75, .70]], e01: [.20, .84, 2.4], e02: .40, t01: .62, e03: [.60, .16, 2.2], e05: [.29, .42, 1.9], c06: .55, e06: .34 }, aim = l => { const A = AIM[l.clip]; if (A && A[0] && A[0].length) { const t = l.t || 0, k = Math.max(1, A.findIndex(q => q[0] > t)), b = t >= A.at(-1)[0] ? A.length - 1 : k, [p, q] = [A[b - 1], A[b]]; return lerp(p[1], q[1], smooth(p[0], q[0], t)) } return A && A.length ? lerp(A[0], A[1], smooth(A[2], A[2] + .8, l.t || 0)) : A };                  // on a narrow screen: what has to be in the picture
const STEAM = { a03: [[.815, .56, .046, .15]], a05: [[.60, .715, .075, .17]], a06: [[.60, .715, .075, .11]], b03: [[.60, .715, .075, .11]], a07: [[.60, .715, .075, .07]], b04: [[.60, .715, .075, .07]], a08: [[.60, .715, .075, .05]], b09: [[.42, .36, .12, .08]], a11: [[.526, .53, .048, .15]], b10: [[.526, .53, .048, .15]], a09: [[.42, .36, .12, .10]], a10: [[.42, .36, .12, .08]], c01: [[.262, .650, .036, .30]], c02: [[.538, .515, .036, .20]], c03: [[.478, .655, .07, .12]], c07: [[.195, .585, .06, .13]], d06: [[.560, .556, .05, .22]], e03: [[.560, .556, .05, .16]], e02: [[.477, .512, .05, .14]] };
function draw(v, now, dt) {
  const okA = layer(v.a, v.w, FA), okB = v.b ? layer(v.b, v.wb || v.w, FB) : true, x = v.b && okB ? v.x : 0;
  if (!(okA && okB) && shown) return false; if (okA && okB) shown = now;      // while pictures load, the last whole one stays up: half a picture is worse than a short wait
  if (x > .5 && v.wb) v.w = v.wb;
  { const q = v.b && x > .5 ? v.b : v.a, id = q.clip || ''; v.cutin = id !== was && !v.label && mode === 'play'; was = id }                 // a cut, not a lamp being lit: the eye is there already
  const L = metre(v.w, v.b && x > .5 ? v.b : v.a), goal = iris(L) * (1 + smooth(2011.5, 2014, v.year || 0) * (.14 + .40 * clamp(v.w.day[1] * 1.4))); ex = ex ? lerp(ex, goal, v.cutin ? .8 : 1 - Math.exp(-dt * (goal < ex ? 7 : 2.4))) : goal;
  const W = cv.width, H = cv.height, asp = W / H, A = M.w / M.h, focus = l => l && l.clip ? aim(l) ?? (M.clips[l.clip].crop[0] + M.clips[l.clip].crop[2]) / 2 / M.w : v.look ?? .5; let view = [0, 0, 1, 1], low = .55; { const q = v.label ? v.b : v.b && x > .5 ? v.b : v.a, id = q.clip || (v.look ? 'y' : ''), to = focus(q); fx = id !== onto && !v.soft ? to : lerp(fx, to, 1 - Math.exp(-dt * 1.8)); onto = id; low = q.clip && LOW[q.clip] || .55 }
  if (asp > A) { const k = A / asp; view = [0, (1 - k) * low, 1, (1 - k) * low + k] } else { const k = asp / A, l = clamp(fx - k / 2, 0, 1 - k); view = [l, 0, l + k, 1] }
  gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, W, H); gl.useProgram(PD.p); const u = PD.u; bind(0, FA.t, u.a); bind(1, FB.t, u.b); gl.uniform1f(u.x, x); gl.uniform1f(u.ex, ex); gl.uniform1f(u.T, calm ? 0 : now % 600); gl.uniform4fv(u.view, view); gl.uniform1f(u.veil, v.veil || 0); gl.uniform1f(u.grain, .047); gl.uniform1f(u.gs, .62 / clamp(W / 1920, .5, 1.6)); gl.uniform4fv(u.fl, M.flame || [0, 0, 0, 0]); const F = M.fire, ff = F && want(F.flames), fc = F && want(F.coal); bind(2, ff || black, u.fs); bind(3, fc || black, u.co); gl.uniform3f(u.fa, ff && fc ? F.n : 0, F ? F.cols : 1, F ? F.top : 1); gl.uniform3fv(u.amb, [0, 1, 2].map(i => .30 * v.w.day[i] + .10 * v.w.gas[i] + .35 * v.w.bulb[i])); gl.uniform1f(u.fw, v.w.flame[1]); gl.uniform1f(u.mg, v.year < 1932.95 && (v.label ?? v.year) < 1933 ? Math.min(1, v.w.lamp || 0) : 0); const lit = x > .5 ? v.b : v.a, fid = lit.clip ? lit.clip.charCodeAt(0) * 7 + +lit.clip.slice(1) : 0; gl.uniform2f(u.fv, fid ? hash(fid) : .3, fid ? hash(fid + 50) : .5); const K = M.clock || [0, 0, 0, 0, 0, 0], tau = 2 * Math.PI; gl.uniform4f(u.ck, K[0], K[1], K[2], K[3]); gl.uniform4f(u.cb, K[4], K[5], v.h / 12 * tau % tau, v.h % 1 * tau); gl.uniform1f(u.flk, calm ? .5 : wob(now * 1.9));
  const st = new Float32Array(12), put = (l, k, o) => { const s = l && STEAM[l.clip]; if (s && !calm) s.forEach((e, i) => { if (o + i < 3) st.set([e[0], e[1], e[2], e[3] * k], (o + i) * 4) }) }; put(v.a, 1 - x, 0); put(v.b, x, 1); gl.uniform4fv(u.st, st); gl.uniform3f(u.stc, .16 * v.w.day[0] + .10 * v.w.gas[0] + .3 * v.w.bulb[0] + .02 * v.w.fire[0], .165 * v.w.day[1] + .075 * v.w.gas[1] + .27 * v.w.bulb[1] + .011 * v.w.fire[1], .17 * v.w.day[2] + .04 * v.w.gas[2] + .2 * v.w.bulb[2] + .004 * v.w.fire[2]);
  gl.drawArrays(gl.TRIANGLES, 0, 3); return okA && okB;
}

/* ---------------------------------------------------------------- the washing line */
const rope = $('rope'), svg = rope.querySelector('svg'), Y0 = 1900; let Y1 = 1935; let rw = 600;
// tags hang at even steps; the years run evenly between two of them
const at = y => { let i = 0; while (i < ST.length - 2 && y >= ST[i + 1]) i++; return (i + (y - ST[i]) / (ST[i + 1] - ST[i])) / (ST.length - 1) }, back = f => { const q = clamp(f) * (ST.length - 1), i = Math.min(ST.length - 2, Math.floor(q)); return lerp(ST[i], ST[i + 1], q - i) };
const near = (y, d = .045) => ST.find(s => Math.abs(at(s) - at(y)) < d / (ST.length - 1));
const ry = f => 20 + 15 * Math.sin(Math.PI * f), rx = f => 34 + f * (rw - 68);
function hang() {
  rw = rope.clientWidth; svg.setAttribute('viewBox', `0 0 ${rw} 84`); const pts = Array.from({ length: 41 }, (_, i) => { const f = i / 40; return `${(rx(f) + (i ? i === 40 ? 34 : 0 : -34)).toFixed(1)},${ry(f).toFixed(1)}` }).join(' ');
  const K = clamp((rw - 68) / (ST.length - 1) / 66, .5, 1), tag = y => { const f = at(y), x0 = rx(f), t0 = ry(f), x = 0, t = 0; return `<g data-y="${y}" style="cursor:pointer" transform="translate(${x0} ${t0}) scale(${K})"${y > 2029 ? ' opacity=".72"' : ''}><path d="M${x - 27} ${t - 1} q13 3 27 1.5 t27 -1 q-1.5 24 1 47 q-14 3.5 -28 .5 t-28 1.5 q2.5 -24 1 -49z" fill="#e6dcc6"/><path d="M${x - 13} ${t + 1} q2 22 0 46 M${x + 12} ${t + 1} q-3 21 1 45" stroke="#b9ab8d" stroke-width="1.4" fill="none" opacity=".55"/><text x="${x}" y="${t + 39}">${y}</text></g>` };
  svg.innerHTML = `<polyline points="${pts}" fill="none" stroke="#1a130b" stroke-width="4" opacity=".5" transform="translate(0 2)"/><polyline points="${pts}" fill="none" stroke="var(--rope)" stroke-width="2.2"/><polyline points="${pts}" fill="none" stroke="#7d6a45" stroke-width="2.2" stroke-dasharray="2 4" opacity=".55"/>${ST.map(tag).join('')}<g id="peg"><path d="M-5 -20 a5 5.5 0 1 1 10 0 q0 4 -1.6 6 q2.6 3 2.6 9 l-1 25 q-.6 4 -2.6 4 t-1.4 -4 l-.6 -20 q-.4 -3 -.8 0 l-.6 20 q.4 4 -1.4 4 t-2.6 -4 l-1 -25 q0 -6 2.6 -9 q-1.6 -2 -1.6 -6z" transform="translate(0 3)" fill="var(--peg)" stroke="#5d4122" stroke-width="1"/><path d="M-2.4 -20 q-.8 4 .6 7 q-1.6 4 -1.6 9" transform="translate(0 3)" stroke="#f0d3a3" stroke-width="1.3" fill="none" opacity=".7"/></g>`; peg();
}
function peg() { const f = clamp(at(year)), g = svg.querySelector('#peg'), q = mode === 'play' && part(pos), d = q && q.day ? clamp((pos - q.t0) / (q.len - TAILS[q.day])) * 34 - 17 : 0; if (g) g.setAttribute('transform', `translate(${(rx(f) + d * clamp((rw - 68) / (ST.length - 1) / 66, .5, 1)).toFixed(1)} ${ry(f).toFixed(1)}) rotate(${(4 * Math.sin(year * 2.1) * clamp(speed / 10) + (mode === 'play' && pos > END - 3.4 && !calm ? 13 * Math.sin(prev * 4.2) * Math.max(0, Math.sin(prev * .7)) : 0)).toFixed(1)}) scale(.80)`) }

/* ---------------------------------------------------------------- playing it */
let mode = 'play', playing = false, pos = 0, year = 1900, speed = 0, rest = 12.6, vel = 0, dragging = false, started = false, shownDay = '';
const DAYNAME = '星期一', hm = h => { h = ((h % 24) + 24) % 24; const m = Math.floor(h * 60 / 5) * 5; return `${String(Math.floor(m / 60)).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}` };
function scene(now, dt) { if (mode === 'years') return years(year, now); const p = clamp(pos, 0, END - .001); const q = part(p), t = p - q.t0, d = playing ? dt : 0; if (q.day) { landed = 0; return monday(q.day, t, now) } dip = false; return q.road === 1935 ? passage(t, now, d) : road(q.road, t, now, d) }
function setPlay(b) { playing = b; $('pic').setAttribute('d', b ? 'M7 4h4v16H7zM14 4h4v16h-4z' : 'M7 4l13 8-13 8z'); $('play').setAttribute('aria-label', b ? '暂停' : '播放'); idle = 0 }
function go(y) { const by = mode === 'years' && y > Y0 && Math.abs(year - y) < 3; mode = 'play'; landed = by ? y : 0; dip = !by; pos = by ? roadOf(y).t0 + lastOf(y) - 1 : dayOf(y).t0; pace = 0; year = y; speed = vel = 0; setPlay(true) }
function toggle() { if (mode === 'years') { const s = near(year); if (s) go(s); else { mode = 'play'; const y = ST.find(s => s > year), R = y === 1935 ? PATH : ROADS[y]; let t = .7; while (t < (y === 1935 ? WIRE : R.at(-1)[0] - .8) && along(t, R).y < year) t += .05; pos = roadOf(y).t0 + t; setPlay(true) } } else { if (pos >= END - .05) { pos = 0; dip = true } setPlay(!playing) } }
function walk(d) {                                                  // scene by scene; from the years between, to the nearest Monday
  const L = []; for (const q of REEL) if (q.day) { let s = q.t0; for (const k of MON[q.day]) { L.push(s); s += k.d } } const n = d > 0 ? L.find(s => s > pos + .05) : L.findLast(s => s < pos - .8); if (n === undefined && d > 0) return; pos = (n ?? 0) + (n ? .04 : 0); ex = 0; idle = 0;
}
function toYear(y, dt = .016) { const o = year; year = clamp(y, Y0, Y1); mode = 'years'; const s = Math.abs(year - o) / Math.max(dt, .008); speed = lerp(speed, s, .35) }
function release() { dragging = false; rope.classList.remove('drag') }
function settle(px = 8) { const s = near(year, Math.max(.045, px / ((rope.clientWidth - 68) / (ST.length - 1)))); if (s) go(s) }          // px: how far off a tag still counts as on it
{
  let px = 0, py = 0, y0 = 0, lt = 0, moved = false, area = null, was = null;
  const down = (e, a) => { if (e.button) return; area = a; px = e.clientX; py = e.clientY; y0 = year; lt = performance.now(); moved = false; vel = 0; was = { mode, pos, playing }; a.setPointerCapture(e.pointerId) };
  const move = e => { if (!area) return; const n = performance.now(), dt = (n - lt) / 1000; if (!moved && Math.abs(e.clientX - px) < 5) return; if (!moved && area === cv && Math.abs(e.clientY - py) > Math.abs(e.clientX - px)) { area = null; return } moved = true; dragging = true; setPlay(false); rope.classList.add('drag'); const b = rope.getBoundingClientRect(), o = year; toYear(area === rope ? back((e.clientX - b.left - 34) / (b.width - 68)) : back(at(y0) - (e.clientX - px) / innerWidth * 1.3 / (ST.length - 1)), dt); vel = lerp(vel, (year - o) / Math.max(dt, .008), .4); lt = n };
  const up = e => { if (!area) return; const a = area; area = null; if (!moved) { if (a === cv) toggle(); else { const b = rope.getBoundingClientRect(), y = back((e.clientX - b.left - 34) / (b.width - 68)), s = near(y, .2); if (s) go(s); else { toYear(y); setPlay(false) } } release(); return } release(); if (was.mode === 'play' && Math.abs(e.clientX - px) < 28) { mode = 'play'; pos = was.pos; vel = speed = 0; setPlay(was.playing); return } if (a === rope || calm || Math.abs(vel) <= .4) { vel = 0; settle(a === rope ? 16 : 8) } };
  for (const a of [rope, cv]) { a.addEventListener('pointerdown', e => down(e, a)); a.addEventListener('pointermove', move); a.addEventListener('pointerup', up); a.addEventListener('pointercancel', () => { area = null; release() }) }
}
addEventListener('keydown', e => { if (e.target.closest && e.target.closest('#about,button') || e.metaKey || e.ctrlKey || e.altKey) return; const step = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (step && mode === 'play') { walk(step); e.preventDefault(); return } const k = { ArrowLeft: -1, ArrowDown: -1, ArrowRight: 1, ArrowUp: 1, PageDown: -5, PageUp: 5 }[e.key]; if (k) { setPlay(false); toYear(Math.round(year + k), .12); e.preventDefault() } else if (e.key === 'Home') { go(1900); e.preventDefault() } else if (e.key === 'End') { go(ST.at(-1)); e.preventDefault() } else if (e.key === 'Enter') { settle(); e.preventDefault() } });
addEventListener('keydown', e => { if (e.key === ' ' && !(e.target.closest && e.target.closest('#about,button'))) { toggle(); e.preventDefault() } });
$('play').addEventListener('click', toggle);
{ const d = $('about').querySelector('div'), f = () => d.classList.toggle('end', d.scrollTop + d.clientHeight > d.scrollHeight - 12); d.addEventListener('scroll', f); $('about').addEventListener('toggle', f); addEventListener('resize', f) }
{ let held = false; $('about').addEventListener('toggle', () => { if ($('about').open) { held = playing; setPlay(false) } else if (held) { held = false; setPlay(true) } }) }
const upright = matchMedia('(max-width:640px) and (orientation:portrait)');       // held upright the controls lie below the picture and may stay
let idle = 0; for (const t of ['pointermove', 'pointerdown', 'keydown']) addEventListener(t, () => { idle = 0 });

/* ---------------------------------------------------------------- sound hook, filled in by sound.js if present */
let snd = null; $('snd').addEventListener('click', () => { if (!snd && window.RoomSound) snd = window.RoomSound(); if (!snd) return; const on = snd.toggle(); $('snd').setAttribute('aria-pressed', on); $('snd').setAttribute('aria-label', on ? '关闭声音' : '打开声音'); $('wav').style.opacity = on ? 1 : 0; $('mut').style.opacity = on ? 0 : 1 });

function size() { const d = Math.min(devicePixelRatio || 1, phone ? 2 : 1.6), r = $('stage').getBoundingClientRect(), k = Math.min(1, 2200 / (r.width * d)); cv.width = Math.round(r.width * d * k); cv.height = Math.round(r.height * d * k); hang() }
new ResizeObserver(size).observe($('stage'));

function ahead() {                                                // fetch in the order it will be needed, decode what is next
  if (mode === 'years') { const q = whenYear(year), n = M.states.length - 1, d = vel < 0 ? -1 : 1; return [q.i, q.i + d, q.i - d, q.i + 2 * d].filter((i, k, a) => i >= 0 && i < n && a.indexOf(i) === k).map(i => ({ i, j: i + 1 })) }
  const list = []; for (const q of REEL) {
    if (q.day) { let s = q.t0; for (const k of MON[q.day]) { list.push([s, k.c ? { clip: k.c } : (z => ({ i: z.i, j: z.j }))(whenYear(q.day))]); s += k.d } }
    else if (q.road === 1935) { [0, 5, WIRE - 1, PALE - 2].forEach((t, i) => list.push([q.t0 + t, { i, j: i + 1 }])); for (const c of ['t01', 't02']) if (M.clips[c]) list.push([q.t0 + WIRE - 1, { clip: c }]) }
    else M.states.forEach((s, i) => { const z = M.states[i + 1]; if (z && s.year >= ROADS[q.road][0][1] && z.year <= q.road) { let t = 0; while (t < q.len && along(t, ROADS[q.road]).y < s.year) t += .1; list.push([q.t0 + t - (t ? .8 : 0), { i, j: i + 1 }]) } });
  }
  list.sort((a, b) => ((a[0] - pos + 2 + END) % END) - ((b[0] - pos + 2 + END) % END)); return list.map(e => e[1]);
}
let lastAhead = 0;
function prefetch(now) {
  if (now - lastAhead < .25) return; lastAhead = now; const L = ahead(); let n = [...store.values()].filter(e => e.busy).length;
  for (const l of L) for (const f of [...files(l), ...(l.i !== undefined && M.when ? [M.when[l.i]] : [])]) { if (!f) continue; const e = grab(f); if (!e.blob && !e.busy && !(performance.now() < (e.wait || 0)) && n < 6) { fetchBlob(e); n++ } }
  for (const l of L.slice(0, used > BUDGET * .8 ? 2 : lean ? 4 : 3)) for (const f of files(l)) { const e = grab(f); if (e.blob && !e.tex && loading < 2) { e.seen = tick; upload(e); return } if (e.tex) e.seen = tick }
}
cv.addEventListener('webglcontextlost', e => { e.preventDefault(); lost = true });
cv.addEventListener('webglcontextrestored', () => { FA = FB = FC = FE = null; for (const e of store.values()) { e.tex = null; e.up = false } used = 0; loading = 0; shown = 0; setup(); size(); lost = false });
let prev = 0, lost = false, slow = 0; const stat = { stall: 0, long: 0, n: 0, res: 0 };
function pacing(dt, ok) {                                         // a machine that keeps missing its frames gets a smaller sum to do
  stat.n++; if (dt > .05) stat.long++; stat.res = RW; if (document.hidden || !ok || loading) return; slow = lerp(slow, dt > .024 ? 1 : 0, .02); if (slow > .6 && RW > 640) { canvasses(Math.round(RW * .7 / 16) * 16); slow = 0; shown = 0 }
}
function frame(ms) {
  requestAnimationFrame(frame); if (lost) { prev = ms / 1000; return } const now = ms / 1000, dt = Math.min(.1, now - prev || .016); prev = now; tick++;
  if (mode === 'play' && playing) { pos += dt; if (pos >= END) { pos = END; setPlay(false) } }
  if (mode === 'years' && !dragging) { if (Math.abs(vel) > .4) { toYear(year + vel * dt, dt); vel *= Math.exp(-dt * (phone ? 5.5 : 2.6)); if (Math.abs(vel) <= .4 || year <= Y0 || year >= Y1) { vel = 0; settle() } } else speed *= Math.exp(-dt * 2.2) }
  prefetch(now); const v = scene(now, dt); if (mode === 'play') { year = v.year; speed = part(pos).road ? 12 : 0 }
  const ok = draw(v, now, dt); if (mode === 'play' && playing && !ok) { pos -= dt; stat.stall += dt }                // wait rather than skip
  pacing(dt, ok);
  const here = part(pos); const Y = String(v.label ?? Math.floor(year + (mode === 'play' && here.day ? .5 : 0) + (year > 2029.5 ? .45 : 0))); if ($('year').textContent !== Y) { $('year').textContent = Y; rope.setAttribute('aria-valuenow', Y) }
  const inDay = mode === 'play' && !!here.day, c = inDay ? `${DAYNAME}${here.day > 2029 ? '（猜的）' : ''}　${hm(v.h)}` : ''; if ($('clock').textContent !== c) $('clock').textContent = c; if ($('line2').textContent !== v.say) $('line2').textContent = v.say; peg();
  idle += dt; $('bar').style.opacity = playing && idle > 3.2 && !upright.matches ? 0 : 1; $('bar').style.transition = 'opacity .8s'; $('about').style.opacity = playing && idle > 3.2 && !$('about').open ? 0 : 1; if (snd) snd.update(v, { playing, mode, dt, clip: v.a.clip && M.clips[v.a.clip], passing: mode === 'play' && !!here.road });
}
async function start() {
  M = await (await fetch(DIR + 'manifest.json')).json(); for (const [k, f] of [['c03', 6.2], ['a13', 5.2], ['c04', 7], ['e06', 4.4]]) if (M.clips[k]) M.clips[k].fps = f;              // done once, not over and over: slow enough to follow
  { const last = M.states.at(-1).year; for (const y in MON) MON[y] = +y > last ? [] : MON[y].filter(k => !k.c || M.clips[k.c]); clockwork(); Y1 = ST.at(-1); rope.setAttribute('aria-valuemax', Y1) } setup(); size();
  const first = [...(M.fire ? [M.fire.flames, M.fire.coal] : []), ...MON[1900].slice(0, 2).flatMap(k => files({ clip: k.c }))], n = first.length; let d = 0; $('pct').textContent = '正在生火…… 0%';
  await Promise.all(first.map(async f => { const e = grab(f); await fetchBlob(e); await upload(e); d++; $('pct').textContent = `正在生火…… ${Math.round(d / n * 100)}%` }));
  $('wait').classList.add('gone'); started = true; setPlay(!calm); requestAnimationFrame(frame);
}
window.room = { seek(p) { mode = 'play'; pos = p; ex = 0; onto = null; setPlay(false) }, years(y) { setPlay(false); toYear(y, 1); speed = 0; vel = 0 }, at: () => ({ pos, year, mode, END, reel: REEL, used, ok: loading === 0 }), go, stat };   // for testing
if (gl) start().catch(e => { $('pct').textContent = '画面没有加载出来，请刷新重试。'; console.error(e) }); else $('pct').textContent = '这个浏览器不支持 WebGL 2，无法显示画面。';
}
