# 3D紫禁城

## 第 23 批 · 乾清宫、养心殿与御花园室内外重点细部核校

[宫城总装](Qing_Imperial_Palace/blender/宫城_结构校核.blend) · [北京城](Qing_Imperial_Palace/scenes/北京城_对位.blend) · [检查图 329–336 与模块表](Qing_Imperial_Palace/README.md) · [史料依据](Qing_Imperial_Palace/references/第23批依据.md)

完成乾清宫月台日晷/嘉量/铜龟铜鹤礼器（306 面）与东西暖阁仙楼栏板斗栱（420 面），养心殿“中正仁和”匾框、后槅冠饰、西暖阁花罩与抱厦垂莲柱（268 面），以及御花园天一门鎏金铜獬豸/钦安殿栏板（132 面）、堆秀山御景亭宝顶与石灯（102 面）、千秋/万春亭庭院铜鼎炉与石灯幢（276 面），产出检查图 329–336。

宫城 26 个编辑分区、共享库与入口完整保留 modules/palace、models/v10/fonts 与相对路径。参阅[8.5 工程说明](Qing_Imperial_Palace/references/第8.5批工程说明.md)、[园林模板](Qing_Imperial_Palace/layout/yuanmingyuan.json)、[累计 3014 项模型复测](Qing_Imperial_Palace/progress.json)。[第 24 批提示词 · 太和殿内檐梁架、文华殿区与宁寿宫畅音阁戏台细部核校](评审结果/下一步制作提示词.md)。仅模型。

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
