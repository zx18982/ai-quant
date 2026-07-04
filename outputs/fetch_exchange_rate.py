#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""获取 HKD/CNY 汇率近一年数据"""

import json
import urllib.request
from datetime import datetime, timedelta

# 使用腾讯财经 API 获取港币兑人民币汇率
# 代码: hkHKDCNY
url = "https://web.ifzq.gtimg.cn/appstock/app/fqkline/get?param=fx_hkHKDCNY,day,2025-06-29,2026-07-04,640,qfq"

req = urllib.request.Request(url, headers={
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
    "Referer": "https://gu.qq.com/"
})

try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = json.loads(resp.read().decode("utf-8"))
    
    data = raw.get("data", {}).get("fx_hkHKDCNY", {})
    klines = data.get("qfqday") or data.get("day") or []
    
    rates = {}
    for k in klines:
        date_str = k[0].replace("-", "")
        close_rate = float(k[2])
        rates[date_str] = close_rate
    
    print(f"获取到 {len(rates)} 条汇率记录")
    if rates:
        first_key = sorted(rates.keys())[0]
        last_key = sorted(rates.keys())[-1]
        print(f"首日: {first_key} HKD/CNY={rates[first_key]}")
        print(f"末日: {last_key} HKD/CNY={rates[last_key]}")
    
    with open("/Users/goodin/workbuddy/在线实习/outputs/hkd_cny_rate.json", "w", encoding="utf-8") as f:
        json.dump(rates, f, ensure_ascii=False, indent=2)
    print("汇率数据已保存")
except Exception as e:
    print(f"获取汇率失败: {e}")
    print("使用固定汇率 0.915 作为备用")
    rates = {"fixed": 0.915}
    with open("/Users/goodin/workbuddy/在线实习/outputs/hkd_cny_rate.json", "w", encoding="utf-8") as f:
        json.dump(rates, f, ensure_ascii=False, indent=2)
