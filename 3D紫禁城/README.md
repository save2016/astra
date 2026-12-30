# 3D紫禁城

## 第 17 批 · 皇城中轴与周边衔接深化

[宫城总装](Qing_Imperial_Palace/blender/宫城_结构校核.blend) · [北京城](Qing_Imperial_Palace/scenes/北京城_对位.blend) · [检查图 277–286 与模块表](Qing_Imperial_Palace/README.md) · [史料依据](Qing_Imperial_Palace/references/第17批依据.md)

保持宫城 26 分区零改动，在 `北京城_对位.blend` 中深化皇城南北中轴衔接（新增 `C1_皇城中轴衔接`）：补建午门—端门广场石板铺装（Z=-0.020 m 无共面闪烁）、东西朝房南北四段庑廊（X=±96 m，中段留 16 m 过道口）与阙左门/阙右门（X=±72 m, Y=-592 m），并补建神武门北广场、东西下马碑座与 44.5 m 神武门—景山衔接御路，彻底闭合宫城南北出口与皇城中轴的断口。

宫城 26 个编辑分区、共享库与入口完整保留 modules/palace、models/v10/fonts 与相对路径。参阅[8.5 工程说明](Qing_Imperial_Palace/references/第8.5批工程说明.md)、[园林模板](Qing_Imperial_Palace/layout/yuanmingyuan.json)、[累计 2797 项模型复测](Qing_Imperial_Palace/progress.json)。[第 18 批提示词 · 总装终验与全库交付校核](评审结果/下一步制作提示词.md)。仅模型。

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
