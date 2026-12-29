# v10 随附脚本索引

[返回模型目录](../) · [查看 v9 与 v10 同名机位](../../../评审资料/v10对照索引.md)

共 260 个 Python 文件，包含不同阶段的建模、修改、诊断与渲染脚本。原目录和文件名保留，便于追踪导入关系。只查看模型时直接打开对应的 Blender 文件即可。

## 本轮修改涉及的 47 个脚本

| 位置 | 数量 | 常用文件 |
|---|---:|---|
| [宫城建筑与内景](refine/v10/palace/) | 5 | [分阶段处理](refine/v10/palace/apply_v10_palace.py) · [太和殿](refine/v10/palace/stage2_taihedian.py) · [三处内景](refine/v10/palace/stage3_interiors.py) |
| [角楼细化](refine/v10/palace/tower2/) | 29 | [最终角楼建模](refine/v10/palace/tower2/tower2.py) · [角楼检查](refine/v10/palace/tower2/verify.py) |
| [园林与周边](refine/v10/scripts/) | 13 | [批量修改](refine/v10/scripts/apply_all_v10.py) · [桥梁检查](refine/v10/scripts/diag_bridges_v2.py) · [生成检查图](refine/v10/scripts/install_and_render_stills.py) |

## 初始建模和历次修改

| 位置 | 数量 | 主要内容 |
|---|---:|---|
| [scripts](scripts/) | 6 | [初始紫禁城](scripts/build_forbidden_city.py)、[太和殿](scripts/build_taihedian.py)、渲染和音频 |
| [gardens](gardens/) | 8 | [园林共用构件](gardens/garden_kit.py)、各园生成、修补和出图 |
| [surroundings](surroundings/) | 12 | [宫内花园](surroundings/build_inner_gardens.py)、京城、南苑及承德建模和检查 |
| [refine](refine/) 内 v10 以外的文件 | 187 | 早期试验、桥拱、水岸、植被、相机和标签等历次调整 |

## 复用前检查

- 部分文件引用原机目录 `/workspace/Qing_Imperial_Palace/` 或依赖 `refine/v10/before/`、`refine/v10/work/` 下的中间文件。当前交付未包含这些工作目录。
- `apply_v10_palace.py` 等脚本会保存场景，`install_and_render_stills.py` 还会写入模型和检查图。运行前检查输入、输出和字体路径，使用独立副本。
- 本次对全部脚本做了 Python 语法检查，没有执行批量建模或渲染流程。
