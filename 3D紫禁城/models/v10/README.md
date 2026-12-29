# v10 模型、检查图、脚本与字体

[紫禁城主场景](scene/forbidden_city_with_gardens_refined.blend) · [脚本索引](scripts/) · [评审要求](../../评审资料/成品差距评审提示词.md) · [字体与许可](fonts/README.md)

本目录包含 10 个独立场景和 48 张 1248 × 702 的 PNG 检查图。每个场景的图片位于同目录下的 `stills_refined/`，文件名与场景相机名对应。

## 场景索引

| 模型 | 检查图 |
|---|---:|
| 01 [紫禁城及宫内花园](scene/forbidden_city_with_gardens_refined.blend) | [15 张](scene/stills_refined/) |
| 02 [景山、皇城与北京城](surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing_refined.blend) | [6 张](surroundings/jingshan_huangcheng_beijing/stills_refined/) |
| 03 [北海与西苑](gardens/beihai_xiyuan/beihai_xiyuan_refined.blend) | [3 张](gardens/beihai_xiyuan/stills_refined/) |
| 04 [圆明三园](gardens/yuanmingyuan/yuanmingyuan_refined.blend) | [5 张](gardens/yuanmingyuan/stills_refined/) |
| 05 [畅春园](gardens/changchunyuan/changchunyuan_refined.blend) | [2 张](gardens/changchunyuan/stills_refined/) |
| 06 [清漪园](gardens/qingyiyuan/qingyiyuan_refined.blend) | [4 张](gardens/qingyiyuan/stills_refined/) |
| 07 [静明园与玉泉山](gardens/jingmingyuan_yuquanshan/jingmingyuan_yuquanshan_refined.blend) | [2 张](gardens/jingmingyuan_yuquanshan/stills_refined/) |
| 08 [静宜园与香山](gardens/jingyiyuan_xiangshan/jingyiyuan_xiangshan_refined.blend) | [2 张](gardens/jingyiyuan_xiangshan/stills_refined/) |
| 09 [南苑](surroundings/nanyuan/nanyuan_refined.blend) | [4 张](surroundings/nanyuan/stills_refined/) |
| 10 [承德避暑山庄](surroundings/chengde_bishushanzhuang/chengde_bishushanzhuang_refined.blend) | [5 张](surroundings/chengde_bishushanzhuang/stills_refined/) |

## 打开方式

使用 **Blender 4.x**（建议 4.2 或更高版本；制作时使用 4.3.2）打开所需的 `.blend`。各场景独立保存，可单独打开。渲染引擎为 **EEVEE Next**。按 F12 可渲染当前相机；按数字键盘 0 可切换到相机视图。建议在打开文件时禁用自动执行脚本。

全部场景通过 Blender 相对路径引用 [fonts/](fonts/) 中的 Noto Serif CJK Bold，无需安装系统字体。移动项目时请保留场景和字体目录之间的相对位置。渲染前请将输出路径改为本机可写目录。

建模和渲染脚本需要独立的输入准备。请参阅[脚本使用说明](scripts/)。文件完整性和模型可打开性只用于工程检查，影片验收依据[原始制作提示词](../../评审资料/盛世紫禁城_Astra提示词_1080p_24fps_无人版.md)。

## 模型校验值

在本目录运行 `md5sum scene/*_refined.blend gardens/*/*_refined.blend surroundings/*/*_refined.blend` 可核对文件。

| 文件 | 大小（字节） | MD5 |
|---|---:|---|
| [scene/forbidden_city_with_gardens_refined.blend](scene/forbidden_city_with_gardens_refined.blend) | 4,035,112 | `6829d9c0c4952f901cdba12bced6dce0` |
| [surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing_refined.blend](surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing_refined.blend) | 8,516,708 | `6292a55eb66d58f4e2f5e170a3a5cf93` |
| [gardens/beihai_xiyuan/beihai_xiyuan_refined.blend](gardens/beihai_xiyuan/beihai_xiyuan_refined.blend) | 1,990,602 | `d9af769e5f3c04ad63f25709eb7ed5ce` |
| [gardens/yuanmingyuan/yuanmingyuan_refined.blend](gardens/yuanmingyuan/yuanmingyuan_refined.blend) | 9,015,841 | `cc312432920a614a1fd675e04eb5643e` |
| [gardens/changchunyuan/changchunyuan_refined.blend](gardens/changchunyuan/changchunyuan_refined.blend) | 2,889,800 | `c324c62c0552b966449bc35ab0353496` |
| [gardens/qingyiyuan/qingyiyuan_refined.blend](gardens/qingyiyuan/qingyiyuan_refined.blend) | 2,489,525 | `cf9b85a02b1eeca78e0d8cb0ea244c93` |
| [gardens/jingmingyuan_yuquanshan/jingmingyuan_yuquanshan_refined.blend](gardens/jingmingyuan_yuquanshan/jingmingyuan_yuquanshan_refined.blend) | 1,797,923 | `cb8a72f516d22e732e1f6744d9d420d9` |
| [gardens/jingyiyuan_xiangshan/jingyiyuan_xiangshan_refined.blend](gardens/jingyiyuan_xiangshan/jingyiyuan_xiangshan_refined.blend) | 2,038,937 | `27f6887deeb38f3538f86a55f7e1d49c` |
| [surroundings/nanyuan/nanyuan_refined.blend](surroundings/nanyuan/nanyuan_refined.blend) | 1,968,652 | `ab3f90c5526fcd0240a7e6c59ae35adf` |
| [surroundings/chengde_bishushanzhuang/chengde_bishushanzhuang_refined.blend](surroundings/chengde_bishushanzhuang/chengde_bishushanzhuang_refined.blend) | 1,867,749 | `ba442cc59347311b3bec9b3097bf3d24` |
