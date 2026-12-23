# 地图合规、制图与截图

## 1. 合规红线（每次必做）

- 生成任何地图前，**先加载 `geo-map-compliance-guard` skill**。
- 默认场景只用**腾讯地图 GL JS**，走 `_TMapSecurityConfig` 免密钥代理；SDK URL 不带 `key`；`__WB_HTTP_PORT__` / `__WB_TMAP_SECRET__` 占位符原样保留，由 WorkBuddy 运行时注入。
- `_TMapSecurityConfig` 必须写在 SDK `<script>` 之前；不要再调 `TMap.setConfig()`（两者同用会白图）。
- 坐标系一律 GCJ-02；不使用 `mapStyleId`（默认 key 不支持，会灰屏）；不引用官方 demo 图片路径；服务类调用走 SDK API。
- 保留左下角腾讯审图号（如 `GS(2026)1190号`）；涉及国界、台湾、南海诸岛时按国家标准自检。
- 图层类带 `Multi` 前缀（`MultiPolygon` / `MultiPolyline` / `MultiLabel` / `MultiMarker`），样式类不带（`PolygonStyle` / `LabelStyle`）。

## 2. 预览 URL 与出图通道

1. 写出 HTML 后**必须调用 `present_files`** 打开预览（合规 skill 要求）。
2. 从返回的 `previewed` 取运行时 URL：`http://127.0.0.1:<port>/static-html/<hash>/<file>.html`，该服务会注入代理配置。可用 `curl ... | grep serviceHost` 确认注入成功。
3. 截图走 CDP（见第 5 节），把该 URL 传给 `scripts/cdp_shot.js`；HTML 文件本身保留为可交互版一并交付。

## 3. 四类图的做法

### A. 省份黑白地图（项目区域红色高亮）

用 `scripts/build_province_map.py`：

```
python build_province_map.py --adcode 350000 --highlight 南平 --out 02_省份区位图.html --labels labels.json
```

- `--adcode` 传省级（350000）得地级市边界；传地级市（350700）得下辖区县边界，可精确到项目所在区县。
- 数据源 `https://geo.datav.aliyun.com/areas_v3/bound/<adcode>_full.json`（GCJ-02，含 `center` 与 MultiPolygon）。
- 脚本自动算 zoom / center（Web Mercator 公式，填充率 0.82）并打印"官方 center 与几何 bbox 中心偏差表"；偏差 > 0.35° 时用 `--labels` 覆盖（值 `[经度,纬度]`）。官方 center 常偏向行政驻地而非几何中心。
- 无要素矢量底图 `baseMap: { type: 'vector', features: [] }`；`MultiPolygon` 灰 `#9e9e9e` + 白界，高亮 `#cf5142`；`MultiLabel` 22px 黑字。
- 出图后跑 `scripts/whiten_bg.py` 把暖白背景 `(242,241,237)` 变成纯白，保持审图号与文字不变。

### B. 项目及周边城市大地图（含距离）

用 `assets/city_distance_map_template.html`，替换占位符后写成交付 HTML：

| 占位符 | 内容 |
|---|---|
| `__TITLE__` / `__SUBTITLE__` | 标题、副标题 |
| `__CORE_NAME__` | 核心节点名（项目所在区县） |
| `__MAIN_TEXT__` | 底部结论句，关键数字用 `<em>` 包住 |
| `__NOTE__` | 注记："连线为区位示意，标注距离为公路里程约数…" |
| `__CORE_LATLNG__` / `__CENTER__` / `__ZOOM__` | 核心点 `lat, lng`、地图中心、缩放 |
| `__CITIES_JS__` | `[{ name, pos:[lat,lng], dist:'约150KM', mid:[lat,lng], dy:0 }, ...]`，`mid` 为距离标签位置，`dy` 垂直微调避免压到高速编号 |

实现要点：`MultiPolyline` 从 CORE 连各城市；`MultiMarker` 用 inline `data:image/svg+xml,` 生成红/蓝圆点；`MultiLabel` 分核心名、城市名、距离三类样式，距离样式按城市数量动态生成 `d0/d1/...`。

### C. 两张场地周边小地图（标路网）

用 `assets/site_road_map_template.html` 生成两份（局部 zoom 17 左右、大范围 zoom 15 左右，**center 相同**，SITE 位置几何对应）：

- 底图 `baseMap: { type: 'satellite' }` + CSS `filter: grayscale(1) contrast(1.08) brightness(1.02)`。
- `#map` 的**兄弟层**放 SVG 覆盖层（不能放进被 filter 的容器），`#ov svg` 固定 `1400x900` viewBox，与截图尺寸一致。
- 每条路画两遍：白色半透明描边（宽 9～12）+ 彩色线（宽 4～7）；高速紫 `#6d3fd6`，干道/进场路橙 `#ff7a18`；路名文字用 `paint-order="stroke fill"` + 白描边；SITE 红点 `#dc2626`。
- 占位符：`__TITLE__`、`__SUBTITLE__`（地址 + "底图：腾讯地图卫星影像（灰度）· 路网为示意叠加"）、`__ZOOM__`、`__CENTER__`、`__SVG_ROADS__`、`__SVG_LABELS__`、`__SITE_X__`、`__SITE_Y__`、`__SITE_Y_PLUS5__`。

**关键手艺**：先截一张纯灰度卫星底图，用 Pillow 提亮并分区裁剪放大，逐条辨认真实道路走向，再沿可见道路描绘；互通匝道用平滑折线/贝塞尔，园区网格按真实斜置街巷方向排布。直接凭想象画线会明显不贴路。图内必须注明"路网为示意叠加"。

### D. 国土上位规划分区图

见 `references/01_data_sources.md` 第 4 节：检索政府公示 → 提取附件直链 → 下载验证 → 保存到 `05_国土上位规划分区图/`，并在 `05_规划分区归属说明.md` 写出归属结论与全部链接。

### E. 原图底图副本（每张图必附）

用 `assets/base_map_template.html` 生成与主图同视野的纯底图，删除主图里所有叠加层（SVG 路网、色块、连线、标记、标题栏、图例、文字标注）。

| 占位符 | 取值 |
|---|---|
| `__TITLE__` | 如"场地局部黑白底图（无路网标注）" |
| `__ZOOM__` / `__CENTER__` | **必须与主图完全相同** |
| `__FILTER__` | 场地卫星图用 `grayscale(1) contrast(1.08) brightness(1.02)`；矢量城市距离图用 `none` |
| `__BASE_MAP__` | 场地卫星图用 `{ type: 'satellite' }`；矢量图用 `{ type: 'vector' }` |

要点：

- 底图自带的 POI 文字、腾讯地图水印、比例尺、指南针/缩放控件**保留**，它们是底图内容而非叠加标注，保留后才能与主图底图逐像素对齐。
- 出图顺序：先出主图确认效果，再用相同参数出 `_base` 副本；截图尺寸与 `--wait` 保持一致。
- 命名：`<图名>_base.html` / `<图名>_base.png`。
- 验证：把 `_base.png` 与主图 PNG 叠合检查同一地物位置一致；若不一致，先核对 zoom / center / filter / baseMap 四项是否完全一样。
- 省份黑白图用 `features: []` 无要素矢量底图，本身无内容，可豁免；改用有要素底图时必须补 `_base`。

## 4. 样式速查

| 用途 | 值 |
|---|---|
| 省份灰块 / 白界 / 红色高亮 | `#9e9e9e` / `#ffffff` 1.6px / `#cf5142`（`--hl-rgb 207,81,66`） |
| 矢量无要素底图背景 | `(242,241,237)` → 白化为 `#ffffff` |
| 距离连线 / 核心点 / 城市点 / 距离文字 | `#e07a3f` / `#d92d20` / `#1d4ed8` / `#a3400c` |
| 路网橙 / 高速紫 / SITE 红 | `#ff7a18` / `#6d3fd6` / `#dc2626` |
| 标题栏渐变 | `rgba(9,30,58,.93)` → 透明 |

## 5. CDP 截图（必用，别用 `--screenshot` 直截）

`--headless=new --screenshot` 直截会因 WebGL / 异步瓦片未完成得到空底图。正确流程：

1. 后台启动无头 Chrome：
   ```
   "/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new \
     --remote-debugging-port=9337 --remote-allow-origins=* --no-sandbox \
     --enable-unsafe-swiftshader --hide-scrollbars --window-size=1400,900 \
     --user-data-dir="<临时profile目录>" about:blank
   ```
2. `node scripts/cdp_shot.js --url "<previewed_url>" --out out.png --width 1400 --height 900 --wait 16000 --port 9337`。
3. 用 `ViewImage` 检查成图，必要时调整遮挡（图例被缩放控件压住、注记与版权信息重叠、距离标签压到高速编号）后重截。
4. 结束后用 TaskStop 关掉后台 Chrome。

踩坑记录：
- 端口 **9223 常被 Adobe UXP 占用**，改用 9337；用 `curl http://127.0.0.1:9337/json/version` 确认是 Chrome 调试服务。
- `--enable-unsafe-swiftshader` 让 WebGL 用软件渲染，是卫星/矢量底图能出图的关键。
- `Page.captureScreenshot` 前用真实 `setTimeout` 等 14～16s，别用 `--virtual-time-budget`。
- Node 22 内置 `WebSocket` 与 `fetch`，无需 `ws` 包；Python 环境通常有 Pillow 但**没有 numpy**。
- 页面里 `net::ERR_ABORTED | Script` 和 `Uncaught (in promise)` 一般不影响成图，先看图再判断。
