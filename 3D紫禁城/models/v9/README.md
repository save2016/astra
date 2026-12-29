# v9 模型与检查图

[紫禁城主场景](scene/forbidden_city_with_gardens_refined.blend) · [原始交付说明](README_v9.txt) · [四个原始分卷](../../archives/v9/) · [阶段评审](../../README.md)

本目录保留交付包的原始文件名和层级。用 Blender 4.3.2 打开所需的 `.blend`。各场景独立保存，紫禁城主场景含 15 个机位。每个场景旁的 `stills_refined/` 保存对应的 PNG。

## 场景索引

| 模型 | 原始检查图 | 对象 | 网格面 | 一致对数 / 检查对数 |
|---|---:|---:|---:|---:|
| 01 [紫禁城及宫内花园](scene/forbidden_city_with_gardens_refined.blend) | [15 张](scene/stills_refined/) | 234 | 201,792 | — |
| 02 [景山、皇城与北京城](surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing_refined.blend) | [6 张](surroundings/jingshan_huangcheng_beijing/stills_refined/) | 16,803 | 1,379,009 | 8/8 |
| 03 [北海与西苑](gardens/beihai_xiyuan/beihai_xiyuan_refined.blend) | [3 张](gardens/beihai_xiyuan/stills_refined/) | 2,909 | 718,496 | 8/8 |
| 04 [圆明三园](gardens/yuanmingyuan/yuanmingyuan_refined.blend) | [5 张](gardens/yuanmingyuan/stills_refined/) | 7,071 | 1,924,111 | 7/9 |
| 05 [畅春园](gardens/changchunyuan/changchunyuan_refined.blend) | [2 张](gardens/changchunyuan/stills_refined/) | 3,317 | 850,528 | 7/7 |
| 06 [清漪园](gardens/qingyiyuan/qingyiyuan_refined.blend) | [4 张](gardens/qingyiyuan/stills_refined/) | 8,497 | 2,158,019 | 8/8 |
| 07 [静明园与玉泉山](gardens/jingmingyuan_yuquanshan/jingmingyuan_yuquanshan_refined.blend) | [2 张](gardens/jingmingyuan_yuquanshan/stills_refined/) | 4,279 | 929,782 | 8/8 |
| 08 [静宜园与香山](gardens/jingyiyuan_xiangshan/jingyiyuan_xiangshan_refined.blend) | [2 张](gardens/jingyiyuan_xiangshan/stills_refined/) | 5,617 | 1,100,355 | 7/8 |
| 09 [南苑](surroundings/nanyuan/nanyuan_refined.blend) | [4 张](surroundings/nanyuan/stills_refined/) | 12,329 | 2,089,800 | 7/7 |
| 10 [承德避暑山庄](surroundings/chengde_bishushanzhuang/chengde_bishushanzhuang_refined.blend) | [5 张](surroundings/chengde_bishushanzhuang/stills_refined/) | 12,874 | 2,622,430 | 8/8 |

对象数按当前场景统计，包括相机、文字和灯光。面数按网格对象累加多边形，同一网格被多个对象使用时分别计数。

## 导入与复查结果

- 四卷合并后通过 ZIP CRC 校验。10 个场景、48 张 PNG 和 1 份说明共 59 个文件，与压缩包逐字节一致。交付说明写了 49 张图，实有 48 张。所有 PNG 均可解码，尺寸为 1248 × 702，每个场景的图名与相机名一一对应。
- 用 Blender 4.3.2 禁用脚本自动执行，逐一打开了全部场景。未发现外链贴图或链接库缺失。包内未附生成模型的 Python 脚本。检查使用交付静帧，没有重新渲染或改写场景。
- 全部场景使用未打包的字体 `/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc`。检查机上可用。其他电脑如缺字，请下载对应的 Noto Serif CJK Bold 字体文件，在 Blender 的「文件 → 外部数据 → 查找缺失的文件」中选中字体所在目录，再另存副本。
- 场景均使用 EEVEE Next。清漪园保存的输出比例是 65%，输出路径指向原制作机。其余九个为 100%，输出目录为 `/tmp/`。渲染前请在副本中指定可写目录，原生 1080p 需设为 1920 × 1080、100%。

## 重复建筑细节

仅比较各场景中名为 `V4_Arch_*` 的基础网格对象与对应的 `.001`。九个场景共 71 对，其中 68 对的世界变换、顶点坐标、面顶点序列、面起点、材质槽和面材质索引一致。该检查不覆盖修改器、可见性或动画，不能据此直接批量删除。紫禁城主场景没有这类配对。

存在差异的三对为静宜园的 `GreenRidge`，以及圆明三园的 `YellowRidge` 和 `GreenRidge`。原包与解压模型均保留全部对象。

## 重跑检查

在 `3D紫禁城/` 下执行。脚本先校验分卷、ZIP 内容和对应文件，再检查场景、相机名、外部路径和重复对象。若本机缺少字体，会在完成所有场景检查后报出缺失路径。

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python scripts/check_v9.py
```
