# 又是星期一 · Always Monday

**[打开看 / Open it](https://always-monday.github.io/)** · [30 秒视频](video/always_monday_30s.mp4)

![1900、1956、2021、2030 年的同一间厨房](preview.jpg)

英国北部一间厨房，从 1900 年到 2030 年，镜头一直没动过，每次停下来都是星期一。1900、1935、1970、2026 各有完整的一天，2021 年封城时有短短一天，2030 年是想象的：灶台上面装了一条机械臂，还住进两个机器人。中间的年份只有屋子在变。屋子和人都是虚构的。

*One kitchen in the north of England, seen from one fixed camera, on Mondays from 1900 to an imagined 2030. Monday was washing day. Drag the peg along the washing line, or press play. Everything is modelled and rendered in Blender and relit live in the browser with WebGL2. The captions are in Chinese.*

`docs/` 是成品网页，不依赖任何外部网站，用任意静态服务器打开即可：

    cd docs && python3 -m http.server 8000

## 画面怎么来的

1. `blender/` 里的脚本用 Blender（Cycles）搭出房间和人物，每个动作渲染 8–36 个姿态。每次渲染按光源分层：天光、炉火、煤气灯、电灯、夜色。
2. `blender/pack.py` 把分层打包成 WebP；`blender/slim.py` 去掉用不上的，再给手机另备一套半尺寸的，一段动作一个文件。
3. `docs/room.js` 按时间决定每种光有多亮，叠加后像冲洗胶片那样显影；姿态之间的画面按物体的真实位移补出来；蒸汽、钟的指针是实时画的。炉火是真火：`blender/fire.py` 从一段实拍录像里取出火苗，从一张照片里取出红炭，网页把它们放到炉栅后面，屋里火光的明暗跟着这段火苗走。

## 重新渲染

改过动作的话，先量一遍姿势再渲染（全部片段约 5 分钟，不出图）：

    $B -b --factory-startup -P blender/check_pose.py -- pose.json a07 b04

它会报出手腕侧弯、肘部、相邻姿态的跳动、鞋底高度，以及手或头插进物体的深度。

    B=/Applications/Blender.app/Contents/MacOS/Blender
    $B -b --factory-startup -P blender/when.py -- renders 1920
    $B -b --factory-startup -P blender/render_all.py -- renders 1920 128 80          # 1900 与 1935
    $B -b --factory-startup -P blender/render_later.py -- renders 1920 128 80        # 1935 以后：s5 … s16 是屋子，c* f* d* e* 是 1970、2021、2026、2030 的动作
    $B -b --factory-startup -P blender/when_later.py -- renders 1920                 # 1935 以后哪样东西先换、哪样后换
    python3 blender/pack.py renders packed && python3 blender/slim.py packed docs/layers

`render_all.py` 可以中断后接着跑；末尾加片段名（如 `a05 b07`）就只渲染那几段。每段会记下是哪一版脚本渲的：改过脚本再跑，那一段会整段重来，不会新旧混在一起。内存 8 GB 的机器一次只开一个 Blender，并且每个片段单独起一次（一次全跑，内存会越积越多；单独起时约占 2.4–3.5 GB）。1900 与 1935 整套渲完约 5 小时（一台 M2），1935 以后的还要再加几个小时。

有第二台 Mac 时可以分着渲：把 `blender/` 和 Blender 复制过去，每台只领不同的片段名，最后把输出文件夹合到一起再打包。16 GB 的机器可以同时开两个 Blender（各渲不同片段，设 `PERSIST=1`），比只开一个快近三成。

| 想改什么 | 看哪个文件 |
| --- | --- |
| 房间、炉灶、灯、哪样东西哪一年换 | 1935 年以前 `blender/room.py`、`blender/decor.py`；以后 `blender/later.py` |
| 材质的旧与脏 | `blender/surfaces.py` |
| 每段动作、手里的东西 | 1900 与 1935 `blender/monday.py`；1970、2021、2026、2030 `blender/monday2.py`；两个机器人 `blender/bots.py` |
| 1935 以后的墙纸、地砖、窗帘；包装盒、电脑屏幕、窗外；电视里的播音员 | `blender/make_later.py`；`blender/make_packs.py`；`blender/make_tv.py`；`blender/make_screens.py`（1976 年彩电里的台球、2001 年电脑上的买菜页；牌子和价钱都是编的） |
| 人物的脸、身材、发型（需要 MPFB 插件；`ERA=1900 $B -b -P blender/woman.py -- blender/assets/woman_1900.blend`，`1935`、`1970`、`2026`、`2026m`、`2021k`（九岁左右的孩子，穿毛衣牛仔裤）同理；2021 和 2030 用的是 2026 那一位，2030 头发稍浅）；衣料在 `pose.py` 的 `wardrobe` | `blender/woman.py` → `assets/woman_*.blend` |
| 手怎么握住东西；空着的手怎么放 | `blender/pose.py` 的 `hold`、`fingers`；每段的手肘朝向在 `blender/monday.py` 的 `ARMS` |
| 窗外的街景 | 白天 `blender/make_skyline.py`、`weather_skyline.py`，夜里 `blender/night_skyline.py` |
| 炉火 | `blender/fire.py` → `assets/fire/`；怎么摆在 `docs/room.js` 的 `hearth` |
| 眩光、光晕 | `blender/pack.py` 的 `VEIL` |
| 晾着的衣物 | `blender/linen.py` → `assets/linen.blend` |
| 字幕、每段多长、几点几分 | `docs/room.js` 开头的 `MON` |
| 中间那些年怎么走、在哪停 | `docs/room.js` 开头的 `PATH`（到 1935）和 `ROADS`（以后） |
| 声音 | `docs/sound.js` |

## 查过的史料

- 普雷斯顿棉纺厂的已婚女工：<https://prestonhistory.com/preston-history-library/unpicking-gender-in-prestons-cotton-mills>
- 兰开夏的木底鞋：<https://lancashire.gov.uk/leisure-and-culture/museums/50-objects/item-details/?irn=1073>
- 接在灯头上的电熨斗：<https://1900s.org.uk/1940s-house-ironing.htm>
- 双缸洗衣机：<https://www.1900s.org.uk/1950s-60s-twin-tubs.htm>、[爱尔兰国家博物馆](https://museum.ie/en-IE/Collections-Research/Folklife-Collections/Kitchen-Power/Kitchen-Power-Online/Kitchen-Power-The-Promise-of-Modernity/The-Promise-of-Modernity-Servis-Supertwin-twin-tub)
- 集中供暖的普及：[ONS，General Lifestyle Survey 2011](https://www.ons.gov.uk/peoplepopulationandcommunity/personalandhouseholdfinances/incomeandwealth/compendium/generallifestylesurvey/2013-03-07/chapter4housingandconsumerdurablesgenerallifestylesurveyoverviewareportonthe2011generallifestylesurvey)
- 1961 年以来的家务时间：[Sullivan 等](https://discovery.ucl.ac.uk/10077129/1/Sullivan_AAM_JFTR.pdf)；2023 年：[ONS](https://www.ons.gov.uk/peoplepopulationandcommunity/personalandhouseholdfinances/incomeandwealth/bulletins/timeuseintheuk/23septemberto1october2023)

- 彩电与黑白电视的执照数：[1986 年议会答询](https://api.parliament.uk/historic-hansard/written-answers/1986/mar/25/tv-licences-statistics)；有电脑的人家：[2002 年议会答询](https://api.parliament.uk/historic-hansard/written-answers/2002/may/15/internet-access)；网上买菜：[Tesco.com](https://en.wikipedia.org/wiki/Tesco.com)
- 2021 年 1 月封城：[首相讲话](https://www.gov.uk/government/speeches/prime-ministers-address-to-the-nation-4-january-2021)；封城时的家务：[ISER](https://www.iser.essex.ac.uk/2021/12/20/who-did-the-housework-in-lockdown-britain-and-what-happened-next)；现在的混合办公：[ONS](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/employmentandemployeetypes/articles/whohasaccesstohybridworkingreatbritain/latest)
- 在家喝咖啡（多数冲速溶，胶囊机约四分之一）：[Appinio 2026](https://www.appinio.com/en/blog/coffee-consumption-uk-appinio-study)；胶囊机占家用咖啡机销量近一半：[World Coffee Portal 2023](https://www.worldcoffeeportal.com/Latest/News/2023/June/UK-consumers-embrace-premium-and-specialty-coffee)
- 下午茶原是上流社会的习惯，北方管晚饭叫 tea：[TIME](https://time.com/4640082/teatime-history/)，[Wikipedia](https://www.wikipedia.org/wiki/Teatime)
- 洗碗机的普及（2018 年 49%）：[AMDEA](https://amdea.org.uk/industry-information/our-members-products/dishwashers/)

注意：渲染脚本里机器人那一天仍叫 2036（`NEXT`、`END`、场景 e*），打包时 `slim.py` 把它显示成 2030。

- 搓衣板怎么用：人站在板子后面，板头靠着自己，棱纹朝外：[美国国家公园管理局 Fort Scott 的教学图](https://www.nps.gov/fosc/learn/education/laundress8.htm)。
- 灶能用多少年：[英国灶具零售商的说法](https://www.quinceandcook.co.uk/blogs/quinceliving/how-long-should-a-range-cooker-last)是十二到十八年；这间屋子 2013 年装煤气灶，2024 年换电磁炉，年份是我们定的。

哪样东西哪一年进这间屋子是合理的猜测，不是哪一户的记录。2030 年的机械臂和两个机器人是虚构的，不是哪家公司的产品。

## 图片来源

- 刺绣样布：*Sampler*（1965.78.267），Auckland War Memorial Museum，CC BY 4.0，有裁切和调色
- 维多利亚女王像、两幅米勒作品：Art Institute of Chicago，公有领域
- 炉中红炭：domdomegg，*Hot black coals glowing orange in a barbecue 04*，Wikimedia Commons，CC BY 4.0，有裁切和调色
- 火苗：Aliceinthealice，*Fire Pit in Denmark, Western Australia, 2026*，Wikimedia Commons，CC0
- 模型与材质：Poly Haven、ambientCG、MakeHuman，CC0

## 30 秒的视频

`video/always_monday_30s.mp4`：1920×1280，从 1900 放到 2030，越往后越快。画面是网页自己一帧一帧画出来的，不是录屏：

    python3 blender/film/build.py                              # 用做好的网页生成一个按剪辑表走的版本（film_fwd.js 里的 CUTS）
    WIDE=1 SOUND=room.wav python3 blender/film/shoot.py out.mp4 1   # 无头 Chrome 逐帧截图，同时算出屋里的声音；不加 WIDE 是竖版
    python3 blender/film/score.py room.wav mix.wav up          # 每来一样新东西响一个音，一个比一个高
    zsh blender/film/finish.sh out.mp4 mix.wav always_monday_30s.mp4

脚本开头的路径要换成自己的。

## 没有放进来的

2021 年那个孩子的模型文件（`woman_2021k.blend`）没有放。渲好的画面都在 `docs/layers/` 里；要重渲 2021 年那几段，得先用 `woman.py` 生成它。

## 许可

- 代码：[MIT](LICENSE)
- 画面、声音、视频和自己画的图案：[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh-hans)，用的时候注明“又是星期一 / Always Monday”和这个仓库的地址
- 别人的素材按它们自己的许可，见 [CREDITS.md](CREDITS.md)
