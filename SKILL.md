---
name: project-location-kit
description: "This skill should be used when a user supplies a project/site address and asks for a folder of location analysis deliverables: macro and micro location descriptions with surrounding traffic, a black-and-white province map with the project area in red, a wide city-distance map, two site road-network maps, and the applicable statutory planning/zoning maps. Also applies to requests for any single one of these items. 触发词：项目地址、场地地址、区位描述、对外交通、城市交通、黑白地图、省份地图、路网图、距离地图、国土空间总体规划、分区规划、控规、成片开发、区位资料包、给我一个文件夹。"
agent_created: true
---

# 项目区位资料包（Project Location Kit）

## Overview

把一个项目地址转化为一个可直接交付的**文件夹**，内含 5 类成果：①宏观/微观区位与周边交通文字描述；②项目所属省份黑白地图（项目区域红色高亮）；③项目及周边城市大地图（含距离）；④两张场地周边小地图（标路网）；⑤国土上位规划分区图与归属结论。所有数值必须核实、所有地图必须符合地图合规要求。

## 触发与范围

- 用户给出"项目地址 / 场地地址"并要求区位分析、交通描述、区位图、规划分区，或明确说"返给我一个文件夹 / 资料包"时，执行完整工作流。
- 用户只要其中某一类（如"给我截一张带距离的地图"）时，只执行对应步骤，不必强制造完整文件夹。
- 用户给出参考图并要求"类似这种风格"时，按 `references/02_map_rendering.md` 的样式速查对齐风格。

## 底图副本规则（所有图必做）

每张带叠加层的产出图，必须额外附一份**同视野、不含任何叠加标注的原图底图**，命名为 `<图名>_base.png` 与 `<图名>_base.html`。

- 用 `assets/base_map_template.html` 生成：与主图**完全相同的 center、zoom、灰度/滤镜参数与底图类型**，只保留 `#map` 容器与合规代理配置，删除 SVG/DOM 浮层、标题栏、图例、连线、标记、色块与文字标注。
- 底图自带的 POI 文字、腾讯地图水印、比例尺、指南针/缩放控件属于底图内容，**保留**，以保证与主图底图逐像素对齐、可叠合使用。
- 省份黑白图使用 `features: []` 的无要素矢量底图，其底图本身无内容，可豁免；一旦改为有要素底图，则同样必须出 `_base` 副本。
- 出图顺序：先出主图并确认效果，再用相同参数出 base 副本；截图尺寸与等待时间保持一致。

## 工作流

### Step 0 · 准备

1. 加载 `geo-map-compliance-guard` skill（生成任何地图前必做）。
2. 用 `scripts/make_delivery.py --name "<项目简称>" --address "<完整地址>" --out <工作目录>` 创建固定文件夹结构与 `00_说明与数据核查.md` 骨架。
3. 后续所有文件写入该文件夹，不在工作目录散落临时文件；验证用临时文件用完即删。

### Step 1 · 地址解析与数据核实

按 `references/01_data_sources.md` 第 1～3 节执行：精确短语检索地址 → 拿到行政区划、坐标、规划分区线索、园区/建成区口径 → 核实宏观区位、高速/国道/铁路/港区/机场、城市间里程、路网骨架。deep 模式做综合检索，lite 模式补精确短语。

产出：一组带来源的数值清单，填入 `00_说明与数据核查.md` 的核查表。

### Step 2 · 文字描述（第 1 项）

按 `references/03_writing_templates.md` 写作，写入 `01_区位与交通描述.md`：

1. 宏观区位：六段式（定位—区位—线路—网络—距离—节点结论）。
2. 微观区位：行政隶属、坐标与地标、四至相邻、规划分区、园区/建成区口径。
3. 对外交通 / 城市交通两段式。
4. 数据核查表（逐项对应来源） + 口径提醒。

验收：每个数字可追溯，估算注明方法；距离数字与第 3 项地图一致。

### Step 3 · 省份黑白地图（第 2 项）

按 `references/02_map_rendering.md` 第 3-A 节：

1. `python scripts/build_province_map.py --adcode <省级adcode> --highlight <项目所在市> --out "<包>/02_省份区位图.html" --labels labels.json`；必要时改用市级 adcode 精确到区县。查看脚本打印的"官方 center 与几何 bbox 中心偏差表"调整标注点。
2. `present_files` 打开 HTML 并取运行时预览 URL。
3. 启动无头 Chrome，用 `scripts/cdp_shot.js` 截图到 `02_省份区位图.png`（1000×900）。
4. `python scripts/whiten_bg.py "<包>/02_省份区位图.png"` 白化背景，用 `ViewImage` 检查。

验收：灰块 + 白界 + 黑字、项目区域红色、9 个（或全部）行政单元标注齐全、审图号保留。

### Step 4 · 城市距离大地图（第 3 项）

按第 3-B 节：复制 `assets/city_distance_map_template.html`，替换全部占位符（含 `__CITIES_JS__` 的 `pos`/`mid`/`dist`/`dy`），写为 `03_城市距离区位图.html` → `present_files` → CDP 截图为 `.png`（1400×900）→ `ViewImage` 检查遮挡后微调重截。

验收：核心节点 + 周边城市 + 距离标签 + 底部结论句 + "连线为区位示意，距离为公路里程约数"注记。
5. 用 `assets/base_map_template.html` 按相同 `__ZOOM__` / `__CENTER__` 生成 `03_城市距离区位图_base.html`（`__BASE_MAP__` 用 `{ type: 'vector' }`，`__FILTER__` 用 `none`），截图为 `03_城市距离区位图_base.png`。

### Step 5 · 两张场地路网小地图（第 4 项）

按第 3-C 节，用 `assets/site_road_map_template.html` 生成两份到 `04_场地周边路网图/`：

- `04a_局部场地路网图.png/.html`（zoom ≈ 17）、`04b_大范围场地路网图.png/.html`（zoom ≈ 15），**center 相同**。
- 先截纯灰度卫星底图并放大裁剪辨认道路走向，再沿可见道路描绘 SVG 路网；互通匝道用平滑折线，园区网格按真实街巷方向。
- 图内保留"底图：腾讯地图卫星影像（灰度）· 路网为示意叠加"。
- 再用 `assets/base_map_template.html` 按**各自的** zoom 与相同 center 生成两份纯底图：`04a_局部场地路网图_base.png/.html`（zoom 17）、`04b_大范围场地路网图_base.png/.html`（zoom 15）。`__BASE_MAP__` 用 `{ type: 'satellite' }`，`__FILTER__` 用 `grayscale(1) contrast(1.08) brightness(1.02)`，与主图逐像素对齐。

验收：SITE 命中场地、橙/紫线贴合底图可见道路、两张图 SITE 位置几何对应；每份主图都有对应 `_base` 副本。

### Step 6 · 国土上位规划分区图（第 5 项）

按 `references/01_data_sources.md` 第 4 节：检索省市自然资源局/政府公示 → 提取附件直链 → 下载验证 PDF/JPG 内含图纸 → 保存图纸到 `05_国土上位规划分区图/`，并写 `05_规划分区归属说明.md`（多口径分列的归属结论 + 全部政府文件与图纸链接 + 口径提醒 + 如需正式图集的申请渠道）。

验收：至少一张可打开的分区/控规级图纸；结论按"行政区划 / 总规分区 / 成片开发方案 / 详规单元 / 环评口径"分列；链接实际访问验证过。

### Step 7 · 汇总交付

1. 更新 `00_说明与数据核查.md`：填入坐标、行政区、规划分区、核查表、清单状态。
2. 清理临时文件，确认文件夹内结构与下方一致。
3. 用 `present_files` 交付关键文件（PNG 在前、HTML 与说明文件在后），并在回复中逐项说明 5 类成果、关键数据口径与未决事项。

## 交付文件夹结构

```
<项目简称>_区位资料包/
├── 00_说明与数据核查.md
├── 01_区位与交通描述.md
├── 02_省份区位图.png / .html
├── 03_城市距离区位图.png / .html
├── 03_城市距离区位图_base.png / .html
├── 04_场地周边路网图/
│   ├── 04a_局部场地路网图.png / .html
│   ├── 04a_局部场地路网图_base.png / .html
│   ├── 04b_大范围场地路网图.png / .html
│   └── 04b_大范围场地路网图_base.png / .html
└── 05_国土上位规划分区图/
    ├── 05_规划分区归属说明.md
    └── (下载的规划图纸文件)
```

## 交付前自检

- 5 类成果齐全；每项地图同时有成品 PNG 与可交互 HTML（第 5 项以官方图纸文件为准）。
- 每张带叠加层的图都有 `<图名>_base.png/.html` 副本，且 center / zoom / 滤镜 / 底图类型与主图一致，可叠合。
- 所有数字有来源；估算值注明方法；多口径差异已列出。
- 底图均为腾讯地图、GCJ-02、免密钥代理，保留审图号；`__WB_HTTP_PORT__` / `__WB_TMAP_SECRET__` 未被硬编码替换；未使用 `mapStyleId` 或境外底图。
- 图内注记齐全："连线为区位示意，距离为公路里程约数"、"路网为示意叠加"、"行政区划示意"。
- 规划分区结论不与行政区名混淆；未把市域格局图当作分区规划图交付。
- 临时文件已清理；后台无头 Chrome 已停止。

## 资源索引

| 资源 | 用途 |
|---|---|
| `references/01_data_sources.md` | 数据核实清单、政府网站附件直链规律、图纸验证、规划归属多口径 |
| `references/02_map_rendering.md` | 地图合规红线、四类图做法、样式速查、CDP 截图与踩坑 |
| `references/03_writing_templates.md` | 宏观区位六段式、微观区位、对外/城市交通两段式、核查表格式 |
| `references/04_case_nanping.md` | 完整范例（南平延平陈坑场地）：核实深度、数据、链接、产出形态 |
| `scripts/build_province_map.py` | 参数化生成省份/市域黑白高亮地图 HTML（自动算视野、诊断标注偏差） |
| `scripts/cdp_shot.js` | 通用 CDP 截图（Node 22 内置 WebSocket，真实等待） |
| `scripts/whiten_bg.py` | 把矢量底图暖白背景白化为纯白 |
| `scripts/make_delivery.py` | 创建交付文件夹结构与说明索引骨架 |
| `assets/city_distance_map_template.html` | 城市距离大地图模板（占位符替换） |
| `assets/site_road_map_template.html` | 场地路网图模板（局部/大范围共用） |
| `assets/base_map_template.html` | 原图底图副本模板（与主图同视野，无叠加层） |
