#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""通过腾讯财经 API 获取中芯国际港股(00981.HK)近一年日线行情"""

import json
import csv
import urllib.request
from datetime import datetime, timedelta

# 腾讯财经历史K线 API
# 港股代码: 00981 -> 港股前缀 hk
# API: https://web.ifzq.gtimg.cn/appstock/app/fqkline/get?param=hk00981,day,start,end,640,qfq

ticker = "hk00981"
end_date = datetime(2026, 7, 4)
start_date = end_date - timedelta(days=370)

start_str = start_date.strftime("%Y-%m-%d")
end_str = end_date.strftime("%Y-%m-%d")

url = (f"https://web.ifzq.gtimg.cn/appstock/app/fqkline/get?"
       f"param={ticker},day,{start_str},{end_str},640,qfq")

print(f"获取港股 00981.HK 数据: {start_str} ~ {end_str}")
print(f"URL: {url}")

req = urllib.request.Request(url, headers={
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
    "Referer": "https://gu.qq.com/"
})

with urllib.request.urlopen(req, timeout=30) as resp:
    raw = json.loads(resp.read().decode("utf-8"))

# 腾讯 API 返回格式: {"data": {"hk00981": {"day": [["2025-07-03","open","close","high","low","volume"], ...]}}}
# 或 {"data": {"hk00981": {"qfqday": [...]}}}
stock_data = raw.get("data", {}).get(ticker, {})
klines = stock_data.get("qfqday") or stock_data.get("day") or []

print(f"获取到 {len(klines)} 条记录")
if klines:
    print(f"示例: {klines[0]}")
    print(f"示例: {klines[-1]}")

# 解析: [date, open, close, high, low, volume]
records = []
for k in klines:
    date_str = k[0].replace("-", "")  # 2025-07-03 -> 20250703
    open_price = float(k[1])
    close_price = float(k[2])
    high = float(k[3])
    low = float(k[4])
    vol = float(k[5]) if len(k) > 5 and k[5] else 0  # 成交量(股)
    
    if records:
        pre_close = records[-1]["close"]
    else:
        pre_close = open_price
    
    change = round(close_price - pre_close, 4)
    pct_chg = round(change / pre_close * 100, 4) if pre_close != 0 else 0
    
    record = {
        "ts_code": "00981.HK",
        "trade_date": date_str,
        "open": open_price,
        "high": high,
        "low": low,
        "close": close_price,
        "pre_close": pre_close,
        "change": change,
        "pct_chg": pct_chg,
        "vol": round(vol / 1000, 2),  # 转为千股
        "amount": None,
    }
    records.append(record)

print(f"解析成功 {len(records)} 条记录")

# CSV
fields = ["ts_code", "trade_date", "open", "high", "low", "close", "pre_close", "change", "pct_chg", "vol", "amount"]
csv_path = "/Users/goodin/workbuddy/在线实习/outputs/smic_0981_hk_daily.csv"
with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow(fields)
    for r in records:
        writer.writerow([r.get(field) for field in fields])
print(f"CSV 已保存: {csv_path}")

# JSON
json_path = "/Users/goodin/workbuddy/在线实习/outputs/smic_0981_hk_daily.json"
with open(json_path, "w", encoding="utf-8") as f:
    json.dump(records, f, ensure_ascii=False, indent=2)
print(f"JSON 已保存: {json_path}")

if records:
    print(f"首日: {records[0]['trade_date']} 开:{records[0]['open']} 收:{records[0]['close']}")
    print(f"末日: {records[-1]['trade_date']} 开:{records[-1]['open']} 收:{records[-1]['close']}")
