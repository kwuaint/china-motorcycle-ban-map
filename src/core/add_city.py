#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""通用：把一城的真实边界加入 apply_real.py 总表并更新 STATUS_KEY。
用法: python add_city.py <中文名> <结果json> <状态文案> <badge> <legend> <legend_sub> <disclaimer>
为避免命令行中文转义问题，实际用 JSON 配置文件驱动：CityBatch/<slug>.json
"""
import json, os, sys

BASE = 'D:/d/workspace/lk/agent/workbuddy/buffer/city_pages'
APPLY = BASE + '/src/core/apply_real.py'
CFG_DIR = BASE + '/src/core/CityBatch'
os.makedirs(CFG_DIR, exist_ok=True)


def add(cfg):
    city = cfg['city']
    s = open(APPLY, encoding='utf-8').read()
    marker = "# 无闭合禁摩面、但有明确禁摩路段的城市"
    if ("PLAN['%s']" % city) in s:
        print('skip existing', city)
        return
    lines = ["", "# %s: %s" % (city, cfg.get('note', ''))]
    lines.append("PLAN['%s'] = ('%s'," % (city, cfg['result']))
    lines.append("    %r," % cfg['status'])
    lines.append("    {'has_ban': True,")
    lines.append("     'badge_hot': %r," % cfg.get('badge_hot', '禁摩'))
    lines.append("     'boundary_badge': %r," % cfg.get('boundary_badge', '真实边界'))
    lines.append("     'legend': %r," % cfg['legend'])
    lines.append("     'legend_sub': %r," % cfg.get('legend_sub', ''))
    lines.append("     'disclaimer': %r})" % cfg.get('disclaimer', ''))
    lines.append("STATUS_KEY['%s'] = %r" % (city, cfg.get('mode', 'road')))
    block = '\n'.join(lines) + '\n'
    s = s.replace(marker, block + '\n' + marker, 1)
    open(APPLY, 'w', encoding='utf-8').write(s)
    print('added', city)


if __name__ == '__main__':
    for arg in sys.argv[1:]:
        cfg = json.load(open(os.path.join(CFG_DIR, arg if arg.endswith('.json') else arg + '.json'), encoding='utf-8'))
        add(cfg)
