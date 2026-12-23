#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""把腾讯矢量底图（features:[]）的暖白背景替换为纯白，色块/边界/文字/审图号保持不变。

无要素矢量底图默认背景为 (242,241,237)；白化后更贴近"黑白示意图"风格。
用法： python whiten_bg.py map.png [--bg 242,241,237] [--tol 10]
依赖：Pillow（无 numpy 依赖，按像素处理约 1s/百万像素）
"""
import argparse
from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('png')
    ap.add_argument('--bg', default='242,241,237')
    ap.add_argument('--tol', type=int, default=10)
    a = ap.parse_args()
    bg = [int(x) for x in a.bg.split(',')]

    im = Image.open(a.png).convert('RGB')
    px = im.load()
    w, h = im.size
    cnt = 0
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if abs(r - bg[0]) <= a.tol and abs(g - bg[1]) <= a.tol and abs(b - bg[2]) <= a.tol:
                px[x, y] = (255, 255, 255)
                cnt += 1
    im.save(a.png)
    print('whitened %d / %d px -> %s' % (cnt, w * h, a.png))


if __name__ == '__main__':
    main()
