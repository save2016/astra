# 场景制作与检查脚本

[模型与检查图](../) · [项目首页](../../../)

## 查看与核验

打开成品直接使用 `.blend`。以下检查脚本从当前场景读取数据，建议在独立的临时工作目录中运行。

| 检查项 | 脚本 | 输入与输出 |
|---|---|---|
| 字体、中文文字几何 | [check_v10_fonts.py](../../../scripts/check_v10_fonts.py) | 全部场景，打印检查结果 |
| 紫禁城 | [inspect_scene.py](refine/v10/palace/inspect_scene.py) · [角楼检查](refine/v10/palace/tower2/verify.py) | 需先打开紫禁城主模型 |
| 园林及周边 | [inspect_all.py](refine/v10/scripts/inspect_all.py) | 自动定位 9 个场景，在工作目录输出 inspect_report.json |
| 桥梁 | [diag_bridges_v2.py](refine/v10/scripts/diag_bridges_v2.py) | 自动定位园林及周边模型，打印几何检查结果 |
| 辅助视图 | [render_verify.py](refine/v10/scripts/render_verify.py) | 渲染指定机位、俯视及侧视图，输出到工作目录的 refine/v10/renders/ |

## 制作源码

| 范围 | 代码 |
|---|---|
| 紫禁城与影片 | [建模、灯光、出图、语音](scripts/) |
| 园林与周边 | [园林共用构件与场景生成](gardens/) · [京城、宫内花园、南苑和承德](surroundings/) |
| 宫城细化 | [分阶段处理](refine/v10/palace/apply_v10_palace.py) · [太和殿](refine/v10/palace/stage2_taihedian.py) · [三处内景](refine/v10/palace/stage3_interiors.py) · [角楼](refine/v10/palace/tower2/tower2.py) |
| 园林细化 | [批量处理](refine/v10/scripts/apply_all_v10.py) · [细化与检查](refine/v10/scripts/polish_and_verify.py) · [安装与出图](refine/v10/scripts/install_and_render_stills.py) |

制作脚本中有原制作机路径，部分步骤需要另备中间输入，如 `refine/v10/before/` 和 `refine/v10/work/`。运行前核对输入、输出和依赖。安装与建模脚本可能覆盖场景和图片，请仅在工作副本中使用。语音生成代码不代表已交付录音。
