# 3D紫禁城

## 第 8.5 批 · 宫城分区总装

[宫城总装](Qing_Imperial_Palace/blender/宫城_结构校核.blend) · [北京城链接场景](Qing_Imperial_Palace/scenes/北京城_对位.blend) · [检查图 144–160 与复建说明](Qing_Imperial_Palace/README.md) · [史料依据](Qing_Imperial_Palace/references/第八批依据.md)

宫城已按集合分为 12 个编辑分区和 1 个共享库。总装入口约 2.38 MiB，含依赖的宫城二进制约 61.47 MiB。修改建筑请从[模块索引](Qing_Imperial_Palace/README.md)找到对应源文件。详见[无损拆分、Git 和园林复用说明](Qing_Imperial_Palace/references/第8.5批工程说明.md)。[圆明三园模板](Qing_Imperial_Palace/layout/yuanmingyuan.json)按需生成，不覆盖原场景。

御花园已重做天一门与两侧便门、堆秀山岩洞和东西磴道、御景亭、古柏花木及花石子路。三批静态图按乾清宫 106–126、养心殿 127–143、御花园 144–160 排列。 山石、登道级数、株位和石子纹样属推演，水法只建可见构件。旧园墙、其他亭阁、全园尺寸和植物精细度仍待校准。

先开宫城总装。保留 Qing_Imperial_Palace/modules/palace/、两份工程相对路径及 models/v10/fonts/。仅制作模型。累计 1190 项复测，参阅[进度](Qing_Imperial_Palace/progress.json)和[第九批制作提示词 · 中和殿内景与三殿侧阶校核](评审结果/下一步制作提示词.md)。

## 原始场景与制作资料

[原始紫禁城模型](models/v10/scene/forbidden_city_with_gardens_refined.blend) · [宫内 15 张检查图](models/v10/scene/stills_refined/) · [全部场景](models/v10/) · [脚本](models/v10/scripts/)

## 《盛世紫禁城》成品评审

1. [原始制作提示词](评审资料/盛世紫禁城_Astra提示词_1080p_24fps_无人版.md) 给出影片目标、12 章分镜、解说稿及验收标准。
2. [成品差距评审提示词](评审资料/成品差距评审提示词.md) 用于核对当前成果，产出逐章差距表和下一步制作任务。

评审以紫禁城主场景和[北京城场景](models/v10/surroundings/jingshan_huangcheng_beijing/)为主。其他园林按分镜实际需要引用。御花园位于紫禁城主场景内。

## 使用模型

原始资产目录为 `models/v10/`，包含 10 个独立场景及 48 张 PNG 检查图。使用 Blender 4.3.2 打开所需的 `.blend`，无需先执行脚本。

- **中文字体**　复制时保留 [fonts/](models/v10/fonts/) 与模型的相对位置。可用[字体检查脚本](scripts/check_v10_fonts.py)核对引用。
- **渲染**　请先在副本中设置本机输出目录。清漪园保存的渲染比例为 65%，如需原生 1920 × 1080，请改为 100%。
- **代码**　建模与渲染脚本有各自的工作目录和输入要求。查看[脚本说明](models/v10/scripts/)后再在副本中使用。
