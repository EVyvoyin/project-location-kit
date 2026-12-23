#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""生成"省份/市域行政区划黑白地图 + 项目区域红色高亮"的 HTML。

数据源：DataV GeoAtlas 行政区划边界（GCJ-02），按 adcode 取 `_full.json`：
  - 省级 adcode（如 350000）→ 下辖地级市边界
  - 地级市 adcode（如 350700）→ 下辖区/县/县级市边界（可精确到项目所在区县）
渲染：腾讯地图 GL JS 免密钥代理模式 + TMap.MultiPolygon / TMap.MultiLabel。
`__WB_HTTP_PORT__` / `__WB_TMAP_SECRET__` 是 WorkBuddy 运行时占位符，必须原样保留。

用法：
  python build_province_map.py --adcode 350000 --highlight 南平 --out 02_省份区位图.html
  python build_province_map.py --adcode 350700 --highlight 延平区 --out 02_市域区位图.html \
      --labels labels.json --zoom 9 --center 26.8,118.2

labels.json 格式（覆盖官方 center，键为不带"市/区/县"后缀的简称；值为 [经度,纬度]，与官方 center 同序）：
  {"南平": [118.18, 27.00], "宁德": [119.50, 26.85]}
"""
import argparse
import io
import json
import math
import os
import sys
import urllib.request

DATAV = 'https://geo.datav.aliyun.com/areas_v3/bound/{adcode}_full.json'


def short(name):
    for suf in ('市辖区', '县级市', '自治县', '行政区', '市', '区', '县'):
        if name.endswith(suf) and len(name) > len(suf):
            return name[:-len(suf)]
    return name


def collect_points(geom, xs, ys):
    c = geom['coordinates']
    def walk(o):
        if isinstance(o, list) and o and isinstance(o[0], (int, float)):
            xs.append(o[0]); ys.append(o[1])
        elif isinstance(o, list):
            for i in o: walk(i)
    walk(c)


def merc_y(lat):
    r = math.radians(lat)
    return math.log(math.tan(math.pi / 4 + r / 2))


def auto_view(features, W, H, fill=0.82):
    xs, ys = [], []
    for f in features:
        collect_points(f['geometry'], xs, ys)
    my = [merc_y(y) for y in ys]
    dx, dm = max(xs) - min(xs), max(my) - min(my)
    zoom_w = math.log2(fill * W * 360.0 / (256.0 * dx))
    zoom_h = math.log2(fill * H * 2 * math.pi / (256.0 * dm))
    zoom = min(zoom_w, zoom_h)
    lng = (min(xs) + max(xs)) / 2.0
    lat = math.degrees(2 * math.atan(math.exp((min(my) + max(my)) / 2.0)) - math.pi / 2)
    return round(zoom, 3), round(lat, 5), round(lng, 5)


def bbox_center(geom):
    xs, ys = [], []
    collect_points(geom, xs, ys)
    return (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0


TEMPLATE = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>__TITLE__</title>
<style>
  html, body { margin:0; padding:0; height:100%; overflow:hidden; background:#ffffff; font-family:"Microsoft YaHei","PingFang SC",sans-serif; }
  #map { position:absolute; inset:0; width:100%; height:100vh; background:#ffffff; }
  .src { position:absolute; right:14px; bottom:10px; z-index:8; font-size:10px; color:#bdbdbd; letter-spacing:.5px; }
</style>
<script type="text/javascript">
  window._TMapSecurityConfig = {
    serviceHost: 'http://127.0.0.1:__WB_HTTP_PORT__/_TMapService/_wbt/__WB_TMAP_SECRET__',
  };
</script>
<script src="https://map.qq.com/api/gljs?v=1.exp"></script>
</head>
<body>
<div id="map"></div>
<div class="src">__CAPTION__</div>
<script>
__DATA__
var LABELS = __LABELS__;
var map = new TMap.Map('map', {
  zoom: __ZOOM__,
  center: new TMap.LatLng(__CENTER__),
  baseMap: { type: 'vector', features: [] },
  showControl: false
});

var geoms = [], labels = [];
CITIES.forEach(function (c) {
  var sid = c.name === '__HIGHLIGHT__' ? 'hl' : 'gray';
  c.polys.forEach(function (rings, j) {
    var paths = rings.map(function (ring) {
      return ring.map(function (pt) { return new TMap.LatLng(pt[1], pt[0]); });
    });
    geoms.push({ id: c.name + '-' + j, styleId: sid, paths: paths.length === 1 ? paths[0] : paths });
  });
  var q = LABELS[c.name] || c.center;
  labels.push({ id: 'L-' + c.name, styleId: 'lbl', position: new TMap.LatLng(q[1], q[0]), content: c.name });
});

new TMap.MultiPolygon({
  map: map,
  styles: {
    gray: new TMap.PolygonStyle({ color: 'rgba(158,158,158,1)', showBorder: true, borderColor: '#ffffff', borderWidth: 1.6 }),
    hl:   new TMap.PolygonStyle({ color: 'rgba(__HL_RGB__,1)', showBorder: true, borderColor: '#ffffff', borderWidth: 2 })
  },
  geometries: geoms
});

new TMap.MultiLabel({
  map: map,
  styles: { lbl: new TMap.LabelStyle({ color: '#1b1b1b', size: __LABEL_SIZE__, offset: { x: 0, y: 0 }, angle: 0 }) },
  geometries: labels
});
</script>
</body>
</html>
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--adcode', required=True, help='省级或地级市 adcode')
    ap.add_argument('--highlight', required=True, help='红色高亮区域的简称，如 南平 / 延平')
    ap.add_argument('--out', required=True, help='输出 HTML 路径')
    ap.add_argument('--labels', help='标注点覆盖 JSON 文件: {"南平":[lat,lng], ...}')
    ap.add_argument('--zoom', type=float, help='覆盖自动计算的 zoom')
    ap.add_argument('--center', help='覆盖自动计算的中心点 "lat,lng"')
    ap.add_argument('--width', type=int, default=1000)
    ap.add_argument('--height', type=int, default=900)
    ap.add_argument('--label-size', type=int, default=22)
    ap.add_argument('--hl-rgb', default='207,81,66', help='高亮色 RGB，默认砖红')
    ap.add_argument('--title', default='行政区划示意图 · 项目区域')
    ap.add_argument('--caption', default='底图：腾讯地图 · 行政区划示意')
    ap.add_argument('--cache', help='本地 GeoJSON 缓存路径（跳过下载）')
    a = ap.parse_args()

    if a.cache and os.path.exists(a.cache):
        raw = io.open(a.cache, encoding='utf-8').read()
    else:
        url = DATAV.format(adcode=a.adcode)
        print('fetch', url)
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        raw = urllib.request.urlopen(req, timeout=60).read().decode('utf-8')
        if a.cache:
            io.open(a.cache, 'w', encoding='utf-8').write(raw)
    doc = json.loads(raw)
    feats = doc['features']
    print('features:', len(feats), [f['properties']['name'] for f in feats])

    cities = []
    diag = []
    for f in feats:
        p, g = f['properties'], f['geometry']
        polys = []
        for poly in g['coordinates']:
            polys.append([[[round(pt[0], 5), round(pt[1], 5)] for pt in ring] for ring in poly])
        cities.append({'name': short(p['name']), 'full': p['name'], 'center': p['center'], 'polys': polys})
        cx, cy = bbox_center(g)
        diag.append((short(p['name']), p['center'], [round(cx, 4), round(cy, 4)]))

    zoom, lat, lng = auto_view(feats, a.width, a.height)
    if a.zoom is not None: zoom = a.zoom
    if a.center: lat, lng = [float(x) for x in a.center.split(',')]

    labels = {}
    if a.labels and os.path.exists(a.labels):
        labels = json.load(io.open(a.labels, encoding='utf-8'))

    print('auto view -> zoom=%s center=%s,%s' % (zoom, lat, lng))
    print('--- 官方 center 与几何 bbox 中心（偏差大时用 --labels 覆盖，值为 [经度,纬度]）---')
    for name, off, bb in diag:
        d = round(abs(off[1] - bb[1]), 3)
        flag = '  <== 偏差大' if d > 0.35 else ''
        print('  %-6s 官方[lng,lat]=%s  bbox[lng,lat]=%s  纬度差=%s%s' % (name, off, bb, d, flag))

    html = TEMPLATE
    repl = {
        '__DATA__': 'const CITIES = ' + json.dumps(cities, ensure_ascii=False, separators=(',', ':')) + ';',
        '__LABELS__': json.dumps(labels, ensure_ascii=False),
        '__ZOOM__': str(zoom),
        '__CENTER__': '%s, %s' % (lat, lng),
        '__HIGHLIGHT__': short(a.highlight),
        '__LABEL_SIZE__': str(a.label_size),
        '__HL_RGB__': a.hl_rgb,
        '__TITLE__': a.title,
        '__CAPTION__': a.caption,
    }
    for k, v in repl.items():
        html = html.replace(k, v)
    io.open(a.out, 'w', encoding='utf-8').write(html)
    print('written', a.out, len(html), 'chars')


if __name__ == '__main__':
    main()
