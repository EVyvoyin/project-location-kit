#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""创建项目区位资料包的固定文件夹结构与说明索引骨架。

用法：
  python make_delivery.py --name "南平延平陈坑场地" \
      --address "南平市延平区炉下镇下岚村陈坑自然村1号" --out .
产出： ./南平延平陈坑场地_区位资料包/  （含 00_说明与数据核查.md 与固定子目录）
"""
import argparse
import io
import os

INDEX = u'''# {name} · 区位资料包

- **项目地址**：{address}
- **场地坐标（GCJ-02）**：待核实（纬度, 经度）
- **行政区划归属**：待核实（省 / 市 / 区县 / 乡镇 / 村）
- **规划分区归属**：待核实（国土空间总体规划分区、控规单元 / 组团 / 片区）
- **生成日期**：{date}

## 交付清单

| 序号 | 文件 / 目录 | 内容 | 状态 |
|---|---|---|---|
| 1 | `01_区位与交通描述.md` | 宏观区位、微观区位、对外交通、城市交通 + 数据核查表 | 待生成 |
| 2 | `02_省份区位图.png` / `.html` | 项目所属省份黑白行政区划图，项目所在市/区县红色高亮 | 待生成 |
| 3 | `03_城市距离区位图.png` / `.html` + `03_城市距离区位图_base.png` / `.html` | 项目所在区县与周边城市大地图，标注公路距离与节点结论；`_base` 为同视野无叠加标注的矢量底图 | 待生成 |
| 4 | `04_场地周边路网图/04a_局部场地路网图.png(.html)`、`04b_大范围场地路网图.png(.html)` 及各自 `_base` 版 | 灰度卫星底图 + 橙色路网 + 紫色高速 + 红色 SITE；`_base` 为同视野无路网标注的纯灰度底图 | 待生成 |
| 5 | `05_国土上位规划分区图/05_规划分区归属说明.md` + 图纸文件 | 上位规划分区归属结论、政府文件与图纸直链、下载图纸 | 待生成 |

## 数据核查表（每项数据必须写明来源与口径）

| 文中/图中要素 | 数值 | 来源 | 口径差异 |
|---|---|---|---|
| （示例）距高速出入口 | 约 4Km / 车程约 8mins | 市水利局水保批复 / 一级公路 60Km/h 估算 | 官方另有 4.5Km 口径 |
|  |  |  |  |

## 统一约定

- 底图统一使用**腾讯地图**（GCJ-02，免密钥代理模式），保留左下角审图号；不得使用境外底图或未获资质第三方底图。
- 距离为**公路/驾车里程约数**，图上连线为直线区位示意，须加注记避免误读。
- 路网叠加层为**沿底图可见道路描绘的示意**，非官方矢量路网数据，须在图内注明"路网为示意叠加"。
- 每张带叠加层的图必须附一份 `<图名>_base.png` / `.html` 副本：同 center、zoom、滤镜、底图类型，无任何叠加标注；底图自带 POI 文字、水印、比例尺、控件保留以便叠合。
- 规划分区结论按"行政区划 / 总规分区 / 详规单元 / 成片开发方案"多口径分列，避免把行政区名当作规划分区名。
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--name', required=True)
    ap.add_argument('--address', required=True)
    ap.add_argument('--out', default='.')
    ap.add_argument('--date', default='')
    a = ap.parse_args()
    import datetime
    date = a.date or datetime.date.today().isoformat()

    root = os.path.join(a.out, a.name + u'_区位资料包')
    subs = [u'04_场地周边路网图', u'05_国土上位规划分区图']
    for s in subs:
        os.makedirs(os.path.join(root, s), exist_ok=True)
    idx = os.path.join(root, u'00_说明与数据核查.md')
    io.open(idx, 'w', encoding='utf-8').write(INDEX.format(name=a.name, address=a.address, date=date))
    print('created:', os.path.abspath(root))
    for dirpath, dirnames, filenames in os.walk(root):
        rel = os.path.relpath(dirpath, root)
        print('  ' + (rel if rel != '.' else '.') + '/')
        for f in filenames:
            print('    ' + f)


if __name__ == '__main__':
    main()
