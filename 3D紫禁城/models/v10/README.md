# v10 模型、检查图、脚本与字体

[紫禁城主场景](scene/forbidden_city_with_gardens_refined.blend) · [脚本索引](scripts/) · [逐机位对照](../../评审资料/v10对照索引.md) · [v9 模型](../v9/) · [字体与许可](fonts/README.md)

本目录保留与 v9 相同的场景层级，包含 10 个独立的 Blender 场景和 48 张检查图。

## 目录内容

- `scene/`：紫禁城及宫内花园主场景。
- `gardens/`：六个园林场景，分别为圆明三园、清漪园、北海与西苑、畅春园、静明园与玉泉山、静宜园与香山。
- `surroundings/`：景山、皇城与北京城，承德避暑山庄，以及南苑。
- 每个场景目录下的 `stills_refined/`：该场景的 PNG 检查图。
- `scripts/`：260 个 Python 脚本，保留原项目的相对路径。`scripts/scripts/` 是初始建模和渲染脚本，`scripts/refine/` 是历次优化脚本，`scripts/gardens/` 和 `scripts/surroundings/` 是园林及周边场景的初始建模与检查脚本。v10 的脚本位于 `scripts/refine/v10/`，最终角楼脚本为 `scripts/refine/v10/palace/tower2/tower2.py`。
- `fonts/`：Noto Serif CJK Bold 字体及其 SIL OFL 1.1 许可证。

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

随附脚本包含初始生成、历次修改和检查脚本，并非一个可一键运行的流程。部分脚本保存了原制作机的绝对路径，或依赖未上传的中间文件。重新运行前，请先核对项目路径和输入输出目录，并在模型副本上操作。

## 归档核验

- Blender 4.3.2 禁用自动执行后，10 个场景均能打开。模型大小与下表的 MD5 值均吻合。48 张 PNG 可正常解码，均为 1248 × 702，且图名和对应场景中的相机名一致。
- 沿用 v9 对 `V4_Arch_*` 和对应 `.001` 的配对检查，原先 68 对一致项未再出现。静宜园保留 1 对、圆明园保留 2 对有差异的构件。
- 北京城中有 87 条指向旧版宫城的导入来源记录。相关数据已保存在本地场景中，未发现外链库或缺失数据块。随附字体与检查机系统字体的 MD5 一致。
- 以下修改记录由制作方提供。归档核验未重跑制作脚本或重新渲染画面。

## v10 修改内容

### 紫禁城

- **角楼**：四座角楼按十字平面重建，整体宽而低，只有一层墙身，带三重檐和多层向外的山花、十字屋脊及鎏金宝顶。每座 4,384 个面，由 10 个按材质划分的网格组成，四座角楼共用这些网格。
- **太和殿近景**：补充斗拱、彩画、格扇门窗、汉白玉栏板，以及带御路的台阶。
- **三处内景**：太和殿突出藻井、盘龙金柱、宝座及两侧的象与鹤；乾清宫以深色隔扇表现纵深；养心殿布置书案、奏折和两侧暖阁。

### 宫外园林与周边

- **桥梁与栈道**：北海、畅春园、圆明园、北京西苑、南苑和承德中，桥端或栈道端悬在水上的位置已接至岸边或岛上。北海五龙亭附近通向水面的断头栈道也已重建。
- **水中植物**：300 余棵落在水中的树木及其他植物已移至岸上或移除。修复记录中移动了 302 株、移除 40 株，最终复查未发现剩余植物落在水中。
- **重复构件**：移除宫外场景中完全相同且重叠的 `V4_ArchDetail` 重复对象，共移除 68 个。存在差异的对象均予以保留，例如圆明园和静宜园中的部分屋脊。
- **北京城宫城**：与最新紫禁城模型同步，包括宫内花园和树木。
- **南苑红门**：东红门和西红门分别移至东墙和西墙，封堵南墙上的两处旧缺口，保留南红门和北红门。
- **清漪园**：前山花丛由 924 株移除 308 株，减少约三分之一，之后又移除了少量花丛；中轴登山通道保持畅通。
- **标签与相机**：移动了部分落在水面或建筑上的地名标签，修正了仍使用旧近裁剪设置的相机 `clip_start`。

## 模型校验值

下表对应字体路径修正后的模型。原始交付校验值可在 Git 提交 `fe0dc38` 中查看。模型解压后仅字体路径字段变化。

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
