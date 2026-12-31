# 圆明三园（圆明园·长春园·绮春园）第 Y 批实时进度日志

## 当前状态 / 下一步
- **当前批次**：第 Y8 批（专项纠偏与诚实验收批）—— **已完成自测与大黄审计脚本复扫，准备合入 `main` 并提交大黄独立复核**
- **最终自测与大黄脚本复扫结果（`圆明三园_结构校核.blend`）**：
  - `check_ymy_terrain.py`（恢复全部 17 项）：**15/17 PASS，2 项诚实 FAIL / 已知缺口**（总占地 354.09 ha PASS；总水面 96.42 ha vs 140 ha 保留 FAIL；后湖九洲 4/9 vs 9/9 保留 FAIL；堆山 15≥14 PASS；外园墙 0/848 入水、0/848 越界 PASS；样 1203 号 4 大区 10 GCP + 6 CHK RMS 28.00/28.02 m PASS；零假椭圆、零 `make_canal_poly` PASS）。
  - `check_ymy_buildings.py`（恢复全部 38 项）：**38/38 PASS**（26/26 OSM 对位、7/7 历史平面尺寸含九洲清晏 234×108 m、210 独立对象≥120、0 悬空、远瀛观可见、16/16 石桥两端落岸跨水）。
  - `check_ymy_clash.py`（227 对象，含 `YMY_Stone_Embankment` 与 `YMY_Outer_Wall`）：**obj_clashes = 0, internal_all = 0 (deep>8cm = 0), water_verts = 0, water_edges = 0, out_of_park = 0**。
  - `check_ymy_dahuang_gate.py`（大黄 Y7 脚本原样复扫）：**internal_clash_total_pairs = 0, internal_clash_deep_gt8cm = 0, inter_clashes = 0, out_of_park_all_incl_outer_wall = 0, scenes_40 = 40/40**（部件级重复率 83.45%，如实报告）。
  - **静帧与依据**：已渲染并目视核验 `Y021–Y026`（含 `Y022_样1203号配准水系叠合对比图.png`）；依据文档已写入 `references/圆明园_Y8依据.md`。
- **下一步**：
  1. 拉取合并 `origin/main`，以 `--no-ff` 将 `yuanmingyuan-wip` 合入 `main` 并推送，确认 `HEAD == origin/main`。
  2. 请大黄基于最新 `main` 开展 Y8 独立复核（本批数字在复核完成前均以自测口径呈现）。

---

## 历史批次记录
- **Y0–Y5（`1412218`）**：OSM 实测配准、5 模块重建。
- **Y6（`1faad0f`，大黄复核 `c78e803` 多项未通过）**：暴露 `dry_pads` 挖水、28 块手填椭圆、后湖 8 景连陆、91% 模板重复、远瀛观隐藏等问题。
- **Y7（`540a100`，大黄复核 `50e4a18` 多项未通过）**：暴露合并网格掩盖 3,248 对内部重叠与 87.34% 部件重复、13 块虚构米制辐射河道误标、西北湖泊错位、删减检查项等问题。
- **Y8（本批）**：全面落实 R1–R5 纠偏（一栋一对象、内部重叠清零 3248→0、4 大区配准、删除假河道、恢复全部 55 项检查并诚实保留 2 项历史缺口 FAIL）。
