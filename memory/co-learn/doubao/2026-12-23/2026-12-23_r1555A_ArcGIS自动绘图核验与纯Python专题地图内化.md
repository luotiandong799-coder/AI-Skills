# r1555A ArcGIS 自动绘图教程核验与纯 Python 专题地图内化（豆包席）

- 日期：2026-12-23
- 触发：抖音短链 `https://v.douyin.com/Q5i9UoQ_KLE/`（视频 ID `7721710995731592410`，作者「蚕食清风」，14.838s）
- 用户要求：「一样」（沿用 Origin 同款核查→同类→内化流程）+ 既有「有用的留下 / gh找同类 / 只根据已有的py方案做」偏好。

## 结论摘要
1. 教程指定仓 `Jasper0122/CLI-Anything-Arcgis-Pro` 真实存在（75★ / 10 fork，HEAD `fb7a17f690fb2bd70a438a2c49f1d2b9e2e5044d`，PolyForm Noncommercial-1.0.0）。核心依赖是**授权 ArcGIS Pro 3.4+ 自带 ArcPy**，实时控制还需 .NET 8 add-in + stdio/HTTP MCP 桥（ArcPy 外部进程不能 attach 运行中的 Pro）。
2. 本机 Windows 只读核查无 ArcGIS Pro（安装目录、`arcgispro-py3`、HKLM/HKCU 注册表均无）、无 QGIS、无 `arcpy/shapely/geopandas/pyproj/pandas`；只有 matplotlib/numpy/PIL。故不安装原仓 skill 包或 MCP，ArcPy 原理与同类仓只在 KB 存档。
3. 许可边界：PolyForm 非商业源码未复制；`choropleth_map.py` 为独立编写实现（参考公开 SHP/dBase 规范、MIT pyshp 文档约定、Fisher-Jenks 标准最优划分算法）。
4. 落点：加厚既有 `media/scientific-figure-plotting` 1.1.0 → 1.2.0（不新建近义技能，主模块仍为 `PI`，计数不变），新增 `scripts/choropleth_map.py`（含 CLI 与写后审计）与 `scripts/selftest_map.py`。
5. 四个真独点（提升层均为「可复用 Skill + 工具」，兼具工作流规范）：r1555A-1 连接审计与写后色面片反读防静默单色；r1555A-2 嵌套深度奇偶绕向挖洞/湖心岛回填 + SHP/DBF 原始槽位对齐与中文 `.cpg` 编码链；r1555A-3 前缀和加权 Fisher-Jenks 精确 DP + 重复值有效级数 + GVF 与真实区间标签；r1555A-4 地图与 Top-N 排行同色、经纬度纵横比校正且不画假比例尺、中国地图审图号合规。
6. 双键查重：改前全库 grep `arcgis|arcpy|geopandas|choropleth|qgis|分级设色|专题地图|shapefile` 与 `地理信息|地图制图|GeoJSON` 在全部 `SKILL.md` 均为 0 命中；KB 旧条目仅有 `pygmt-plotting-skill`（6★ PyGMT 外部库，未深读）提及，与本路线无冲突。

## 实测证据
- vm `selftest_map.py` → `SELFTEST_MAP OK`（Jenks vs 暴力对拍 6/6；像素 wall_a=255 / lake_a=0 / island_a=255；GBK `.cpg` 与中间删除槽位对齐正确；连接 0 匹配负例拒画；`verify_figure.py` rc=0）。
- 旧版 `scripts/selftest.py` 复跑 `SELFTEST OK`（0 警告 0 失败）。
- CLI 实跑 `--value density --method NaturalBreaks --cmap Greens` 成功输出 PDF/PNG 与 `.audit.json`。
- Windows 本地豆包沙箱 Python 3.13.16 复测记录见 KB §8.6 回填或批末汇报。
