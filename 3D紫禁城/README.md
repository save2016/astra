# 3D紫禁城

## 第 14 批 · 慈宁宫花园、建福宫花园与乾隆花园

[宫城总装](Qing_Imperial_Palace/blender/宫城_结构校核.blend) · [北京城](Qing_Imperial_Palace/scenes/北京城_对位.blend) · [检查图 236–251 与模块表](Qing_Imperial_Palace/README.md) · [史料依据](Qing_Imperial_Palace/references/第14批依据.md)

三处花园按各自格局重建。慈宁宫花园调为南北向，宝相楼归东、吉云楼归西，补横池、单券桥与临溪亭。建福宫花园分东、西两路，乾隆花园重组为四进。宁寿后区中路另建模块，衔接西园与东路戏院。 三处方亭楼阁同高为临时参数。园界精确定位、园石逐块形态、植物史实与密度、叠山磴道、廊路、局部剪边与窗饰，以及三园室内陈设仍待考证。桥池与流杯渠为静态几何，未模拟水力。三园工作边界须在全城套合时复核。

宫城 24 个编辑分区、共享库与入口合计 98.10 MiB。完整保留 modules/palace、models/v10/fonts 与相对路径。参阅[8.5 工程说明](Qing_Imperial_Palace/references/第8.5批工程说明.md)、[园林模板](Qing_Imperial_Palace/layout/yuanmingyuan.json)、[累计 2511 项模型复测](Qing_Imperial_Palace/progress.json)。[第 15 批提示词 · 宫城外围、城墙与护城河](评审结果/下一步制作提示词.md)。仅模型。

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
