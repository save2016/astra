# 3D紫禁城

[紫禁城主模型](models/v10/scene/forbidden_city_with_gardens_refined.blend) · [宫内 15 张检查图](models/v10/scene/stills_refined/) · [全部场景](models/v10/) · [脚本](models/v10/scripts/)

## 《盛世紫禁城》成品评审

1. [原始制作提示词](评审资料/盛世紫禁城_Astra提示词_1080p_24fps_无人版.md) 给出影片目标、12 章分镜、解说稿及验收标准。
2. [成品差距评审提示词](评审资料/成品差距评审提示词.md) 用于核对当前成果，产出逐章差距表和下一步制作任务。

评审以紫禁城主场景和[北京城场景](models/v10/surroundings/jingshan_huangcheng_beijing/)为主。其他园林按分镜实际需要引用。御花园位于紫禁城主场景内。

## 使用模型

当前交付目录为 `models/v10/`，包含 10 个独立场景及 48 张 PNG 检查图。使用 Blender 4.3.2 打开所需的 `.blend`，无需先执行脚本。

- **中文字体**　复制时保留 [fonts/](models/v10/fonts/) 与模型的相对位置。可用[字体检查脚本](scripts/check_v10_fonts.py)核对引用。
- **渲染**　请先在副本中设置本机输出目录。清漪园保存的渲染比例为 65%，如需原生 1920 × 1080，请改为 100%。
- **代码**　建模与渲染脚本有各自的工作目录和输入要求。查看[脚本说明](models/v10/scripts/)后再在副本中使用。
