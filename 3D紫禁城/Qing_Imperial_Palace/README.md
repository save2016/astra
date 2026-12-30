# 盛世紫禁城 · 宫城与北京城模型

## 当前分区总装

**从 [宫城总装](blender/宫城_结构校核.blend) 查看，从下表对应模块编辑。** [北京城对位](scenes/北京城_对位.blend)仍只直接引用“宫城母版”。保留 modules/palace 和同级项目目录下的[字体与许可](../models/v10/fonts/)。仅复制两份入口文件会缺少建筑。使用 Blender 4.3.2，打开时禁用自动执行。

[工程说明与操作命令](references/第8.5批工程说明.md) · [机器清单](modules/palace/manifest.json) · [8.5 拆分复测](logs/palace拆分复测.csv) · [圆明三园试拆](logs/yuanmingyuan拆分复测.csv) · [下一批制作提示词](../评审结果/下一步制作提示词.md)

| 编辑入口 | 内容 | MiB |
|---|---|---:|
| [宫城_结构校核](blender/宫城_结构校核.blend) | 保留原机位、基础组合对象和文字，链接下列分区 | 1.35 |
| [三台与礼器](modules/palace/三台与礼器.blend) | 41_三台石作、42_月台礼器 | 1.18 |
| [三殿御路](modules/palace/三殿御路.blend) | 40_三殿御路 | 20.42 |
| [东六宫](modules/palace/东六宫.blend) | B0_东六宫 | 0.48 |
| [中和殿](modules/palace/中和殿.blend) | 31_中和殿四面、90_中和殿明间 | 1.06 |
| [九龙壁](modules/palace/九龙壁.blend) | B3_九龙壁 | 1.46 |
| [乾清宫](modules/palace/乾清宫.blend) | 60_乾清宫柱网门窗、61_乾清宫陈设 | 0.78 |
| [乾隆花园](modules/palace/乾隆花园.blend) | B7_乾隆花园 | 4.51 |
| [交泰殿](modules/palace/交泰殿.blend) | A1_交泰殿 | 0.97 |
| [保和殿](modules/palace/保和殿.blend) | 20_保和殿、A0_保和殿减柱与陈设 | 4.84 |
| [共享材质与构件](modules/palace/共享材质与构件.blend) | 共享材质及跨区网格 (105, 20) | 3.71 |
| [养心殿](modules/palace/养心殿.blend) | 22_养心殿、70_养心明间、71_前殿暖阁、72_后寝 | 1.98 |
| [后三宫连台](modules/palace/后三宫连台.blend) | A3_后三宫连台 | 0.09 |
| [坤宁宫](modules/palace/坤宁宫.blend) | A2_坤宁宫 | 2.21 |
| [城垣与马道](modules/palace/城垣与马道.blend) | B9_城墙与马道 | 0.28 |
| [护城河与驳岸](modules/palace/护城河与驳岸.blend) | C0_筒子河与桥台 | 0.10 |
| [城门角楼与金水河](modules/palace/城门角楼与金水河.blend) | 10_城门与接墙、11_金水河与石桥、V10_CornerTowers | 0.65 |
| [太和殿内景](modules/palace/太和殿内景.blend) | 50_太和殿柱网与门窗、51_御座与地平、52_七扇围屏、53_殿内礼器、54_天花与藻井 | 2.86 |
| [太和殿外檐](modules/palace/太和殿外檐.blend) | 30_太和殿檐脊 | 5.22 |
| [宁寿前区](modules/palace/宁寿前区.blend) | B2_宁寿前区 | 5.21 |
| [宁寿后寝](modules/palace/宁寿后寝.blend) | B8_宁寿后寝 | 5.52 |
| [建福宫花园](modules/palace/建福宫花园.blend) | B6_建福宫花园 | 5.93 |
| [御花园建筑](modules/palace/御花园建筑.blend) | 21_钦安殿、80_天一门、81_堆秀山、82_御景亭 | 3.62 |
| [御花园植物铺地](modules/palace/御花园植物铺地.blend) | 83_御园花木、84_花石子路 | 11.49 |
| [慈宁宫花园](modules/palace/慈宁宫花园.blend) | B5_慈宁宫花园 | 4.51 |
| [文华殿区](modules/palace/文华殿区.blend) | 23_文华殿区 | 5.48 |
| [畅音阁与阅是楼](modules/palace/畅音阁与阅是楼.blend) | B4_畅音阁与阅是楼 | 2.38 |
| [西六宫](modules/palace/西六宫.blend) | B1_西六宫 | 0.20 |

当前含 26 个编辑分区，单独共享库和宫城入口，合计 111.82 MiB。工程按 [palace.json](layout/palace.json) 归属，园林可沿用 [yuanmingyuan.json](layout/yuanmingyuan.json)。下文保留各批出图时的记录。


## 第 20 批 · 太和殿正吻、斗栱彩画与三台石作细部核校（图 305–312）

[第 20 批依据](references/第20批依据.md) · [专项复测 28 项](logs/专项20.csv) · [接触点 20](logs/接触点20.csv) · [模块校核 49 项](logs/模块20.csv) · [机位 20](logs/机位20.json) · [亮度 20](logs/亮度20.csv) · [累计 2910 项](progress.json)

新增 `C2_太和三台细部`（归属 `三台与礼器.blend`）：补全太和殿正吻分块拼缝压条、剑把、背兽与正脊宝珠（362 面）、重檐和玺箍头金带与角科宝珠（864 面）、三台三层环向排水明沟与 36 处转角收水口及台脚散水（900 面）、月台日晷/嘉量/龟鹤护角石座与台脚铜缸八角炭坑石墩（148 面），累计 **2910 项** 模型复测全过。

用 `blender -b --factory-startup --disable-autoexec blender/宫城_结构校核.blend --python-exit-code 1 -P scripts/stills_court.py -- 20` 复出图 305–312。

[305 太和殿正脊东正吻剑把与脊筒拼缝近景](preview/305_太和殿正脊东正吻剑把与脊筒拼缝近景.png) · [306 太和殿正脊东正吻剑把与脊筒拼缝灰模](preview/306_太和殿正脊东正吻剑把与脊筒拼缝灰模.png) · [307 太和殿重檐和玺箍头金带与斗栱近景](preview/307_太和殿重檐和玺箍头金带与斗栱近景.png) · [308 太和殿重檐和玺箍头金带与斗栱灰模](preview/308_太和殿重檐和玺箍头金带与斗栱灰模.png)

[309 三台三层排水明沟与转角收水口近景](preview/309_三台三层排水明沟与转角收水口近景.png) · [310 三台三层排水明沟与转角收水口灰模](preview/310_三台三层排水明沟与转角收水口灰模.png) · [311 月台日晷承座与台脚铜缸炭坑石墩近景](preview/311_月台日晷承座与台脚铜缸炭坑石墩近景.png) · [312 月台日晷承座与台脚铜缸炭坑石墩灰模](preview/312_月台日晷承座与台脚铜缸炭坑石墩灰模.png)

## 第 19 批 · 城防与朝房木石细部深化（图 295–304）

[第 19 批依据](references/第19批依据.md) · [专项复测 44 项](logs/专项19.csv) · [接触点 19](logs/接触点19.csv) · [模块校核 49 项](logs/模块19.csv) · [机位 19](logs/机位19.json) · [亮度 19](logs/亮度19.csv) · [累计 2882 项](progress.json)

完成四座角楼三层檐下逐攒斗栱木作（单座 3,518 面）、四处上城马道四门内侧史实落位与 32 级礓蹉踏步（单座 252 面，零碰撞）、筒子河四处石券涵洞铁栅闸口、端门广场东西朝房逐间格扇门窗/柱础/雀替/踏跺（单段 1,008 面）及阙左右门门扇门钉细部（单门 162 面），累计 **2882 项** 模型复测全过。

用 `blender -b --factory-startup --disable-autoexec scenes/北京城_对位.blend --python-exit-code 1 -P scripts/stills_court.py -- 19` 复出图 295–304。

[295 西北角楼三层斗栱近景](preview/295_西北角楼三层斗栱近景.png) · [296 西北角楼三层斗栱灰模](preview/296_西北角楼三层斗栱灰模.png) · [297 东墙内马道与礓蹉踏步近景](preview/297_东墙内马道与礓蹉踏步近景.png) · [298 东墙内马道与礓蹉踏步灰模](preview/298_东墙内马道与礓蹉踏步灰模.png) · [299 北墙神武门东侧马道落位近景](preview/299_北墙神武门东侧马道落位近景.png)

[300 午门西涵洞铁栅闸口近景](preview/300_午门西涵洞铁栅闸口近景.png) · [301 东朝房北段格扇门窗与柱础近景](preview/301_东朝房北段格扇门窗与柱础近景.png) · [302 东朝房北段格扇门窗与柱础灰模](preview/302_东朝房北段格扇门窗与柱础灰模.png) · [303 阙左门门扇门钉与东朝房转角近景](preview/303_阙左门门扇门钉与东朝房转角近景.png) · [304 阙左门门扇门钉与东朝房转角灰模](preview/304_阙左门门扇门钉与东朝房转角灰模.png)

## 第 18 批 · 总装终验与全库交付校核（图 287–294）

[第 18 批依据](references/第18批依据.md) · [专项复测 41 项](logs/专项18.csv) · [全库资产台账](logs/全库资产终验台账18.csv) · [模块校核 49 项](logs/模块18.csv) · [机位 18](logs/机位18.json) · [亮度 18](logs/亮度18.csv) · [累计 2838 项](progress.json)

完成全部 29 个受控工程文件（合计 119.93 MiB，单件 ≤ 40 MiB）的 SHA-256、相对链接、字体许可、材质槽与相机裁切终验封板，累计 **2838 项** 模型复测全过。

用 `blender -b --factory-startup --disable-autoexec blender/宫城_结构校核.blend --python-exit-code 1 -P scripts/stills_court.py -- 18` 复出图 287–294。

[287 全城终验全景鸟瞰](preview/287_全城终验全景鸟瞰.png) · [288 中轴三大殿终验鸟瞰](preview/288_中轴三大殿终验鸟瞰.png) · [289 太和殿外檐与三台终验近景](preview/289_太和殿外檐与三台终验近景.png) · [290 太和殿外檐与三台终验灰模](preview/290_太和殿外檐与三台终验灰模.png)

[291 内廷后三宫与东西六宫鸟瞰](preview/291_内廷后三宫与东西六宫鸟瞰.png) · [292 宁寿宫与三园终验鸟瞰](preview/292_宁寿宫与三园终验鸟瞰.png) · [293 西北角楼与筒子河终验近景](preview/293_西北角楼与筒子河终验近景.png) · [294 西北角楼与筒子河终验灰模](preview/294_西北角楼与筒子河终验灰模.png)

## 第 17 批 · 皇城中轴与周边衔接深化（图 277–286）

[第 17 批依据](references/第17批依据.md) · [专项复测 37 项](logs/专项17.csv) · [模块校核 49 项](logs/模块17.csv) · [机位 17](logs/机位17.json) · [亮度 17](logs/亮度17.csv) · [累计 2797 项](progress.json)

保持宫城 26 分区零改动，在 `北京城_对位.blend` 中新增 `C1_皇城中轴衔接`：补建午门—端门广场铺地、东西朝房南北四段（含太庙/社稷坛过道口）、阙左门/阙右门，以及神武门—景山 44.5 m 北广场与衔接御路、东西下马碑座。

用 `blender -b --factory-startup --disable-autoexec scenes/北京城_对位.blend --python-exit-code 1 -P scripts/stills_court.py -- 17` 复出图 277–286。

[277 皇城中轴总平](preview/277_皇城中轴总平.png) · [278 午门至端门广场总平](preview/278_午门至端门广场总平.png) · [279 神武门至景山衔接总平](preview/279_神武门至景山衔接总平.png) · [280 午门至端门中轴纵剖](preview/280_午门至端门中轴纵剖.png)

[281 午门端门广场与朝房近景](preview/281_午门端门广场与朝房近景.png) · [282 午门端门广场与朝房灰模](preview/282_午门端门广场与朝房灰模.png) · [283 阙左门与东朝房北段近景](preview/283_阙左门与东朝房北段近景.png) · [284 阙左门与东朝房北段灰模](preview/284_阙左门与东朝房北段灰模.png)

[285 神武门至景山御路衔接近景](preview/285_神武门至景山御路衔接近景.png) · [286 神武门至景山御路衔接灰模](preview/286_神武门至景山御路衔接灰模.png)

## 第 16 批 · 总图套合与跨区碰撞（图 266–276）

[第 16 批依据](references/第16批依据.md) · [专项复测 97 项](logs/专项16.csv) · [跨区碰撞矩阵](logs/跨区碰撞矩阵16.csv) · [高程接缝台账](logs/高程接缝台账16.csv) · [模块校核 49 项](logs/模块16.csv) · [机位 16](logs/机位16.json) · [亮度 16](logs/亮度16.csv) · [累计 2760 项](progress.json)

全量扫描 26 个分区与 `北京城_对位.blend`，清理御花园旧版花木残留冲突 33 件，消除北京城底板与宫城外地坪 5200×5200 m 共面闪烁，闭合午门南桥至端门御道 4.0 m 断口，核定东西墙中 753 m / 南北核心外基 961.4 m 双口径与五处周界夹道净距。

用 `blender -b --factory-startup --disable-autoexec blender/宫城_结构校核.blend --python-exit-code 1 -P scripts/stills_court.py -- 16` 复出图 266–276。

[266 全城同基准总平俯视](preview/266_全城同基准总平俯视.png) · [267 南轴午门至三殿总平](preview/267_南轴午门至三殿总平.png) · [268 北轴御花园至神武门总平](preview/268_北轴御花园至神武门总平.png) · [269 宫城中轴纵剖](preview/269_宫城中轴纵剖.png)

[270 慈宁至宁寿东西横剖](preview/270_慈宁至宁寿东西横剖.png) · [271 午门南桥与驳岸衔接近景](preview/271_午门南桥与驳岸衔接近景.png) · [272 午门南桥与驳岸衔接灰模](preview/272_午门南桥与驳岸衔接灰模.png) · [273 御花园天一门与堆秀山清障近景](preview/273_御花园天一门与堆秀山清障近景.png)

[274 御花园天一门与堆秀山清障灰模](preview/274_御花园天一门与堆秀山清障灰模.png) · [275 宁寿宫东夹道与城墙净距近景](preview/275_宁寿宫东夹道与城墙净距近景.png) · [276 宁寿宫东夹道与城墙净距灰模](preview/276_宁寿宫东夹道与城墙净距灰模.png)

## 第 15 批 · 宫城外围、城墙与护城河

重建八段 10% 收分城墙（底 8.40 m → 顶 6.40 m，无缝接四门接墙）、0.15 m 衬脚石、外侧堞墙与品字形垛口、内侧略低宇墙、外高内低排水坡与吐水石嘴、四角收分墩台及四面内侧马道。四座角楼按《角楼》史料重建为外侧抱厦 1.60 m、内侧抱厦 3.98 m 的不对称十字三层檐形制，宝顶高 27.50 m。筒子河改为单网格连续水体（宽 52 m，水面 Z=-0.750 m，区分内金水河 -0.830 m），补内外石砌收分驳岸与四门三券石拱桥。核对慈宁园西距 4.853 m、宁寿区东距 6.300 m、建福园北距 21.853 m 均无碰撞。东西墙中与南北垣外口径差异、午门南水岸细部及马道精确史位留待第 16 批总图套合复核。

[史料与尺寸](references/第15批依据.md) · [专项 152 项](logs/专项15.csv) · [模块复测](logs/模块15.csv) · [机位](logs/机位15.json) · [亮度](logs/亮度15.csv) · [累计 2663 项](progress.json)

用 `blender -b --factory-startup --disable-autoexec blender/宫城_结构校核.blend --python-exit-code 1 -P scripts/stills_court.py -- 15` 复出图 252–265。

[252 宫城外围同基准俯视](preview/252_宫城外围同基准俯视.png) · [253 城墙与三园净距俯视](preview/253_城墙与三园净距俯视.png) · [254 西南角楼同尺度轴测](preview/254_西南角楼同尺度轴测.png) · [255 东南角楼同尺度轴测](preview/255_东南角楼同尺度轴测.png)

[256 西北角楼同尺度轴测](preview/256_西北角楼同尺度轴测.png) · [257 东北角楼同尺度轴测](preview/257_东北角楼同尺度轴测.png) · [258 东墙与筒子河横剖](preview/258_东墙与筒子河横剖.png) · [259 神武门墙与护城河桥纵剖](preview/259_神武门墙与护城河桥纵剖.png)

[260 西北角楼外檐近景](preview/260_西北角楼外檐近景.png) · [261 西北角楼外檐灰模](preview/261_西北角楼外檐灰模.png) · [262 东北角楼内侧抱厦近景](preview/262_东北角楼内侧抱厦近景.png) · [263 东北角楼内侧抱厦灰模](preview/263_东北角楼内侧抱厦灰模.png)

[264 筒子河驳岸与桥台近景](preview/264_筒子河驳岸与桥台近景.png) · [265 筒子河驳岸与桥台灰模](preview/265_筒子河驳岸与桥台灰模.png)

## 第 14 批 · 慈宁宫花园、建福宫花园与乾隆花园

三处花园按各自格局重建。慈宁宫花园调为南北向，宝相楼归东、吉云楼归西，补横池、单券桥与临溪亭。建福宫花园分东、西两路，乾隆花园重组为四进。宁寿后区中路另建模块，衔接西园与东路戏院。 三处方亭楼阁同高为临时参数。园界精确定位、园石逐块形态、植物史实与密度、叠山磴道、廊路、局部剪边与窗饰，以及三园室内陈设仍待考证。桥池与流杯渠为静态几何，未模拟水力。三园工作边界须在全城套合时复核。

[史料与尺寸](references/第14批依据.md) · [专项 258 项](logs/专项14.csv) · [模块复测](logs/模块14.csv) · [机位](logs/机位14.json) · [亮度](logs/亮度14.csv) · [累计 2511 项](progress.json)

用 `blender -b --factory-startup --disable-autoexec blender/宫城_结构校核.blend --python-exit-code 1 -P scripts/stills_court.py -- 14` 复出图 236–251。

[236 慈宁园南北格局](preview/236_慈宁园南北格局.png) · [237 宝相与吉云两配楼](preview/237_宝相与吉云两配楼.png) · [238 临溪亭与横池](preview/238_临溪亭与横池.png) · [239 贴水看单券](preview/239_贴水看单券.png)

[240 临溪亭纵剖](preview/240_临溪亭纵剖.png) · [241 建福宫东西两路](preview/241_建福宫东西两路.png) · [242 延春阁与南山](preview/242_延春阁与南山.png) · [243 惠风亭紫瓦蓝边](preview/243_惠风亭紫瓦蓝边.png)

[244 乾隆园四进俯视](preview/244_乾隆园四进俯视.png) · [245 古华轩与禊赏亭](preview/245_古华轩与禊赏亭.png) · [246 流杯渠近看](preview/246_流杯渠近看.png) · [247 流杯渠灰模](preview/247_流杯渠灰模.png)

[248 遂初堂门廊](preview/248_遂初堂门廊.png) · [249 符望阁与倦勤斋](preview/249_符望阁与倦勤斋.png) · [250 后寝中路与穿廊](preview/250_后寝中路与穿廊.png) · [251 宁寿三路边界](preview/251_宁寿三路边界.png)

## 第 13 批 · 宁寿宫区中轴、九龙壁与畅音阁

重建皇极门三券七楼、九龙壁、宁寿门、皇极殿和宁寿宫，补连台、甬路与月台器物。畅音阁与阅是楼分置戏院南北，保留北向三层台与看楼前月台。 外檐未逐件彩绘。门殿总图、八字墙、铜狮、舞台暗井与升降设施、寝宫内陈设、九龙壁逐砖釉色和龙纹仍需校图。宁寿后区中路与乾隆花园须一起校界。

[史料与尺寸](references/第13批依据.md) · [专项 199 项](logs/专项13.csv) · [模块复测](logs/模块13.csv) · [机位](logs/机位13.json) · [亮度](logs/亮度13.csv) · [累计 2253 项](progress.json)

用 `blender -b --factory-startup --disable-autoexec blender/宫城_结构校核.blend --python-exit-code 1 -P scripts/stills_court.py -- 13` 复出图 223–235。

[223 宁寿区门殿次序](preview/223_宁寿区门殿次序.png) · [224 九龙壁正投影](preview/224_九龙壁正投影.png) · [225 正龙与海水](preview/225_正龙与海水.png) · [226 九龙壁灰模](preview/226_九龙壁灰模.png)

[227 皇极门三券](preview/227_皇极门三券.png) · [228 从皇极门看宁寿门](preview/228_从皇极门看宁寿门.png) · [229 宁寿门内望皇极殿](preview/229_宁寿门内望皇极殿.png) · [230 皇极月台与器物](preview/230_皇极月台与器物.png)

[231 两殿纵剖](preview/231_两殿纵剖.png) · [232 宁寿宫东次间入口](preview/232_宁寿宫东次间入口.png) · [233 畅音阁三层台](preview/233_畅音阁三层台.png) · [234 寿台回望阅是楼](preview/234_寿台回望阅是楼.png)

[235 戏楼与西侧园界](preview/235_戏楼与西侧园界.png)

## 第 12 批 · 东西六宫院落与夹道

十二院重建为前后两进，按东、西分库。恢复独立长春门与储秀门，修正景阳、咸福三间庑殿顶，补永和宫抱厦、井亭、院门及影壁。三处横向通道接回内廷。 沿用现有不对称院址，未将乾隆京城全图按比例配准。具体面阔尺寸、部分影壁材料、井亭落位、晚清前门窗及逐院纹饰仍需细校，未做室内陈设或地下排水。

[史料与尺寸](references/第12批依据.md) · [专项 387 项](logs/专项12.csv) · [模块复测](logs/模块12.csv) · [机位](logs/机位12.json) · [亮度](logs/亮度12.csv) · [累计 2054 项](progress.json)

用 `blender -b --factory-startup --disable-autoexec blender/宫城_结构校核.blend --python-exit-code 1 -P scripts/stills_court.py -- 12` 复出图 207–222。

[207 东六宫总平](preview/207_东六宫总平.png) · [208 西六宫总平](preview/208_西六宫总平.png) · [209 景仁宫南立面](preview/209_景仁宫南立面.png) · [210 永寿宫南立面](preview/210_永寿宫南立面.png)

[211 景仁石影壁](preview/211_景仁石影壁.png) · [212 景仁石影壁灰模](preview/212_景仁石影壁灰模.png) · [213 景仁宫纵剖](preview/213_景仁宫纵剖.png) · [214 景仁宫横剖](preview/214_景仁宫横剖.png)

[215 东二长街](preview/215_东二长街.png) · [216 东二长街灰模](preview/216_东二长街灰模.png) · [217 延禧与永和](preview/217_延禧与永和.png) · [218 景阳庑殿与学诗堂](preview/218_景阳庑殿与学诗堂.png)

[219 翊坤与储秀分院](preview/219_翊坤与储秀分院.png) · [220 启祥与长春分院](preview/220_启祥与长春分院.png) · [221 内廷东侧出巷](preview/221_内廷东侧出巷.png) · [222 内廷西侧出巷](preview/222_内廷西侧出巷.png)

## 第 11 批 · 后三宫衔接、交泰殿与坤宁宫

交泰殿、坤宁宫与后三宫连台分成三个独立模块。交泰殿补单板座屏、二十五宝盝与东西计时器。坤宁宫改东次间板门、直棂吊搭窗、三面炕、后檐三锅灶与东暖阁，打通原先横栏封堵的连台。 交泰殿火灾前尺度、宝盝逐件次序、坤宁宫分隔及上层、炕灶和屋脊细部仍属推演。未复原烟道、全部祭器和暗梁。乾清宫与两宫之间的绝对位置仍待同基准测图。

[史料与尺寸](references/第11批依据.md) · [专项 225 项](logs/专项11.csv) · [模块复测](logs/模块11.csv) · [机位](logs/机位11.json) · [亮度](logs/亮度11.csv) · [累计 1667 项](progress.json)

用 `blender -b --factory-startup --disable-autoexec blender/宫城_结构校核.blend --python-exit-code 1 -P scripts/stills_court.py -- 11` 复出图 191–206。

[191 后三宫中轴](preview/191_后三宫中轴.png) · [192 乾清宫后望交泰](preview/192_乾清宫后望交泰.png) · [193 交泰殿明间](preview/193_交泰殿明间.png) · [194 无为匾与单板屏](preview/194_无为匾与单板屏.png)

[195 宝盝与漆案](preview/195_宝盝与漆案.png) · [196 宝盝灰模](preview/196_宝盝灰模.png) · [197 铜壶刻漏](preview/197_铜壶刻漏.png) · [198 西次间自鸣钟](preview/198_西次间自鸣钟.png)

[199 交泰与坤宁平面](preview/199_交泰与坤宁平面.png) · [200 坤宁宫南面](preview/200_坤宁宫南面.png) · [201 东次间板门与吊搭窗](preview/201_东次间板门与吊搭窗.png) · [202 三面炕与西南榻](preview/202_三面炕与西南榻.png)

[203 后檐三锅灶](preview/203_后檐三锅灶.png) · [204 东暖阁与阁额](preview/204_东暖阁与阁额.png) · [205 坤宁宫横剖](preview/205_坤宁宫横剖.png) · [206 北廊至坤宁门](preview/206_北廊至坤宁门.png)

## 第 10 批 · 保和殿内景与宴仪空间

保和殿清除旧实墙，保留九间五进深及两重歇山檐，补减柱大厅、前后门窗、两梢间暖阁、六架天花梁、金漆宝座和御题匾联。 九间各开间暂按等距，金柱坐标、座屏扇数、毗卢帽雕样和宴仪净区仍待清代尺样核定。现为常设状态，不铺宴桌。

[史料与尺寸](references/第10批依据.md) · [专项 123 项](logs/专项10.csv) · [模块复测](logs/模块10.csv) · [机位](logs/机位10.json) · [亮度](logs/亮度10.csv) · [累计 1442 项](progress.json)

用 `blender -b --factory-startup --disable-autoexec blender/宫城_结构校核.blend --python-exit-code 1 -P scripts/stills_court.py -- 10` 复出图 178–190。

[178 保和正中](preview/178_保和正中.png) · [179 减柱后横向空间](preview/179_减柱后横向空间.png) · [180 保和座屏](preview/180_保和座屏.png) · [181 保和座屏灰模](preview/181_保和座屏灰模.png)

[182 东暖阁板门](preview/182_东暖阁板门.png) · [183 西暖阁回望](preview/183_西暖阁回望.png) · [184 保和天花梁](preview/184_保和天花梁.png) · [185 保和窗光](preview/185_保和窗光.png)

[186 保和柱网俯视](preview/186_保和柱网俯视.png) · [187 保和纵剖](preview/187_保和纵剖.png) · [188 保和横剖](preview/188_保和横剖.png) · [189 中和殿后望保和](preview/189_中和殿后望保和.png)

[190 保和殿后御路](preview/190_保和殿后御路.png)

## 第 9 批 · 中和殿内景与三殿侧阶校核

中和殿补内四柱、井口天花、梁枋、地平宝座、五联地屏、承足及御题匾联，四面补八处阶侧象眼和边带。保留东西殿门与连台侧阶 6.5 米的南北错位。 内柱位置、屏扇数、地平与象眼尺度均为工程推演。和玺、龙纹与御笔字形仍需原状资料。三台总高、各段确切级数和全城坐标待校。

[史料与尺寸](references/第9批依据.md) · [专项 129 项](logs/专项9.csv) · [模块复测](logs/模块9.csv) · [机位](logs/机位9.json) · [亮度](logs/亮度9.csv) · [累计 1319 项](progress.json)

用 `blender -b --factory-startup --disable-autoexec blender/宫城_结构校核.blend --python-exit-code 1 -P scripts/stills_court.py -- 9` 复出图 161–177。

[161 南门望座](preview/161_南门望座.png) · [162 东门向西](preview/162_东门向西.png) · [163 北门看座后](preview/163_北门看座后.png) · [164 西门向东](preview/164_西门向东.png)

[165 地屏与承足](preview/165_地屏与承足.png) · [166 地屏灰模](preview/166_地屏灰模.png) · [167 明间仰视](preview/167_明间仰视.png) · [168 南门窗光](preview/168_南门窗光.png)

[169 四廊平面](preview/169_四廊平面.png) · [170 殿身纵剖](preview/170_殿身纵剖.png) · [171 殿身横剖](preview/171_殿身横剖.png) · [172 三殿连台](preview/172_三殿连台.png)

[173 东门与偏南登道](preview/173_东门与偏南登道.png) · [174 西门与偏南登道](preview/174_西门与偏南登道.png) · [175 东侧踏跺接地](preview/175_东侧踏跺接地.png) · [176 东侧踏跺灰模](preview/176_东侧踏跺灰模.png)

[177 北御路回望](preview/177_北御路回望.png)

## 第八批 · 御花园堆秀山、古柏与铺地

御花园已重做天一门与两侧便门、堆秀山岩洞和东西磴道、御景亭、古柏花木及花石子路。三批静态图按乾清宫 106–126、养心殿 127–143、御花园 144–160 排列。

**仍需核实**　山石、登道级数、株位和石子纹样属推演，水法只建可见构件。旧园墙、其他亭阁、全园尺寸和植物精细度仍待校准。

[史料与推演](references/第八批依据.md) · [专项复测](logs/专项8.csv) · [机位及光照](logs/机位8.json) · [图像亮度](logs/亮度8.csv) · [进度](progress.json)

[第六至八批离线图册](第六至八批检查图册.html)　含三批共 55 张检查图，保留 preview 目录后打开。重新出图后可执行 `python scripts/court_gallery.py` 更新索引。

| 堆秀山正面 | 连理柏与钦安殿 |
|---|---|
| ![146](preview/146_堆秀山正面.png) | ![154](preview/154_连理柏与钦安殿.png) |

[144 御花园全览](preview/144_御花园全览.png) · [145 天一门外](preview/145_天一门外.png) · [146 堆秀山正面](preview/146_堆秀山正面.png) · [147 柏下望亭](preview/147_柏下望亭.png)

[148 洞口与水法](preview/148_洞口与水法.png) · [149 山洞中剖](preview/149_山洞中剖.png) · [150 御景亭瓦面](preview/150_御景亭瓦面.png) · [151 御景亭灰模](preview/151_御景亭灰模.png)

[152 东磴道](preview/152_东磴道.png) · [153 西磴道](preview/153_西磴道.png) · [154 连理柏与钦安殿](preview/154_连理柏与钦安殿.png) · [155 古柏根干](preview/155_古柏根干.png)

[156 花石子甬道](preview/156_花石子甬道.png) · [157 花石子灰模](preview/157_花石子灰模.png) · [158 门钉与券脚](preview/158_门钉与券脚.png) · [159 洞内仰视](preview/159_洞内仰视.png)

[160 花木近看](preview/160_花木近看.png)

输入 `d3962bafd04ea36695db3a33251b4bbe19613ae0`，本批 198 项，累计 1190 项。EEVEE Next 静帧 960 × 612，仅作内容检查。机位清单的 optics 正数为毫米焦距，负数绝对值为米制正交宽度。亮度按 PNG 编码值统计。下方早期图片仅对应各自出图时的状态。

## 第七批 · 养心殿理政与起居空间

养心殿按政寝分区修复。明间重设御案、宝座与匾额，西暖阁分出读书炕与案几，东侧设榻，穿堂以北补两间寝室、架子床和随墙格。

**仍需核实**　乾隆朝后寝隔断、两侧寝具与西暖阁细部仍为推演。前殿主柱、方柱和抱厦按第二批定位保留。

[史料与推演](references/第七批依据.md) · [专项复测](logs/专项7.csv) · [机位及光照](logs/机位7.json) · [图像亮度](logs/亮度7.csv) · [进度](progress.json)

| 原机窗光 | 西南炕与法帖 |
|---|---|
| ![128](preview/128_原机窗光.png) | ![134](preview/134_西南炕与法帖.png) |

[127 养心院纵深](preview/127_养心院纵深.png) · [128 原机窗光](preview/128_原机窗光.png) · [129 原机辅光](preview/129_原机辅光.png) · [130 御案笔砚](preview/130_御案笔砚.png)

[131 御案灰模](preview/131_御案灰模.png) · [132 朱窗望内](preview/132_朱窗望内.png) · [133 西暖阁书案](preview/133_西暖阁书案.png) · [134 西南炕与法帖](preview/134_西南炕与法帖.png)

[135 东暖阁陈设](preview/135_东暖阁陈设.png) · [136 明间与座后隔扇](preview/136_明间与座后隔扇.png) · [137 穿堂通寝](preview/137_穿堂通寝.png) · [138 西寝床罩](preview/138_西寝床罩.png)

[139 西寝灰模](preview/139_西寝灰模.png) · [140 东寝与床几](preview/140_东寝与床几.png) · [141 前后纵剖](preview/141_前后纵剖.png) · [142 后寝随墙格](preview/142_后寝随墙格.png)

[143 前寝分区](preview/143_前寝分区.png)

输入 `455727b834890a71964590b871f670019e950bc3`，本批 101 项，累计 992 项。EEVEE Next 静帧 960 × 612，仅作内容检查。机位清单的 optics 正数为毫米焦距，负数绝对值为米制正交宽度。亮度按 PNG 编码值统计。下方早期图片仅对应各自出图时的状态。

## 第六批 · 乾清宫内景与门窗陈设

乾清宫按召见、受贺用途重建，保留重檐庑殿外形，改造前后槅扇、58 柱与平顶、明间御座、五扇座屏、暖阁隔断、灯帘和后穿堂。图 106–126 在当前工程静态出图。

**仍需核实**　乾清宫现殿为 1798 年重建。减柱、暖阁、仙楼、屏扇数和器物摆位均须以火灾前资料再核。匾文有据，字形未摹原笔。

[史料与推演](references/第六批依据.md) · [专项复测](logs/专项6.csv) · [机位及光照](logs/机位6.json) · [图像亮度](logs/亮度6.csv) · [进度](progress.json)

| 南门望内 | 东侧图史与宫灯 |
|---|---|
| ![107](preview/107_南门望内.png) | ![125](preview/125_东侧图史与宫灯.png) |

[106 后三宫关系](preview/106_后三宫关系.png) · [107 南门望内](preview/107_南门望内.png) · [108 原机窗光](preview/108_原机窗光.png) · [109 原机辅光](preview/109_原机辅光.png)

[110 偏轴窗光](preview/110_偏轴窗光.png) · [111 偏轴辅光](preview/111_偏轴辅光.png) · [112 柱网俯视](preview/112_柱网俯视.png) · [113 中轴纵剖](preview/113_中轴纵剖.png)

[114 过座横剖](preview/114_过座横剖.png) · [115 南槛剖面](preview/115_南槛剖面.png) · [116 槅扇外侧](preview/116_槅扇外侧.png) · [117 槅扇灰模](preview/117_槅扇灰模.png)

[118 窗内望外](preview/118_窗内望外.png) · [119 御座正面](preview/119_御座正面.png) · [120 御座侧面](preview/120_御座侧面.png) · [121 御座背面](preview/121_御座背面.png)

[122 匾额与座屏](preview/122_匾额与座屏.png) · [123 西暖阁帷幔](preview/123_西暖阁帷幔.png) · [124 灯帘灰模](preview/124_灯帘灰模.png) · [125 东侧图史与宫灯](preview/125_东侧图史与宫灯.png)

[126 座屏背面与穿堂](preview/126_座屏背面与穿堂.png)

输入 `8f0ed4b9f9260ec9153742ff1ad0b4191346bd83`，本批 181 项，累计 891 项。EEVEE Next 静帧 960 × 612，仅作内容检查。机位清单的 optics 正数为毫米焦距，负数绝对值为米制正交宽度。亮度按 PNG 编码值统计。下方早期图片仅对应各自出图时的状态。

## 第五批 · 太和殿内景与礼制陈设

当前工程基于 `11443aff5a06956d6a827e9e6dedafb3440ed838` 制作。先开上方两份工作工程。查看 [第五批史料与推演](references/第五批依据.md) · [156 项专项复测](logs/第五批内景复测.csv) · [进度](progress.json) · [第六批制作提示词](../评审结果/下一步制作提示词.md)

| 南门望向宝座 | 由下仰看藻井 |
|---|---|
| ![南门望内](preview/78_南门望内.png) | ![藻井](preview/98_蟠龙藻井实材.png) |

在母版集合中按以下分组编辑。原合并内景、重复门窗和实心封顶已替换，原相机与既有外朝模型保留。

| 集合 | 范围 |
|---|---|
| 50_太和殿柱网与门窗 | [72 根柱测点](logs/太和殿柱网.csv)含第三批保留的八根侧柱。重排前后檐柱与内柱，六根金柱各附沥粉云龙，前后 40 扇金扉、16 扇窗，南面中央开启两扇。保留匾额及南北檐的共用梁枋 |
| 51_御座与地平 | 三路七级地平、髹金椅及承足。金砖 Z=8.67，台面 Z=10.63，硬座面 Z=11.12 |
| 52_七扇围屏、53_殿内礼器 | 每扇正背独立龙饰，四对宝象、甪端、仙鹤、香亭。[50 个承面采样点](logs/殿内落座.csv) |
| 54_天花与藻井 | 团花天花、方井、八角与圆井、俯首蟠龙和悬珠。井顶与上檐中央间距 0.232 m |

### 图 78–105

| 位置 | 静态检查图 |
|---|---|
| 门内外与照明 | [78 南门望内](preview/78_南门望内.png) · [79 原机位窗光](preview/79_原机位窗光.png) · [80 原机位辅光](preview/80_原机位辅光.png) · [81 偏轴窗光](preview/81_偏轴窗光.png) · [82 偏轴辅光](preview/82_偏轴辅光.png) |
| 柱网、剖面和地平 | [83 柱网俯视](preview/83_柱网俯视.png) · [84 中轴纵剖](preview/84_中轴纵剖.png) · [85 御座横剖](preview/85_御座横剖.png) · [86 门槛剖面](preview/86_门槛剖面.png) · [87 地平接地](preview/87_地平接地.png) |
| 御座与承足 | [88 宝座正面实材](preview/88_宝座正面实材.png) · [89 宝座正面灰模](preview/89_宝座正面灰模.png) · [90 宝座侧面实材](preview/90_宝座侧面实材.png) · [91 宝座侧面灰模](preview/91_宝座侧面灰模.png) · [92 宝座背面实材](preview/92_宝座背面实材.png) · [93 宝座背面灰模](preview/93_宝座背面灰模.png) |
| 围屏与礼器 | [94 七扇围屏实材](preview/94_七扇围屏实材.png) · [95 七扇围屏灰模](preview/95_七扇围屏灰模.png) · [104 围屏背面](preview/104_围屏背面.png) · [100 礼器与御座实材](preview/100_礼器与御座实材.png) · [101 礼器与御座灰模](preview/101_礼器与御座灰模.png) |
| 柱龙与藻井 | [96 盘龙金柱实材](preview/96_盘龙金柱实材.png) · [97 盘龙金柱灰模](preview/97_盘龙金柱灰模.png) · [98 蟠龙藻井实材](preview/98_蟠龙藻井实材.png) · [99 蟠龙藻井灰模](preview/99_蟠龙藻井灰模.png) |
| 外部与机位关系 | [102 殿顶与月台](preview/102_殿顶与月台.png) · [103 门内仰视](preview/103_门内仰视.png) · [105 右侧柱列](preview/105_右侧柱列.png) |

[机位、光照与剖切记录](logs/第五批机位.json) · [PNG 亮度统计](logs/第五批亮度.csv) · [内殿建模](scripts/imperial_hall.py) · [沥粉与雕饰](scripts/dragonwork.py)

EEVEE Next，1088 × 704，3 采样。78、102 使用全场。内景隔离太和殿室内、下檐瓦面、侧柱与原石台，单件照保留台座。83 临时在 Z=14.82 水平切开，84 取 X=0，85 取 Y=−74.28。赭色表示临时截面。86 仅显示南阶、台座、地砖与门槛，浅黄为接阶、棕色为台明、蓝绿为砖、红色为槛。79–82 比较原机位和偏轴窗光，辅光图临时关闭点光阴影。88–101 每双数图与随后灰模同机位、同光向。

五批共 710 项检查。原框宽深与参考测绘仍有偏差，侧檐八柱和内柱轴线尚未完全套合。七扇折角、礼器摆位、藻井相对座心偏移属推演。低采样阴影、贴金、木纹、门窗和雕饰仍需打磨。未进行视频或声音制作。

## 第四批 · 三殿御路、汉白玉栏板、螭首与月台礼器

以下记录第四批出图时的状态。[乾隆朝依据与推演](references/第四批依据.md)

| 保和北九龙石 | 三台转角 |
|---|---|
| ![斜光看浮雕](preview/41_九龙石斜光.png) | ![三台转角](preview/53_三台转角.png) |
| ![太和殿月台](preview/66_太和月台陈设.png) | ![龟甲和石座](preview/56_铜龟实材.png) |

- **40_三殿御路**　8 块独立御路石。保和殿北下段按露明斜长 16.57 m、宽 3.07 m 建九立龙浮雕。太和殿南、中和殿南北分别建模。同步调整踏跺、垂带、接阶和地面御道收口。[御路剖线](logs/御路剖线.csv)
- **41_三台石作**　1,208 跨栏板，望柱下设 1,142 个螭首，带台面入口、斜槽和中空出口。逐口验证几何通道，未做水流模拟。[螭首通道](logs/螭首通道.csv)
- **42_月台礼器**　十八件鼎式香炉、铜龟铜鹤各一对、四缸、东晷西量，共 28 件独立对象。每件保留原座、摆位和标高记录。[器物清单](logs/月台器物清单.csv)
- **复验**　[第四批专项 244 项](logs/第四批石作复测.csv)加前三批 310 项，共 554 项。三台高度沿用 8.00 m，与公开 8.13 m 有差异。太和南分段龙数、螭首逐层数、炉缸位置、嘉量方圆均留待档案校准。雕刻、金属和石纹仍需精修。

### 本批 39 张检查图

EEVEE Next，5 采样，1088 × 704，图 40 为 688 × 1232。图 39、44、48、66、67 使用完整场景，其他图为局部、剖切或单件照。图 43 取北御路轴向薄片，青色为御路石，赭色为承台。图 52 沿 X=20 m 剖开螭首与柱座，赭色标注截面。灰模与对应实材使用同机位同光照。临时操作不保存至工程。[相机与光向记录](logs/第四批机位.json) · [出图脚本](scripts/stills_stone.py)

| 范围 | 静态图 |
|---|---|
| 整组关系 | [67 三台全景](preview/67_三台全景.png) · [66 太和月台陈设](preview/66_太和月台陈设.png) · [48 中和东接阶](preview/48_中和东接阶.png) |
| 保和北 | [39 保和北仰视](preview/39_保和北仰视.png) · [40 保和北正投影](preview/40_保和北正投影.png) · [41 九龙石斜光](preview/41_九龙石斜光.png) · [42 九龙石灰模](preview/42_九龙石灰模.png) · [43 保和北侧剖](preview/43_保和北侧剖.png) |
| 太和南 | [44 太和殿南御路](preview/44_太和殿南御路.png) · [68 太和南正投影](preview/68_太和南正投影.png) · [74 太和南仰视](preview/74_太和南仰视.png) · [45 太和南上层](preview/45_太和南上层.png) · [69 太和南灰模](preview/69_太和南灰模.png) |
| 中和南 | [46 中和殿南御路](preview/46_中和殿南御路.png) · [70 中和南正投影](preview/70_中和南正投影.png) · [75 中和南低视](preview/75_中和南低视.png) · [71 中和南灰模](preview/71_中和南灰模.png) |
| 中和北 | [47 中和殿北御路](preview/47_中和殿北御路.png) · [76 中和北正投影](preview/76_中和北正投影.png) · [77 中和北低视](preview/77_中和北低视.png) · [72 中和北灰模](preview/72_中和北灰模.png) |
| 汉白玉栏板 | [49 石栏外立面](preview/49_石栏外立面.png) · [50 石栏内立面](preview/50_石栏内立面.png) · [73 石栏灰模](preview/73_石栏灰模.png) · [53 三台转角](preview/53_三台转角.png) |
| 排水 | [51 螭首出水口](preview/51_螭首出水口.png) · [52 螭首纵剖](preview/52_螭首纵剖.png) |
| 鼎、龟、鹤 | [54 鼎式香炉实材](preview/54_鼎式香炉实材.png) · [55 鼎式香炉灰模](preview/55_鼎式香炉灰模.png) · [56 铜龟实材](preview/56_铜龟实材.png) · [57 铜龟灰模](preview/57_铜龟灰模.png) · [58 铜鹤实材](preview/58_铜鹤实材.png) · [59 铜鹤灰模](preview/59_铜鹤灰模.png) |
| 缸、日晷、嘉量 | [60 铜缸实材](preview/60_铜缸实材.png) · [61 铜缸灰模](preview/61_铜缸灰模.png) · [62 日晷实材](preview/62_日晷实材.png) · [63 日晷灰模](preview/63_日晷灰模.png) · [64 嘉量实材](preview/64_嘉量实材.png) · [65 嘉量灰模](preview/65_嘉量灰模.png) |

## 第三批 · 外朝三殿檐脊与门窗

以下 28–38 图记录第三批出图时的形制。三台和陈设以第四批工程为准。

[第三批依据与推演](references/第三批依据.md) · [外朝专项复测](logs/第三批外朝复测.csv) · [当前进度](progress.json)

| 检查区域 | 模型变化 | 检查图 |
|---|---|---|
| 太和殿 · 30_太和殿檐脊 | 两层庑殿屋坡与檐间围护，东西正吻各高 3.40 m，侧面五开间。瓦垄、瓦当和滴水沿四边生成 | [重檐](preview/28_太和殿重檐庑殿.png) · [东正吻](preview/29_太和殿东正吻.png) |
| 太和殿与保和殿 | 太和殿每角十件、保和殿每角九件。两层四角共 152 件，分兽种造型，釉面有程序色差和微凹凸 | [太和上檐](preview/30_太和殿上檐十兽.png) · [保和上檐](preview/37_保和殿上檐九兽.png) |
| 太和殿檐下 | 上下檐四面共享分层斗栱和梁枋，枋心改用双龙、火珠与卷云线脚 | [檐底承托](preview/31_太和殿檐下.png) · [枋心近景](preview/32_和玺枋心.png) |
| 中和殿 · 31_中和殿四面 | 单檐攒尖和鎏金宝顶，四面廊及金砖地。打通原实心殿身，南 12、东 4、北 4、西 4 扇槅扇分别绕门边转动 | [南面](preview/33_中和殿南面.png) · [东面](preview/34_中和殿东面.png) · [西北侧](preview/35_中和殿北与西.png) · [槅扇近景](preview/36_中和殿槅扇.png) · [三殿总览](preview/38_外朝三殿.png) |

| 太和殿上檐 | 中和殿四面开门 |
|---|---|
| ![太和殿上檐十兽](preview/30_太和殿上檐十兽.png) | ![中和殿西北侧](preview/35_中和殿北与西.png) |

本批新增 81 项复测，含 16 排走兽的数量、次序及落脚，四向槅扇的开合与通视，太和殿正吻、构件实例和北京城对位。加上首批 155 项、第二批 74 项，共 310 项。开合测试只在内存执行，交付时各面中央两扇打开。图 28–38 以 EEVEE Next、1152 × 648、5 采样渲染，图号、机位和焦距保存在 [stills_architecture.py](scripts/stills_architecture.py)。

**尚待细化**　太和殿柱心框保留 60 × 32 m，参考研究所列通面阔、通进深为 60.11 × 33.33 m，后续需校准测点与内景。走兽及大吻为简化造型，未做领头仙人，和玺与斗栱是分区、层次样板。中和殿内部尚缺地屏、宝座和天花陈设。检查结果不能单独证明历史复原精度、材质写实度或全路径通行。

## 第二批 · 乾隆时期建筑形制

以下图 16–27 记录第二批出图时的形制。保和殿走兽以第三批图 37 为准。

本批在第一批母版基础上更新两份工作工程，输入基线为 `78a40408a525cb7d8d1f33f6af6d87fe8d3ee66f`。原始 v10 模型保持不变。场景采用米制，北为 +Y。两份工程仍各有 15 和 6 个原机位。所有图均为静态检查图。

**复核入口**　[文献、尺寸及推演范围](references/第二批依据.md) · [74 项本批复测](logs/第二批形制复测.csv) · [155 项首批回归检查](logs/几何复测.csv)

| 母版集合 | 主要改动 | 查看检查图 |
|---|---|---|
| 20_保和殿 | 重檐歇山，封两侧山花和重檐间隙，侧面改五进深。上下檐各四角，每角九个走兽简模 | [东山面](preview/16_保和殿东山面.png) · [重檐](preview/17_保和殿重檐.png) · [檐角](preview/27_保和殿檐角.png) |
| 21_钦安殿 | 用五间三进深柱脚数据重排下檐。平顶板四周起脊，中央设宝瓶，前加三间抱厦 | [盝顶俯视](preview/18_钦安殿盝顶.png) · [正面](preview/19_钦安殿正面.png) |
| 23_文华殿区 | 五间文华门、文华殿和主敬殿、穿廊、东本仁与西集义。北设六间文渊阁、石桥、方池、碑亭。东侧建传心殿院组主要体量 | [全院](preview/20_文华殿院落.png) · [穿廊](preview/21_文华主敬穿廊.png) · [文渊阁](preview/22_文渊阁与方池.png) · [传心殿](preview/26_传心殿院落.png) |
| 22_养心殿 | 前殿通面阔 36 m，通进深 12 m。前檐四根主圆柱、六根方柱，偏西两大间前接卷棚抱厦 | [前檐](preview/23_养心殿前檐.png) · [抱厦](preview/24_养心殿抱厦.png) · [柱网水平剖视](preview/25_养心殿柱网.png) |

| 保和殿东山面 | 钦安殿盝顶 |
|---|---|
| ![保和殿](preview/16_保和殿东山面.png) | ![钦安殿](preview/18_钦安殿盝顶.png) |
| **文华殿院落** | **养心殿柱网** |
| ![文华院](preview/20_文华殿院落.png) | ![养心柱网](preview/25_养心殿柱网.png) |

图 16–27 为本批出图，EEVEE Next、1152 × 648、5 采样。图 25 是专项诊断图，在内存副本中隐藏屋面和非目标构件，按 Z=3.5 m 横剖前殿及抱厦柱身，红圆为圆柱，蓝方为方柱。自图下向上看，第一排列为抱厦，第二排为前殿前檐。切面未写回模型。

**当前限度**　按约 1780 年的形制制作结构模型，尚未完成历史测绘级复原。柱位和地坪按几何复测，具体推演另见依据表。走兽、斗栱、木雕、彩画和室内陈设尚需精作。台阶收口、附属房舍、植被和水系仍需结合实测平面细化。没有制作视频。

## 第一批 · 门墙、水系与支承

以下 01–15 图记录第一批修复时的观察结果，远景建筑和个别局部以最新母版为准。

![午门及掖门](preview/01_午门.png)

![五座金水桥](preview/03_金水五桥.png)

## 改动与验证

| 部位 | 本批处理 | 证据 |
|---|---|---|
| 城门 | 移除黑块和实心门台，按现有标高生成贯通券洞。午门三正门加两掖门，其余三门各三券。28 扇门分设门轴，带门钉、门环、横闩构件。默认开启，单扇局部 Z 旋转归零即可关闭 | [午门洞内](preview/08_门扇.png) · [神武门](preview/13_神武门.png) · [西华门](preview/14_西华门.png) · [东华门](preview/15_东华门.png) |
| 墙垣 | 衔接四门与宫墙，补墙体收分、顶面和女墙。复查午门 X=±57 等接缝，原通透位置有墙体阻挡 | [午门东侧接墙](preview/02_午门侧接.png) |
| 水系与五桥 | 拆除五段式水平桥板，重建桥拱、券石、栏板、望柱。地坪分区，去掉覆盖全城的共面石层，御路在桥头收坡，桥下留出水路 | [拱腹](preview/04_桥下.png) · [中桥看太和门](preview/09_御道.png) |
| 三台 | 撤掉厚 0.24 m 的跨接板，按各层收分补台身和两侧栏板，清理中线横栏 | [太和殿与中和殿之间](preview/06_三台.png) |
| 门厅 | 打通太和门、乾清门中央三跨及养心门、坤宁门主通道，处理养心门院墙穿插和坤宁门前标高 | [太和门反打](preview/07_太和门.png) · [乾清门](preview/11_乾清门.png) · [养心门](preview/10_养心门.png) · [坤宁门](preview/12_坤宁门.png) |
| 养心殿 | 补足穿堂、后寝台下 1.2 m 支承，开前殿后墙和穿堂中线，后寝留出内部空间。寝具、隔断待制作 | [贴地查支承](preview/05_后寝基座.png) |
| 远近场景 | 去掉北京城工作副本内重复宫城，保留城市、景山、皇城外围及相机，改用同一套建筑。地面说明字不参与渲染，建筑匾额保留 | [复测记录](logs/几何复测.csv)中四角、四门与太和殿 9 个控制点最大顶高差为 0，四角顶高均 27.55 m |

### 复验口径

- [检查脚本](scripts/check.py)实际重开两份文件。155 条记录通过，包含资产、字体、射线、几何和坐标检查。复制到独立目录后重复验证，结果一致。渲染检查图使用 EEVEE Next、960 × 540、4 采样，位置见 [stills.py](scripts/stills.py)。云端软件渲染初始化有 EGL 提示，15 张均已输出。
- 城门开闭测试分别对各门洞做双向采样。关闭操作只在内存里执行。接墙抽测 Z=1.65、4、8。门道射线通畅不能证明整条路线无碰撞，台阶和门槛仍须实地尺度校准。
- 每桥沿中线和左右 1.6 m 三线、每线 361 点采样，端点内收 1 mm 防止射线落在边界。相邻 5 cm 最大高差约 1.14 cm，另测桥头前后各 1 cm，落差小于 2 mm。水面 Z=−0.83。桥腹下横向射线畅通。
- 连台检测分别抽取 Y=−45、13 的四个高度，直接测结构网格，排除装饰线脚干扰。后寝与穿堂抽测台身底面、顶面和通道。
- 分开验证相对路径和非空文字几何，宫城有 15 个相机、36 个文字对象，北京城有 6 个相机、80 个文字对象。中文形制、匾文及满汉书写尚未逐字考证。

### 范围和待核项

[依据与推演](references/依据与推演.csv) 区分了文献与技术假设。券洞比例、掖门朝向与中心、门扇细节、桥曲线、水位和台基节点采用现有坐标下的结构推演，未按 1780 年原图完成精确套合。内金水河仍沿用中段范围，水系两端、午门外明暗水界和外桥尚待考证。第二批已处理四处重点形制。栏板雕饰、材质、倒影和光照仍为检查级。应先校这些形制与尺度，再批量精雕。

## 重跑

使用本目录为工作目录。运行环境为 Blender 4.3.2 自带 Python，无额外 Python 依赖。复测会更新 CSV，出图会写入 preview。出图修改只存在于内存。第二、三批出图命令末尾可加 `-- 16 25` 单独复拍指定图。

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/check.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/check_architecture.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/check_outer_halls.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/check_stone.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/check_interior.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/check_qianqing.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/check_yangxin.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/check_garden.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/check_zhonghe.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/check_baohe.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/check_rear_halls.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/check_six.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/check_ningshou.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/check_gardens.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/check_modules.py -- --standalone
python scripts/check_handoff.py
blender -b --factory-startup --disable-autoexec "blender/宫城_结构校核.blend" --python-exit-code 1 -P scripts/stills_stone.py
blender -b --factory-startup --disable-autoexec "blender/宫城_结构校核.blend" --python-exit-code 1 -P scripts/stills_architecture.py
blender -b --factory-startup --disable-autoexec "blender/宫城_结构校核.blend" --python-exit-code 1 -P scripts/stills.py
```

第六批在副本中执行 `blender -b --factory-startup --disable-autoexec "blender/宫城_结构校核.blend" --python-exit-code 1 -P scripts/stills_court.py -- 6`，末尾可增加空格分隔的图号。

第七批在副本中执行 `blender -b --factory-startup --disable-autoexec "blender/宫城_结构校核.blend" --python-exit-code 1 -P scripts/stills_court.py -- 7`，末尾可增加空格分隔的图号。

第八批在副本中执行 `blender -b --factory-startup --disable-autoexec "blender/宫城_结构校核.blend" --python-exit-code 1 -P scripts/stills_court.py -- 8`，末尾可增加空格分隔的图号。

第五批出图在副本中按下列命令执行。第一行可追加 `-- 88 89` 等图号单独重拍，再重算亮度。渲染时 CPU 软件驱动可能报告 EGL 提示，请核对每个 PNG 及机位清单。剖切只作用于临时副本。

```sh
blender -b --factory-startup --disable-autoexec "blender/宫城_结构校核.blend" --python-exit-code 1 -P scripts/stills_interior.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/interior_exposure.py
```

第四批用 `stills_stone.py`，不指定图号会重拍 39–77，末尾加 `-- 41 42` 可只拍九龙石斜光与灰模并更新机位清单。只重拍第三批时，在 `stills_architecture.py` 的命令末尾加 `-- 28 29 30 31 32 33 34 35 36 37 38`。未指定图号会重拍 16–38。若要保留各批原图，请在工作副本中重拍。

**保持制作提示词同步**　每批完成后，在 `progress.json` 登记本批输入、图号、实测和下一批主题，同时更新项目首页、本页与 [Bot 提示词](../评审结果/下一步制作提示词.md)。交接脚本检查文件、链接、日志和下一批标题。暂存模型后执行 `python scripts/check_handoff.py --staged`，额外核对同次提交包含本页、进度和提示词。脚本只读，不会自动改写或提交。

重建需要完整仓库中的 `models/v10` 原始资产。先复制工作目录保护手工编辑。默认若检测到已生成的任一工程则停止。只在确认要重建的副本内显式追加 `-- --replace-generated` 才会更新有变化的总装、模块和清单。手工保存过的模块请先参阅第 8.5 批工程说明。

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/build.py
```
