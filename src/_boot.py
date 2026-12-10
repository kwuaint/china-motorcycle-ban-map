# -*- coding: utf-8 -*-
"""src 布局的统一路径引导（位置自适应）。

src 目录既可能位于项目根 city_pages/src/，也可能随版本管理复制到
city_pages/site/src/。本模块向上探测项目根与站点目录，使两种位置下
脚本都能正确定位 data / out / site / network_cache，且模块互相可见。
"""
import os, sys

SRC = os.path.dirname(os.path.abspath(__file__))          # .../src


def _find_root():
    """向上找同时含 network_cache 与 out 的目录，即项目根 city_pages。"""
    d = SRC
    for _ in range(6):
        if os.path.isdir(os.path.join(d, 'network_cache')):
            return d
        d = os.path.dirname(d)
    return None

ROOT = _find_root()

DATA_DIR = os.path.join(SRC, 'data')                       # src/data（随 src 一起存在）
OUT_DIR = os.path.join(ROOT, 'out') if ROOT else None      # out/（渲染产物）
CACHE_DIR = os.path.join(ROOT, 'network_cache') if ROOT else None

# 站点目录：优先 ROOT/site；若只有仓库本身（clone 场景），按 cities/+index.html 识别
if ROOT and os.path.isdir(os.path.join(ROOT, 'site')):
    SITE_DIR = os.path.join(ROOT, 'site')
else:
    SITE_DIR = None
    d = SRC
    for _ in range(6):
        if os.path.isdir(os.path.join(d, 'cities')) and os.path.isfile(os.path.join(d, 'index.html')):
            SITE_DIR = d
            break
        d = os.path.dirname(d)

for _d in (ROOT, SITE_DIR, SRC,
           os.path.join(SRC, 'core'), os.path.join(SRC, 'geo'),
           os.path.join(SRC, 'city'), os.path.join(SRC, 'library'),
           os.path.join(SRC, 'utils'), DATA_DIR):
    if _d and _d not in sys.path:
        sys.path.insert(0, _d)
