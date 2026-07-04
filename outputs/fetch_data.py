#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""通过 Tushare API 获取中芯国际(688981.SH)近一年日线行情数据"""

import json
import urllib.request
import csv
from datetime import datetime, timedelta

TUSHARE_URL = "https://api.tushare.pro"
TOKEN = "35ae6f2d29a1c07839d74d3df515c419cdcc6eadfa0f685928400956"

# 计算近一年日期范围
end_date = datetime(2026, 7, 3)
start_date = end_date - timedelta(days=365)
start_str = start_date.strftime("%Y%m%d")
end_str = end_date.strftime("%Y%m%d")

print(f"获取数据范围: {start_str} ~ {end_str}")

# 调用 Tushare daily 接口
payload = {
    "api_name": "daily",
    "token": TOKEN,
    "params": {
        "ts_code": "688981.SH",
        "start_date": start_str,
        "end_date": end_str,
    },
    "fields": "ts_code,trade_date,open,high,low,close,pre_close,change,pct_chg,vol,amount"
}

req = urllib.request.Request(
    TUSHARE_URL,
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="POST"
)

print("正在请求 Tushare API...")
with urllib.request.urlopen(req, timeout=30) as resp:
    result = json.loads(resp.read().decode("utf-8"))

if result.get("code") != 0:
    print(f"API 返回错误: {result}")
    exit(1)

data = result["data"]
fields = data["fields"]
rows = data["items"]

print(f"获取到 {len(rows)} 条记录")
print(f"字段: {fields}")

# 按交易日期升序排列 (Tushare 返回的是倒序)
rows.sort(key=lambda r: r[fields.index("trade_date")])

# 写入 CSV
csv_path = "/Users/goodin/workbuddy/在线实习/outputs/smic_688981_daily.csv"
with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow(fields)
    writer.writerows(rows)

print(f"CSV 已保存: {csv_path}")

# 同时写入 JSON (方便 HTML 读取)
json_path = "/Users/goodin/workbuddy/在线实习/outputs/smic_688981_daily.json"
records = []
for row in rows:
    record = {}
    for i, field in enumerate(fields):
        val = row[i]
        if field in ("open", "high", "low", "close", "pre_close", "change", "pct_chg", "vol", "amount"):
            val = float(val) if val is not None else None
        record[field] = val
    records.append(record)

with open(json_path, "w", encoding="utf-8") as f:
    json.dump(records, f, ensure_ascii=False, indent=2)

print(f"JSON 已保存: {json_path}")
print(f"数据条数: {len(records)}")
if records:
    print(f"首日: {records[0]['trade_date']} 收盘价: {records[0]['close']}")
    print(f"末日: {records[-1]['trade_date']} 收盘价: {records[-1]['close']}")
