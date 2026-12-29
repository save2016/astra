# 3D紫禁城

## 整体模型 · 第六批 · 乾清宫内景与门窗陈设

[宫城母版](Qing_Imperial_Palace/blender/宫城_结构校核.blend) · [北京城链接场景](Qing_Imperial_Palace/scenes/北京城_对位.blend) · [检查图 106–126 与复建说明](Qing_Imperial_Palace/README.md) · [史料依据](Qing_Imperial_Palace/references/第六批依据.md)

乾清宫按召见、受贺用途重建，保留重檐庑殿外形，改造前后槅扇、58 柱与平顶、明间御座、五扇座屏、暖阁隔断、灯帘和后穿堂。图 106–126 在当前工程静态出图。 乾清宫现殿为 1798 年重建。减柱、暖阁、仙楼、屏扇数和器物摆位均须以火灾前资料再核。匾文有据，字形未摹原笔。

先开宫城母版，保留两工程相对路径和 models/v10/fonts/。仅制作模型。累计 891 项复测，参阅[进度](Qing_Imperial_Palace/progress.json)和[第七批制作提示词 · 养心殿理政与起居空间](评审结果/下一步制作提示词.md)。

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
