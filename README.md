# project-location-kit

WorkBuddy Skill — 给一个项目地址，自动产出一个完整的**区位资料包**文件夹。

## 交付内容

1. 宏观 / 微观区位描述与周边交通描述（含数据核查表）
2. 项目所属省份黑白行政区划图（项目区域红色高亮）
3. 项目与周边城市大地图（标注距离）
4. 两张项目周边小地图（灰度卫星底图 + 橙色路网），以及各自的原图底图副本
5. 项目所属位置的国土上位规划分区图与规划分区归属说明

## 安装

把本仓库内容放到 WorkBuddy 用户级技能目录：

```
~/.workbuddy/skills/project-location-kit/
```

（Windows 为 `C:/Users/<用户名>/.workbuddy/skills/project-location-kit/`）

## 结构

```
SKILL.md                       主工作流与交付自检
references/01_data_sources.md  数据核实清单、政府附件直链规律、规划归属口径
references/02_map_rendering.md 地图合规、四类图做法、CDP 截图踩坑
references/03_writing_templates.md 区位与交通文字句式模板
references/04_case_nanping.md  完整范例（南平延平陈坑场地）
scripts/build_province_map.py   省份黑白高亮地图生成器
scripts/cdp_shot.js            通用 CDP 截图
scripts/whiten_bg.py           底图背景白化
scripts/make_delivery.py       交付文件夹生成
assets/*.html                  地图 HTML 模板
```

## 合规说明

所有地图统一使用腾讯地图（GCJ-02、免密钥代理模式），保留审图号；不使用境外底图或第三方无资质底图。模板中的 `__WB_HTTP_PORT__` / `__WB_TMAP_SECRET__` 为 WorkBuddy 运行时占位符，需保持原样。
